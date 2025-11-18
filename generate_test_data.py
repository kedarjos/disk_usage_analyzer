#!/usr/bin/env python3
"""
Generate complex test data with various file types and nested directories

Copyright (c) 2025 Kedar Joshi
Licensed under the MIT License
"""

import os
import random
import string
from pathlib import Path

def random_string(length=10):
    """Generate random string"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def create_file(path, size_mb):
    """Create a file with specific size"""
    os.makedirs(path.parent, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(os.urandom(int(size_mb * 1024 * 1024)))

def generate_test_data(base_dir='test_dir'):
    """Generate complex test directory structure"""
    base_path = Path(base_dir)
    
    # Clean up existing test_dir
    if base_path.exists():
        import shutil
        shutil.rmtree(base_path)
    
    base_path.mkdir()
    
    print(f"Generating complex test data in {base_dir}...")
    
    # Define file types and their typical sizes
    file_types = {
        '.py': (0.01, 0.5),      # Python files: 10KB - 500KB
        '.js': (0.01, 0.3),      # JavaScript: 10KB - 300KB
        '.json': (0.001, 0.1),   # JSON: 1KB - 100KB
        '.txt': (0.001, 0.05),   # Text: 1KB - 50KB
        '.log': (0.1, 2.0),      # Logs: 100KB - 2MB
        '.csv': (0.05, 1.0),     # CSV: 50KB - 1MB
        '.xml': (0.01, 0.5),     # XML: 10KB - 500KB
        '.md': (0.001, 0.02),    # Markdown: 1KB - 20KB
        '.jpg': (0.5, 5.0),      # Images: 500KB - 5MB
        '.png': (0.2, 3.0),      # PNG: 200KB - 3MB
        '.pdf': (1.0, 10.0),     # PDF: 1MB - 10MB
        '.zip': (5.0, 50.0),     # Archives: 5MB - 50MB
        '.mp4': (10.0, 100.0),   # Video: 10MB - 100MB
        '.mp3': (3.0, 10.0),     # Audio: 3MB - 10MB
        '.exe': (1.0, 20.0),     # Executables: 1MB - 20MB
        '.dll': (0.5, 5.0),      # Libraries: 500KB - 5MB
        '.so': (0.5, 5.0),       # Shared libraries: 500KB - 5MB
        '.html': (0.005, 0.1),   # HTML: 5KB - 100KB
        '.css': (0.005, 0.2),    # CSS: 5KB - 200KB
        '.sql': (0.01, 1.0),     # SQL: 10KB - 1MB
    }
    
    # Create directory structure
    directories = [
        'source/python',
        'source/javascript',
        'source/web/frontend',
        'source/web/backend',
        'data/raw',
        'data/processed',
        'data/cache',
        'documents/reports',
        'documents/specifications',
        'media/images',
        'media/videos',
        'media/audio',
        'logs/application',
        'logs/system',
        'builds/release',
        'builds/debug',
        'archives/backups',
        'configs',
        'temp',
        'assets/fonts',
        'assets/icons',
    ]
    
    # Create directories
    for dir_path in directories:
        (base_path / dir_path).mkdir(parents=True, exist_ok=True)
    
    # Generate files
    file_count = 0
    total_size = 0
    
    # Source files - Python files in multiple directories
    for i in range(15):
        ext = '.py'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'source/python/module_{i}.py', size)
        file_count += 1
        total_size += size
    
    # Python files in other directories
    for i in range(8):
        ext = '.py'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'source/web/backend/api_{i}.py', size)
        file_count += 1
        total_size += size
    
    for i in range(5):
        ext = '.py'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'builds/debug/test_{i}.py', size)
        file_count += 1
        total_size += size
    
    # JavaScript files in multiple directories
    for i in range(12):
        ext = '.js'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'source/javascript/script_{i}.js', size)
        file_count += 1
        total_size += size
    
    for i in range(8):
        ext = '.js'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'source/web/frontend/app_{i}.js', size)
        file_count += 1
        total_size += size
    
    # Web files
    for i in range(15):
        ext = '.html'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'source/web/frontend/page_{i}.html', size)
        file_count += 1
        total_size += size
    
    for i in range(12):
        ext = '.css'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'source/web/frontend/style_{i}.css', size)
        file_count += 1
        total_size += size
    
    # Data files - JSON in multiple locations
    for i in range(20):
        ext = '.json'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'data/raw/data_{i}.json', size)
        file_count += 1
        total_size += size
    
    for i in range(8):
        ext = '.json'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'configs/settings_{i}.json', size)
        file_count += 1
        total_size += size
    
    for i in range(5):
        ext = '.json'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'source/web/frontend/config_{i}.json', size)
        file_count += 1
        total_size += size
    
    for i in range(20):
        ext = '.csv'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'data/processed/dataset_{i}.csv', size)
        file_count += 1
        total_size += size
    
    # Documents
    for i in range(10):
        ext = '.pdf'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'documents/reports/report_{i}.pdf', size)
        file_count += 1
        total_size += size
    
    for i in range(15):
        ext = '.md'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'documents/specifications/spec_{i}.md', size)
        file_count += 1
        total_size += size
    
    # Media files
    for i in range(8):
        ext = '.jpg'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'media/images/photo_{i}.jpg', size)
        file_count += 1
        total_size += size
    
    for i in range(6):
        ext = '.png'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'media/images/graphic_{i}.png', size)
        file_count += 1
        total_size += size
    
    for i in range(3):
        ext = '.mp4'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'media/videos/video_{i}.mp4', size)
        file_count += 1
        total_size += size
    
    for i in range(5):
        ext = '.mp3'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'media/audio/track_{i}.mp3', size)
        file_count += 1
        total_size += size
    
    # Logs - distributed across multiple directories
    for i in range(15):
        ext = '.log'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'logs/application/app_{i}.log', size)
        file_count += 1
        total_size += size
    
    for i in range(12):
        ext = '.log'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'logs/system/sys_{i}.log', size)
        file_count += 1
        total_size += size
    
    # Additional log files in different locations
    for i in range(8):
        ext = '.log'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'builds/release/build_{i}.log', size)
        file_count += 1
        total_size += size
    
    for i in range(6):
        ext = '.log'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'temp/debug_{i}.log', size)
        file_count += 1
        total_size += size
    
    # Archives
    for i in range(5):
        ext = '.zip'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'archives/backups/backup_{i}.zip', size)
        file_count += 1
        total_size += size
    
    # Executables and libraries
    for i in range(8):
        ext = '.exe'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'builds/release/app_{i}.exe', size)
        file_count += 1
        total_size += size
    
    for i in range(12):
        ext = '.dll'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'builds/release/lib_{i}.dll', size)
        file_count += 1
        total_size += size
    
    for i in range(10):
        ext = '.so'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'builds/debug/lib_{i}.so', size)
        file_count += 1
        total_size += size
    
    # Config and text files
    for i in range(20):
        ext = '.txt'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'temp/temp_{i}.txt', size)
        file_count += 1
        total_size += size
    
    for i in range(8):
        ext = '.xml'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'configs/config_{i}.xml', size)
        file_count += 1
        total_size += size
    
    for i in range(5):
        ext = '.sql'
        size = random.uniform(*file_types[ext])
        create_file(base_path / f'data/cache/query_{i}.sql', size)
        file_count += 1
        total_size += size
    
    print(f"\n✅ Test data generation complete!")
    print(f"   Total files: {file_count}")
    print(f"   Total size: {total_size:.2f} MB")
    print(f"   Directories: {len(directories)}")
    print(f"\nDirectory structure:")
    for dir_path in sorted(directories):
        files_in_dir = len(list((base_path / dir_path).glob('*')))
        print(f"   {dir_path}: {files_in_dir} files")

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate complex test data with various file types',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s
  %(prog)s --directory my_test_data
        '''
    )
    
    parser.add_argument('--directory', default='test_dir', help='Output directory for test data (default: test_dir)')
    
    args = parser.parse_args()
    
    generate_test_data(args.directory)
    print(f"\nNow run: python3 disk_analyzer.py --path {args.directory} -f json -o disk_usage_report.json")
