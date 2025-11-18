#!/usr/bin/env python3
"""
Preprocess large JSON files into optimized formats for faster web app loading.

For massive JSON files (1GB+), this creates:
1. Compressed metadata cache (pickle) - Fast loading
2. Pre-built extension index - Instant extension queries
3. Directory tree cache - Fast navigation
4. SQLite database - For searches and filtering

Copyright (c) 2025 Kedar Joshi
Licensed under the MIT License
"""

import json
import pickle
import sqlite3
import os
from pathlib import Path
from collections import defaultdict
import time
import gzip

def preprocess_json(json_file, output_dir='cache'):
    """Preprocess JSON into optimized formats
    
    Args:
        json_file: Path to input JSON file
        output_dir: Output directory for cache files
    
    Raises:
        FileNotFoundError: If JSON file doesn't exist
        ValueError: If JSON file is invalid or corrupted
        IOError: If unable to write cache files
    """
    print(f"Preprocessing {json_file}...")
    start_time = time.time()
    
    # Validate input file
    if not os.path.exists(json_file):
        raise FileNotFoundError(f"JSON file not found: {json_file}")
    
    # Create cache directory
    try:
        Path(output_dir).mkdir(exist_ok=True)
    except (OSError, PermissionError) as e:
        raise IOError(f"Cannot create cache directory '{output_dir}': {e}")
    
    base_name = Path(json_file).stem
    
    # Load JSON (one-time cost)
    print("Loading JSON file...")
    try:
        with open(json_file, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON file '{json_file}': {e}")
    except (IOError, OSError) as e:
        raise IOError(f"Cannot read JSON file '{json_file}': {e}")
    
    print(f"Loaded {len(data.get('items', []))} items in {time.time() - start_time:.2f}s")
    
    # 1. Save compressed metadata with corrected total size
    print("Creating compressed metadata cache...")
    
    # Recalculate correct total size (only files, not directories to avoid double-counting)
    correct_total_size = sum(item['size_bytes'] for item in data.get('items', []) if item['type'] == 'file')
    correct_total_size_mb = correct_total_size / (1024 * 1024)
    
    metadata = data.get('metadata', {}).copy()
    metadata['total_size_mb'] = round(correct_total_size_mb, 2)
    metadata['total_size_bytes'] = correct_total_size
    
    metadata_cache = {
        'metadata': metadata,
        'item_count': len(data.get('items', []))
    }
    
    print(f"  Corrected total size: {correct_total_size_mb:.2f} MB ({correct_total_size_mb/1024:.2f} GB)")
    
    try:
        with gzip.open(f'{output_dir}/{base_name}_metadata.pkl.gz', 'wb') as f:
            pickle.dump(metadata_cache, f)
    except (IOError, OSError, PermissionError) as e:
        raise IOError(f"Failed to write metadata cache: {e}")
    
    # 2. Build extension index
    print("Building extension index...")
    extension_stats = defaultdict(lambda: {
        'extension': '',
        'count': 0,
        'size_bytes': 0,
        'total_size_bytes': 0,
        'size_mb': 0.0,
        'directories': defaultdict(lambda: {'count': 0, 'size_bytes': 0, 'size_mb': 0.0, 'files': []})
    })
    
    items = data.get('items', [])
    total_items = len(items)
    print(f"  Processing {total_items:,} items...")
    
    for idx, item in enumerate(items):
        if idx > 0 and idx % 100000 == 0:
            print(f"    Processed {idx:,}/{total_items:,} items ({idx*100//total_items}%)...")
        
        if item['type'] == 'file':
            item_path = item['path']
            # Use os.path for better compatibility
            dirname = os.path.dirname(item_path)
            basename = os.path.basename(item_path)
            _, extension = os.path.splitext(basename)
            ext = extension.lower() if extension else '(no extension)'
            
            extension_stats[ext]['count'] += 1
            extension_stats[ext]['size_bytes'] += item['size_bytes']
            extension_stats[ext]['total_size_bytes'] += item['size_bytes']
            extension_stats[ext]['size_mb'] += item['size_mb']
            
            extension_stats[ext]['directories'][dirname]['count'] += 1
            extension_stats[ext]['directories'][dirname]['size_bytes'] += item['size_bytes']
            extension_stats[ext]['directories'][dirname]['size_mb'] += item['size_mb']
            extension_stats[ext]['directories'][dirname]['files'].append({
                'path': item_path,
                'name': basename,
                'size_mb': item['size_mb'],
                'size_bytes': item['size_bytes']
            })
    
    # Convert to list format
    extensions_list = []
    for ext, stats in extension_stats.items():
        dir_list = []
        for dirname, dir_stats in stats['directories'].items():
            dir_list.append({
                'directory': dirname,
                'file_count': dir_stats['count'],
                'total_size_mb': round(dir_stats['size_mb'], 2),
                'total_size_bytes': dir_stats['size_bytes'],
                'files': sorted(dir_stats['files'], key=lambda x: x['size_bytes'], reverse=True)
            })
        dir_list.sort(key=lambda x: x['total_size_bytes'], reverse=True)
        
        extensions_list.append({
            'extension': ext,
            'file_count': stats['count'],
            'total_size_mb': round(stats['size_mb'], 2),
            'total_size_bytes': stats['size_bytes'],
            'directories': dir_list
        })
    
    extensions_list.sort(key=lambda x: x['total_size_bytes'], reverse=True)
    
    with gzip.open(f'{output_dir}/{base_name}_extensions.pkl.gz', 'wb') as f:
        pickle.dump(extensions_list, f)
    
    print(f"Created extension index with {len(extensions_list)} extensions")
    
    # 3. Create SQLite database for fast searches
    print("Creating SQLite database for searches...")
    db_file = f'{output_dir}/{base_name}.db'
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()
    
    # Create table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS files (
            path TEXT PRIMARY KEY,
            name TEXT,
            dirname TEXT,
            extension TEXT,
            type TEXT,
            size_bytes INTEGER,
            size_mb REAL
        )
    ''')
    
    # Create indexes for fast searches
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_name ON files(name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_extension ON files(extension)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_dirname ON files(dirname)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_size ON files(size_bytes DESC)')
    
    # Insert data in batches
    batch_size = 10000
    batch = []
    print(f"  Inserting {len(items):,} items into database...")
    for idx, item in enumerate(items):
        if idx > 0 and idx % 100000 == 0:
            print(f"    Inserted {idx:,}/{len(items):,} items ({idx*100//len(items)}%)...")
        
        item_path = item['path']
        basename = os.path.basename(item_path)
        dirname = os.path.dirname(item_path)
        _, extension = os.path.splitext(basename)
        ext = extension.lower() if extension else ''
        
        batch.append((
            item_path,
            basename,
            dirname,
            ext,
            item['type'],
            item['size_bytes'],
            item['size_mb']
        ))
        
        if len(batch) >= batch_size:
            cursor.executemany(
                'INSERT OR REPLACE INTO files VALUES (?, ?, ?, ?, ?, ?, ?)',
                batch
            )
            batch = []
    
    if batch:
        cursor.executemany(
            'INSERT OR REPLACE INTO files VALUES (?, ?, ?, ?, ?, ?, ?)',
            batch
        )
    
    conn.commit()
    conn.close()
    
    print(f"Created SQLite database: {db_file}")
    
    # 4. Save complete directory tree with sizes
    print("Building complete directory tree with sizes...")
    tree_cache = build_complete_tree(data)
    with gzip.open(f'{output_dir}/{base_name}_tree.pkl.gz', 'wb') as f:
        pickle.dump(tree_cache, f)
    print(f"Built tree with {count_tree_nodes(tree_cache)} nodes")
    
    total_time = time.time() - start_time
    print(f"\n✓ Preprocessing complete in {total_time:.2f}s")
    print(f"Cache files created in '{output_dir}/' directory")
    print(f"\nTo use cached data, restart the web app with:")
    print(f"  python3 app.py --cache {output_dir}/{base_name}")

def build_complete_tree(data):
    """Build complete directory tree with sizes - optimized for performance"""
    root_dir = data['metadata'].get('root_directory', '')
    
    # Initialize root
    tree = {
        'path': root_dir,
        'name': os.path.basename(root_dir) or 'Root',
        'type': 'directory',
        'size_mb': 0,
        'size_bytes': 0,
        'children': {},
        'file_count': 0,
        'dir_count': 0
    }
    
    # Normalize root for comparison
    root_dir_normalized = os.path.normpath(root_dir) + os.sep
    
    # Build tree structure - single pass
    items = data.get('items', [])
    print(f"  Processing {len(items)} items...")
    
    for idx, item in enumerate(items):
        if idx > 0 and idx % 100000 == 0:
            print(f"    Processed {idx:,} items...")
        
        item_path = os.path.normpath(item['path'])
        
        # Get relative path
        if not item_path.startswith(root_dir_normalized.rstrip(os.sep)):
            continue
        
        relative_path = item_path[len(root_dir_normalized):]
        if not relative_path:
            continue
        
        parts = relative_path.split(os.sep)
        if not parts or not parts[0]:
            continue
        
        # Navigate/create path to parent
        current = tree
        for part in parts[:-1]:
            if part not in current['children']:
                current['children'][part] = {
                    'path': os.path.join(current['path'], part),
                    'name': part,
                    'type': 'directory',
                    'size_mb': 0,
                    'size_bytes': 0,
                    'children': {},
                    'file_count': 0,
                    'dir_count': 0
                }
            current = current['children'][part]
        
        # Add the item
        name = parts[-1]
        if item['type'] == 'file':
            current['children'][name] = {
                'path': item['path'],
                'name': name,
                'type': 'file',
                'size_mb': item['size_mb'],
                'size_bytes': item['size_bytes'],
                'children': {},
                'file_count': 0,
                'dir_count': 0
            }
        else:
            # Directory entry
            if name not in current['children']:
                current['children'][name] = {
                    'path': item['path'],
                    'name': name,
                    'type': 'directory',
                    'size_mb': 0,
                    'size_bytes': 0,
                    'children': {},
                    'file_count': 0,
                    'dir_count': 0
                }
    
    # Calculate aggregates (sizes and counts) bottom-up
    print("  Calculating directory sizes...")
    calculate_tree_aggregates(tree)
    
    return tree

def calculate_tree_aggregates(node):
    """Recursively calculate sizes and counts for directories - optimized"""
    if node['type'] == 'file':
        return node['size_bytes'], 1, 0
    
    total_size = 0
    total_files = 0
    total_dirs = 0
    
    # Process all children
    for child in node['children'].values():
        child_size, child_files, child_dirs = calculate_tree_aggregates(child)
        total_size += child_size
        total_files += child_files
        total_dirs += child_dirs
        
        # Count immediate children
        if child['type'] == 'file':
            node['file_count'] += 1
        else:
            node['dir_count'] += 1
    
    # Update node
    node['size_bytes'] = total_size
    node['size_mb'] = total_size / (1024 * 1024)
    
    return total_size, total_files + node['file_count'], total_dirs + node['dir_count']

def count_tree_nodes(node):
    """Count total nodes in tree"""
    count = 1
    for child in node['children'].values():
        count += count_tree_nodes(child)
    return count

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Preprocess large JSON files into optimized cache format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --json disk_usage_report.json
  %(prog)s --json disk_usage_report.json --output cache
  %(prog)s --json /path/to/large_report.json --output /path/to/cache
        '''
    )
    
    parser.add_argument('--json', required=True, help='Path to JSON report file')
    parser.add_argument('--output', default='cache', help='Output directory for cache files (default: cache)')
    
    args = parser.parse_args()
    
    try:
        preprocess_json(args.json, args.output)
        print("\n✓ Preprocessing completed successfully!")
    except FileNotFoundError as e:
        print(f"\nERROR: {e}")
        print("Please provide a valid JSON file path.")
        exit(1)
    except ValueError as e:
        print(f"\nERROR: {e}")
        print("The JSON file may be corrupted or in wrong format.")
        exit(1)
    except IOError as e:
        print(f"\nERROR: {e}")
        print("Check file permissions and disk space.")
        exit(1)
    except KeyboardInterrupt:
        print("\n\nPreprocessing interrupted by user.")
        exit(130)
    except Exception as e:
        print(f"\nERROR: Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
