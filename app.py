#!/usr/bin/env python3
"""
Disk Usage Analyzer - Web Application

Interactive web interface for visualizing and analyzing disk space usage.

Copyright (c) 2025 Kedar Joshi
Licensed under the MIT License
"""

from flask import Flask, render_template, jsonify, request
from flask_caching import Cache
import json
import os
import pickle
import gzip
import sqlite3
from pathlib import Path
from collections import defaultdict

app = Flask(__name__)
app.config['CACHE_TYPE'] = 'SimpleCache'
app.config['CACHE_DEFAULT_TIMEOUT'] = 300  # 5 minutes
cache = Cache(app)

class DiskDataProcessor:
    def __init__(self, json_file=None, cache_prefix=None):
        self.json_file = json_file
        self.cache_prefix = cache_prefix
        self.use_cache = cache_prefix is not None
        self.data = None
        self.tree = None
        self.extensions_cache = None
        self.db_conn = None
        
        if self.use_cache:
            self.load_from_cache()
        else:
            self.load_data()
        
    def load_from_cache(self):
        """Load preprocessed data from cache files"""
        try:
            print(f"Loading from cache: {self.cache_prefix}...")
            
            # Load metadata
            with gzip.open(f'{self.cache_prefix}_metadata.pkl.gz', 'rb') as f:
                metadata_cache = pickle.load(f)
            
            self.data = {
                'metadata': metadata_cache['metadata'],
                'items': []  # Not needed when using cache
            }
            
            # Load extensions cache
            with gzip.open(f'{self.cache_prefix}_extensions.pkl.gz', 'rb') as f:
                self.extensions_cache = pickle.load(f)
            
            # Load tree cache
            with gzip.open(f'{self.cache_prefix}_tree.pkl.gz', 'rb') as f:
                self.tree = pickle.load(f)
            
            # Connect to SQLite database
            db_file = f'{self.cache_prefix}.db'
            if os.path.exists(db_file):
                self.db_conn = sqlite3.connect(db_file, check_same_thread=False)
                self.db_conn.row_factory = sqlite3.Row
            
            print("✓ Cache loaded successfully")
            
        except FileNotFoundError as e:
            print(f"\nERROR: Cache files not found: {e}")
            print(f"Expected files:")
            print(f"  - {self.cache_prefix}_metadata.pkl.gz")
            print(f"  - {self.cache_prefix}_extensions.pkl.gz")
            print(f"  - {self.cache_prefix}_tree.pkl.gz")
            print(f"  - {self.cache_prefix}.db")
            print(f"\nTo generate cache files, run:")
            print(f"  python3 preprocess_data.py --json <json_file> --output {os.path.dirname(self.cache_prefix) or 'cache'}")
            self.data = {'metadata': {}, 'items': []}
            self.tree = {}
        except Exception as e:
            print(f"\nERROR: Failed to load cache: {e}")
            print("The cache files may be corrupted. Try regenerating them.")
            self.data = {'metadata': {}, 'items': []}
            self.tree = {}
    
    def load_data(self):
        """Load JSON data from file
        
        Raises:
            FileNotFoundError: If JSON file doesn't exist
            ValueError: If JSON is invalid
        """
        if not os.path.exists(self.json_file):
            print(f"\nERROR: JSON file not found: {self.json_file}")
            print("Generate a report first with: python3 disk_analyzer.py --path <directory> -f json")
            self.data = {'metadata': {}, 'items': []}
            return
        
        try:
            print(f"Loading JSON: {self.json_file}...")
            with open(self.json_file, 'r') as f:
                raw_data = json.load(f)
                # Handle both old and new JSON formats
                if 'metadata' in raw_data:
                    self.data = raw_data
                else:
                    # Convert old format to new format
                    self.data = {
                        'metadata': {
                            'root_directory': raw_data.get('root_directory', ''),
                            'total_items': raw_data.get('total_items', 0),
                            'total_files': raw_data.get('total_files'),
                            'total_directories': raw_data.get('total_directories'),
                            'total_size_mb': raw_data.get('total_size_mb', 0),
                            'items_in_report': raw_data.get('items_in_report', len(raw_data.get('items', []))),
                            'scan_duration_seconds': raw_data.get('scan_duration_seconds', 0),
                            'timestamp': raw_data.get('timestamp', '')
                        },
                        'items': raw_data.get('items', [])
                    }
            # Validate data structure
            if not isinstance(self.data, dict) or 'items' not in self.data:
                raise ValueError("Invalid JSON structure: missing 'items' key")
            
            print(f"✓ Loaded {len(self.data.get('items', []))} items, building tree...")
            self.build_tree()
        except FileNotFoundError:
            print(f"\nERROR: File not found: {self.json_file}")
            self.data = {'metadata': {}, 'items': []}
            self.tree = {}
        except json.JSONDecodeError as e:
            print(f"\nERROR: Invalid JSON file '{self.json_file}': {e}")
            print("The file may be corrupted or not in valid JSON format.")
            self.data = {'metadata': {}, 'items': []}
            self.tree = {}
        except (IOError, OSError) as e:
            print(f"\nERROR: Cannot read file '{self.json_file}': {e}")
            self.data = {'metadata': {}, 'items': []}
            self.tree = {}
        except ValueError as e:
            print(f"\nERROR: {e}")
            self.data = {'metadata': {}, 'items': []}
            self.tree = {}
    
    def build_tree(self):
        """Build hierarchical tree structure from flat list"""
        self.tree = {
            'path': self.data['metadata'].get('root_directory', ''),
            'name': Path(self.data['metadata'].get('root_directory', '')).name or 'Root',
            'type': 'directory',
            'size_mb': 0,
            'size_bytes': 0,
            'children': {},
            'file_count': 0,
            'dir_count': 0
        }
        
        # First pass: create all nodes
        for item in self.data['items']:
            path = Path(item['path'])
            self._add_to_tree(path, item)
        
        # Second pass: calculate aggregates
        self._calculate_aggregates(self.tree)
    
    def _add_to_tree(self, path, item):
        """Add item to tree structure"""
        parts = path.parts
        root_parts = Path(self.data['metadata'].get('root_directory', '')).parts
        
        # Get relative path parts
        if len(parts) > len(root_parts):
            relative_parts = parts[len(root_parts):]
        else:
            return
        
        current = self.tree
        
        # Navigate to parent directory
        for part in relative_parts[:-1]:
            if part not in current['children']:
                current['children'][part] = {
                    'path': str(Path(current['path']) / part),
                    'name': part,
                    'type': 'directory',
                    'size_mb': 0,
                    'size_bytes': 0,
                    'children': {},
                    'file_count': 0,
                    'dir_count': 0
                }
            current = current['children'][part]
        
        # Add the actual item
        name = relative_parts[-1]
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
            if name in current['children']:
                current['children'][name]['size_mb'] = item['size_mb']
                current['children'][name]['size_bytes'] = item['size_bytes']
            else:
                current['children'][name] = {
                    'path': item['path'],
                    'name': name,
                    'type': 'directory',
                    'size_mb': item['size_mb'],
                    'size_bytes': item['size_bytes'],
                    'children': {},
                    'file_count': 0,
                    'dir_count': 0
                }
    
    def _calculate_aggregates(self, node):
        """Recursively calculate file/directory counts and sizes"""
        if node['type'] == 'file':
            return 1, 0, node['size_bytes']
        
        total_files = 0
        total_dirs = 0
        total_size = 0
        
        for child in node['children'].values():
            files, dirs, size = self._calculate_aggregates(child)
            total_files += files
            total_dirs += dirs
            total_size += size
        
        if node['children']:
            # Count immediate children
            for child in node['children'].values():
                if child['type'] == 'file':
                    node['file_count'] += 1
                else:
                    node['dir_count'] += 1
        
        # Update directory size with sum of all children
        if node['type'] == 'directory':
            node['size_bytes'] = total_size
            node['size_mb'] = total_size / (1024 * 1024)
        
        return total_files + node['file_count'], total_dirs + node['dir_count'], total_size
    
    def get_metadata(self):
        """Get summary metadata"""
        if not self.data:
            return {}
        
        metadata = self.data['metadata']
        
        # Use pre-calculated values for performance on large datasets
        total_files = metadata.get('total_files')
        total_dirs = metadata.get('total_directories')
        total_size_mb = metadata.get('total_size_mb')
        
        # For cache mode, ensure we have the root tree size
        if self.use_cache and self.tree and total_size_mb:
            # Cache has correct size in metadata
            pass
        elif self.tree and self.tree.get('size_mb'):
            # Use tree root size if available
            total_size_mb = self.tree['size_mb']
        
        # Fall back to calculation only if not available
        if total_files is None:
            total_files = sum(1 for item in self.data['items'] if item['type'] == 'file')
        if total_dirs is None:
            total_dirs = sum(1 for item in self.data['items'] if item['type'] == 'directory')
        if total_size_mb is None:
            total_size_mb = sum(item['size_mb'] for item in self.data['items'] if item['type'] == 'file')
        
        return {
            'root_directory': metadata.get('root_directory', 'N/A'),
            'total_files': total_files,
            'total_directories': total_dirs,
            'total_items': metadata.get('total_items', 0),
            'items_in_report': metadata.get('items_in_report', len(self.data['items'])),
            'total_size_mb': round(total_size_mb, 2) if isinstance(total_size_mb, (int, float)) else 0,
            'scan_duration': metadata.get('scan_duration_seconds', 0),
            'timestamp': metadata.get('timestamp', 'N/A')
        }
    
    def get_directory_contents(self, path=None):
        """Get contents of a specific directory"""
        if path is None or path == '' or path == self.tree['path']:
            return self._format_node(self.tree)
        
        # Find the node in tree
        node = self._find_node(self.tree, path)
        if node:
            return self._format_node(node)
        
        return None
    
    def _find_node(self, current, target_path):
        """Find a node in the tree by path"""
        if current['path'] == target_path:
            return current
        
        for child in current['children'].values():
            result = self._find_node(child, target_path)
            if result:
                return result
        
        return None
    
    def _format_node(self, node):
        """Format node data for API response"""
        children = []
        for child in sorted(node['children'].values(), key=lambda x: (-x['size_bytes'], x['name'])):
            children.append({
                'name': child['name'],
                'path': child['path'],
                'type': child['type'],
                'size_mb': child['size_mb'],
                'size_bytes': child['size_bytes'],
                'file_count': child['file_count'],
                'dir_count': child['dir_count'],
                'has_children': len(child['children']) > 0
            })
        
        return {
            'name': node['name'],
            'path': node['path'],
            'type': node['type'],
            'size_mb': node['size_mb'],
            'size_bytes': node['size_bytes'],
            'file_count': node['file_count'],
            'dir_count': node['dir_count'],
            'children': children
        }
    
    def get_extension_stats(self, include_files=False):
        """Get statistics grouped by file extension with directory distribution
        
        Args:
            include_files: If True, include full file lists (heavy). If False, only summary stats.
        """
        # Use cache if available
        if self.extensions_cache is not None:
            # If cached data has files but we don't want them, strip them out
            if not include_files:
                return [{
                    'extension': ext['extension'],
                    'file_count': ext['file_count'],
                    'total_size_mb': ext['total_size_mb'],
                    'total_size_bytes': ext['total_size_bytes'],
                    'directories': [{
                        'directory': d['directory'],
                        'file_count': d['file_count'],
                        'total_size_mb': d['total_size_mb'],
                        'total_size_bytes': d['total_size_bytes']
                    } for d in ext['directories']]
                } for ext in self.extensions_cache]
            return self.extensions_cache
        
        if not self.data:
            return []
        
        extension_stats = defaultdict(lambda: {
            'count': 0, 
            'size_bytes': 0, 
            'size_mb': 0.0, 
            'directories': defaultdict(lambda: {'count': 0, 'size_bytes': 0, 'size_mb': 0.0, 'files': []})
        })
        
        for item in self.data['items']:
            if item['type'] == 'file':
                path = Path(item['path'])
                ext = path.suffix.lower() if path.suffix else '(no extension)'
                dirname = str(path.parent)
                
                # Extension-level stats
                extension_stats[ext]['count'] += 1
                extension_stats[ext]['size_bytes'] += item['size_bytes']
                extension_stats[ext]['size_mb'] += item['size_mb']
                
                # Directory-level stats within extension
                extension_stats[ext]['directories'][dirname]['count'] += 1
                extension_stats[ext]['directories'][dirname]['size_bytes'] += item['size_bytes']
                extension_stats[ext]['directories'][dirname]['size_mb'] += item['size_mb']
                
                if include_files:
                    extension_stats[ext]['directories'][dirname]['files'].append({
                        'path': item['path'],
                        'name': path.name,
                        'size_mb': item['size_mb'],
                        'size_bytes': item['size_bytes']
                    })
        
        # Convert to sorted list
        result = []
        for ext, stats in extension_stats.items():
            # Convert directories dict to list
            dir_list = []
            for dirname, dir_stats in stats['directories'].items():
                dir_entry = {
                    'directory': dirname,
                    'file_count': dir_stats['count'],
                    'total_size_mb': round(dir_stats['size_mb'], 2),
                    'total_size_bytes': dir_stats['size_bytes']
                }
                if include_files:
                    dir_entry['files'] = sorted(dir_stats['files'], key=lambda x: x['size_bytes'], reverse=True)
                dir_list.append(dir_entry)
            
            # Sort directories by total size descending
            dir_list.sort(key=lambda x: x['total_size_bytes'], reverse=True)
            
            result.append({
                'extension': ext,
                'file_count': stats['count'],
                'total_size_mb': round(stats['size_mb'], 2),
                'total_size_bytes': stats['size_bytes'],
                'directories': dir_list
            })
        
        # Sort by total size descending
        result.sort(key=lambda x: x['total_size_bytes'], reverse=True)
        return result
    
    def get_extension_files(self, extension, directory=None):
        """Get files for a specific extension and optional directory
        
        Args:
            extension: File extension to filter by
            directory: Optional directory path to filter by
        """
        if not self.data:
            return []
        
        files = []
        for item in self.data['items']:
            if item['type'] == 'file':
                path = Path(item['path'])
                ext = path.suffix.lower() if path.suffix else '(no extension)'
                
                if ext == extension:
                    if directory is None or str(path.parent) == directory:
                        files.append({
                            'path': item['path'],
                            'name': path.name,
                            'size_mb': item['size_mb'],
                            'size_bytes': item['size_bytes'],
                            'directory': str(path.parent)
                        })
        
        # Sort by size descending
        files.sort(key=lambda x: x['size_bytes'], reverse=True)
        return files
    
    def get_extension_directory_contents(self, extension, path=''):
        """Get directory contents filtered by a specific extension
        
        Shows subdirectories that contain files with the extension,
        and files with that extension in the current directory.
        
        Args:
            extension: File extension to filter by
            path: Directory path to explore
        """
        if not self.tree:
            return {'path': path, 'children': []}
        
        # Navigate to the requested path in the tree
        node = self.tree
        if path:
            # Convert absolute path to relative path from root
            root_dir = self.data['metadata'].get('root_directory', '')
            print(f"DEBUG: Root dir: {root_dir}")
            print(f"DEBUG: Requested path: {path}")
            
            if path.startswith(root_dir):
                relative_path = path[len(root_dir):].lstrip(os.sep)
            else:
                relative_path = path
            
            print(f"DEBUG: Relative path: {relative_path}")
            
            # Navigate through the tree
            if relative_path:
                parts = Path(relative_path).parts
                print(f"DEBUG: Path parts: {parts}")
                for i, part in enumerate(parts):
                    if part and part in node.get('children', {}):
                        node = node['children'][part]
                        print(f"DEBUG: Navigated to part {i}: {part}")
                    else:
                        print(f"DEBUG: Could not find part '{part}' in children. Available: {list(node.get('children', {}).keys())[:10]}")
                        return {'path': path, 'children': [], 'extension': extension}
        
        children = []
        
        # Get immediate children (subdirectories and files)
        for name, child in node.get('children', {}).items():
            child_path = child.get('path', os.path.join(path, name) if path else name)
            
            if child['type'] == 'directory':
                # Count files with this extension in this directory tree
                ext_count, ext_size = self._count_extension_in_tree(child, extension)
                
                if ext_count > 0:
                    children.append({
                        'name': name,
                        'path': child_path,
                        'type': 'directory',
                        'size_mb': ext_size,
                        'file_count': ext_count,
                        'dir_count': 0  # Will be calculated if needed
                    })
            else:
                # Check if file has the extension
                file_ext = Path(name).suffix.lower() if Path(name).suffix else '(no extension)'
                if file_ext == extension:
                    children.append({
                        'name': name,
                        'path': child_path,
                        'type': 'file',
                        'size_mb': child['size_mb']
                    })
        
        # Sort: directories first, then by size
        children.sort(key=lambda x: (x['type'] == 'file', -x['size_mb']))
        
        return {
            'path': path,
            'extension': extension,
            'children': children
        }
    
    def _count_extension_in_tree(self, node, extension):
        """Recursively count files with extension in a directory tree
        
        Args:
            node: Tree node to search
            extension: Extension to count
            
        Returns:
            Tuple of (file_count, total_size_mb)
        """
        count = 0
        size = 0.0
        
        for name, child in node.get('children', {}).items():
            if child['type'] == 'file':
                file_ext = Path(name).suffix.lower() if Path(name).suffix else '(no extension)'
                if file_ext == extension:
                    count += 1
                    size += child['size_mb']
            elif child['type'] == 'directory':
                child_count, child_size = self._count_extension_in_tree(child, extension)
                count += child_count
                size += child_size
        
        return count, size

# Global data processor
data_processor = None

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')

@app.route('/api/metadata')
@cache.cached(timeout=300)
def get_metadata():
    """Get summary metadata"""
    if data_processor:
        return jsonify(data_processor.get_metadata())
    return jsonify({'error': 'No data loaded'}), 404

@app.route('/api/directory')
@cache.cached(timeout=300, query_string=True)
def get_directory():
    """Get directory contents"""
    path = request.args.get('path', '')
    if data_processor:
        contents = data_processor.get_directory_contents(path)
        if contents:
            return jsonify(contents)
    return jsonify({'error': 'Directory not found'}), 404

@app.route('/api/extensions')
@cache.cached(timeout=300)
def get_extensions():
    """Get file statistics grouped by extension (lightweight - no file lists)"""
    if data_processor:
        # Don't include file lists in initial load for performance
        return jsonify(data_processor.get_extension_stats(include_files=False))
    return jsonify({'error': 'No data loaded'}), 404

@app.route('/api/extension-files/<extension>')
@cache.cached(timeout=300, query_string=True)
def get_extension_files_route(extension):
    """Get files for a specific extension"""
    if data_processor:
        directory = request.args.get('directory')
        files = data_processor.get_extension_files(extension, directory)
        return jsonify({'files': files, 'count': len(files)})
    return jsonify({'error': 'No data loaded'}), 404

@app.route('/api/extension-directory/<extension>')
@cache.cached(timeout=300, query_string=True)
def get_extension_directory_route(extension):
    """Get directory contents filtered by extension (for drilling down)"""
    if data_processor:
        path = request.args.get('path', '')
        print(f"DEBUG: Extension directory request - extension: {extension}, path: {path}")
        contents = data_processor.get_extension_directory_contents(extension, path)
        print(f"DEBUG: Found {len(contents.get('children', []))} items")
        return jsonify(contents)
    return jsonify({'error': 'No data loaded'}), 404

@app.route('/api/reload')
def reload_data():
    """Reload data from JSON file"""
    global data_processor
    json_file = request.args.get('file', 'disk_usage_report.json')
    try:
        data_processor = DiskDataProcessor(json_file)
        return jsonify({'success': True, 'message': 'Data reloaded successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

def main():
    global data_processor
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Disk Analyzer Web Application',
        epilog='''
Examples:
  %(prog)s                              # Load disk_usage_report.json
  %(prog)s -j myreport.json             # Load custom JSON file
  %(prog)s --cache cache/myreport       # Load from preprocessed cache (FAST!)
  %(prog)s --cache cache/myreport -p 8080  # Custom port
        '''
    )
    parser.add_argument('-j', '--json', default='disk_usage_report.json',
                       help='Path to JSON report file (default: disk_usage_report.json)')
    parser.add_argument('--cache', default=None,
                       help='Load from preprocessed cache (prefix path without extension)')
    parser.add_argument('-p', '--port', type=int, default=5000,
                       help='Port to run the server on (default: 5000)')
    parser.add_argument('-d', '--debug', action='store_true',
                       help='Run in debug mode')
    
    args = parser.parse_args()
    
    # Load data - prefer cache if specified
    try:
        if args.cache:
            print(f"Loading from cache: {args.cache}...")
            data_processor = DiskDataProcessor(cache_prefix=args.cache)
            if not data_processor.data or not data_processor.data.get('metadata'):
                print("\nERROR: Failed to load cache files")
                print(f"\nTo generate cache files, run:")
                print(f"  python3 preprocess_data.py --json <your_report.json> --output {os.path.dirname(args.cache) or 'cache'}")
                return
            print("✓ Cache loaded successfully - Fast mode enabled!")
        elif os.path.exists(args.json):
            print(f"Loading JSON: {args.json}")
            file_size_mb = os.path.getsize(args.json) / (1024 * 1024)
            if file_size_mb > 100:
                print(f"\nWARNING: Large JSON file ({file_size_mb:.1f} MB) detected.")
                print("For faster loading, preprocess first:")
                print(f"  python3 preprocess_data.py --json {args.json} --output cache")
                print(f"  python3 app.py --cache cache/{Path(args.json).stem}\n")
            data_processor = DiskDataProcessor(json_file=args.json)
            if not data_processor.data or not data_processor.data.get('metadata'):
                print("\nERROR: Failed to load JSON data")
                return
            print(f"✓ Loaded data from: {args.json}")
        else:
            print(f"\nERROR: JSON file '{args.json}' not found.")
            print("\nTo generate a report, run:")
            print(f"  python3 disk_analyzer.py --path <directory> -f json -o {args.json}")
            return
        
        print(f"\nStarting web server on http://localhost:{args.port}")
        print("Press Ctrl+C to stop the server\n")
        app.run(debug=args.debug, port=args.port, host='0.0.0.0')
    except KeyboardInterrupt:
        print("\n\nServer stopped by user.")
    except OSError as e:
        print(f"\nERROR: Cannot start web server: {e}")
        if 'Address already in use' in str(e) or 'address in use' in str(e).lower():
            print(f"Port {args.port} is already in use. Try a different port:")
            cache_arg = f"--cache {args.cache}" if args.cache else f"-j {args.json}"
            print(f"  python3 app.py {cache_arg} -p {args.port + 1}")
    except Exception as e:
        print(f"\nERROR: Unexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
