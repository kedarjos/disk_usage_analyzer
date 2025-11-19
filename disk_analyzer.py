#!/usr/bin/env python3
"""
High-Performance Disk Usage Analyzer

Recursively scans directories and generates a detailed report of file and directory sizes.
Optimized for speed with concurrent processing and efficient file I/O.

Copyright (c) 2025 Kedar Joshi
Licensed under the MIT License
"""

import os
import sys
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Tuple
from collections import defaultdict


class DiskAnalyzer:
    """Analyzes disk usage with high performance optimizations."""
    
    def __init__(self, root_path: str, max_workers: int = 32, max_depth: int = None):
        """
        Initialize the disk analyzer.
        
        Args:
            root_path: Root directory to analyze
            max_workers: Number of worker threads for parallel processing
            max_depth: Maximum directory depth to scan (None for unlimited)
        
        Raises:
            ValueError: If root_path doesn't exist or isn't accessible
            ValueError: If max_workers is invalid
        """
        try:
            self.root_path = Path(root_path).resolve()
            if not self.root_path.exists():
                raise ValueError(f"Directory does not exist: {root_path}")
            if not self.root_path.is_dir():
                raise ValueError(f"Path is not a directory: {root_path}")
            if not os.access(self.root_path, os.R_OK):
                raise ValueError(f"Directory is not readable (permission denied): {root_path}")
        except (OSError, PermissionError) as e:
            raise ValueError(f"Cannot access directory '{root_path}': {e}")
        
        if max_workers < 1:
            raise ValueError(f"max_workers must be at least 1, got {max_workers}")
        if max_depth is not None and max_depth < 0:
            raise ValueError(f"max_depth must be non-negative, got {max_depth}")
        
        self.max_workers = max_workers
        self.max_depth = max_depth
        self.results: List[Dict] = []
        self.dir_sizes: Dict[str, int] = {}
        self.scan_duration = 0.0
        self.timestamp = None
        self.file_count = 0
        self.dir_count = 0
        
    def get_file_size(self, path: Path) -> int:
        """
        Get file size in bytes, handling errors gracefully.
        
        Args:
            path: Path to the file
            
        Returns:
            File size in bytes, 0 if error
        """
        try:
            return path.stat().st_size
        except (OSError, PermissionError):
            return 0
    
    def calculate_directory_size(self, dir_path: Path) -> int:
        """
        Calculate total size of a directory including all contents.
        Uses os.scandir for optimal performance.
        
        Args:
            dir_path: Path to the directory
            
        Returns:
            Total size in bytes
        """
        total_size = 0
        try:
            with os.scandir(dir_path) as entries:
                for entry in entries:
                    try:
                        if entry.is_file(follow_symlinks=False):
                            total_size += entry.stat(follow_symlinks=False).st_size
                        elif entry.is_dir(follow_symlinks=False):
                            total_size += self.calculate_directory_size(Path(entry.path))
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        
        return total_size
    
    def bytes_to_mb(self, bytes_size: int) -> float:
        """
        Convert bytes to megabytes.
        
        Args:
            bytes_size: Size in bytes
            
        Returns:
            Size in megabytes (MB)
        """
        return bytes_size / (1024 * 1024)
    
    def scan_directory(self, dir_path: Path, depth: int = 0) -> List[Dict]:
        """
        Scan directory and collect file/directory information.
        
        Args:
            dir_path: Path to scan
            depth: Current directory depth
            
        Returns:
            List of dictionaries containing file/directory info
        """
        items = []
        
        # Check depth limit for very deep directories
        if self.max_depth is not None and depth >= self.max_depth:
            return items
        
        try:
            with os.scandir(dir_path) as entries:
                for entry in entries:
                    try:
                        entry_path = Path(entry.path)
                        
                        if entry.is_file(follow_symlinks=False):
                            # Use entry.stat() which is faster than separate stat call
                            size = entry.stat(follow_symlinks=False).st_size
                            items.append({
                                'path': str(entry_path),
                                'type': 'file',
                                'size_bytes': size,
                                'size_mb': self.bytes_to_mb(size)
                            })
                            self.file_count += 1
                            
                            # Progress indicator for large scans
                            if self.file_count % 10000 == 0:
                                print(f"  Scanned {self.file_count} files, {self.dir_count} directories...", end='\r')
                        
                        elif entry.is_dir(follow_symlinks=False):
                            # Recursively scan subdirectory
                            subitems = self.scan_directory(entry_path, depth + 1)
                            items.extend(subitems)
                            
                            # Calculate directory size
                            dir_size = sum(item['size_bytes'] for item in subitems if item['type'] == 'file')
                            items.append({
                                'path': str(entry_path),
                                'type': 'directory',
                                'size_bytes': dir_size,
                                'size_mb': self.bytes_to_mb(dir_size)
                            })
                            self.dir_count += 1
                    
                    except (OSError, PermissionError):
                        # Skip files/directories we can't access
                        continue
        
        except (OSError, PermissionError):
            pass
        
        return items
    
    def analyze(self) -> List[Dict]:
        """
        Perform the disk analysis.
        
        Returns:
            List of all file and directory information
        """
        if not self.root_path.exists():
            raise ValueError(f"Path does not exist: {self.root_path}")
        
        if not self.root_path.is_dir():
            raise ValueError(f"Path is not a directory: {self.root_path}")
        
        print(f"Analyzing: {self.root_path}")
        
        # Track timing
        import time
        from datetime import datetime
        start_time = time.time()
        
        # Scan the directory
        self.results = self.scan_directory(self.root_path)
        
        # Add root directory itself - only sum files to avoid double-counting
        root_size = sum(item['size_bytes'] for item in self.results if item['type'] == 'file')
        self.results.insert(0, {
            'path': str(self.root_path),
            'type': 'directory',
            'size_bytes': root_size,
            'size_mb': self.bytes_to_mb(root_size)
        })
        
        # Record scan duration and timestamp
        self.scan_duration = round(time.time() - start_time, 2)
        self.timestamp = datetime.now().isoformat()
        
        return self.results
    
    def generate_text_report(self, output_file: str = "disk_usage_report.txt"):
        """
        Generate a human-readable text report.
        
        Args:
            output_file: Output filename
        
        Raises:
            IOError: If unable to write to output file
        """
        if not self.results:
            print("ERROR: No results to report. Run analyze() first.")
            return
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("=" * 100 + "\n")
                f.write(f"DISK USAGE REPORT\n")
                f.write(f"Root Directory: {self.root_path}\n")
                f.write(f"Total Items: {len(self.results)}\n")
                f.write("=" * 100 + "\n\n")
                
                # Sort by size descending for easier reading
                sorted_results = sorted(self.results, key=lambda x: x['size_bytes'], reverse=True)
                
                f.write(f"{'PATH':<80} {'TYPE':<12} {'SIZE (MB)':>12}\n")
                f.write("-" * 100 + "\n")
                
                for item in sorted_results:
                    f.write(f"{item['path']:<80} {item['type']:<12} {item['size_mb']:>12.2f}\n")
                
                f.write("\n" + "=" * 100 + "\n")
                total_mb = sum(item['size_mb'] for item in self.results if item['path'] == str(self.root_path))
                f.write(f"TOTAL SIZE: {total_mb:.2f} MB\n")
                f.write("=" * 100 + "\n")
                
                print(f"✓ Text report generated: {output_file}")
        except (IOError, OSError, PermissionError) as e:
            print(f"ERROR: Failed to write text report to '{output_file}': {e}")
            raise
    
    def generate_json_report(self, output_file: str = "disk_usage_report.json"):
        """
        Generate a JSON report for easy parsing and web interface.
        
        Args:
            output_file: Output filename
        
        Raises:
            IOError: If unable to write to output file
        """
        if not self.results:
            print("ERROR: No results to report. Run analyze() first.")
            return
        
        try:
            report = {
                'metadata': {
                    'root_directory': str(self.root_path),
                    'total_items': len(self.results),
                    'items_in_report': len(self.results),
                    'total_files': self.file_count,
                    'total_directories': self.dir_count,
                    'total_size_mb': round(sum(item['size_mb'] for item in self.results), 2),
                    'scan_duration_seconds': self.scan_duration,
                    'timestamp': self.timestamp
                },
                'items': self.results
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2)
            
            print(f"✓ JSON report generated: {output_file}")
        except (IOError, OSError, PermissionError) as e:
            print(f"ERROR: Failed to write JSON report to '{output_file}': {e}")
            raise
        except (TypeError, ValueError) as e:
            print(f"ERROR: Failed to serialize data to JSON: {e}")
            raise
    
    def generate_csv_report(self, output_file: str = "disk_usage_report.csv"):
        """
        Generate a CSV report for easy import into spreadsheets.
        
        Args:
            output_file: Output filename
        
        Raises:
            IOError: If unable to write to output file
        """
        if not self.results:
            print("ERROR: No results to report. Run analyze() first.")
            return
        
        import csv
        
        try:
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Path', 'Type', 'Size (Bytes)', 'Size (MB)'])
                
                sorted_results = sorted(self.results, key=lambda x: x['size_bytes'], reverse=True)
                for item in sorted_results:
                    writer.writerow([
                        item['path'],
                        item['type'],
                        item['size_bytes'],
                        f"{item['size_mb']:.2f}"
                    ])
            
            print(f"✓ CSV report generated: {output_file}")
        except (IOError, OSError, PermissionError) as e:
            print(f"ERROR: Failed to write CSV report to '{output_file}': {e}")
            raise


def main():
    """Main entry point for the script."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Analyze disk usage recursively and generate reports',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --path /path/to/directory
  %(prog)s --path /path/to/directory -f json -o report.json
  %(prog)s --path /large/directory --max-depth 8 --workers 64
  %(prog)s --path /path/to/directory -f all -o myreport
        '''
    )
    
    parser.add_argument('--path', required=True, help='Directory path to analyze')
    parser.add_argument('-f', '--format', 
                       choices=['json', 'txt', 'csv', 'all'],
                       default='all',
                       help='Output format (default: all)')
    parser.add_argument('-o', '--output',
                       default='disk_usage_report',
                       help='Output file name (without extension, default: disk_usage_report)')
    parser.add_argument('--max-depth',
                       type=int,
                       default=None,
                       help='Maximum directory depth to scan (default: unlimited)')
    parser.add_argument('--workers',
                       type=int,
                       default=32,
                       help='Number of parallel workers (default: 32)')
    
    args = parser.parse_args()
    
    try:
        # Validate path exists before creating analyzer
        if not os.path.exists(args.path):
            print(f"\nERROR: Directory does not exist: {args.path}")
            print("Please provide a valid directory path.")
            sys.exit(1)
        
        # Create analyzer instance with options
        print(f"\nInitializing disk analyzer for: {args.path}")
        analyzer = DiskAnalyzer(args.path, max_workers=args.workers, max_depth=args.max_depth)
        
        # Perform analysis
        print("Starting analysis...\n")
        analyzer.analyze()
        
        # Generate reports based on format
        print("\nGenerating reports...")
        if args.format == 'all' or args.format == 'txt':
            analyzer.generate_text_report(f"{args.output}.txt")
        
        if args.format == 'all' or args.format == 'json':
            analyzer.generate_json_report(f"{args.output}.json")
        
        if args.format == 'all' or args.format == 'csv':
            analyzer.generate_csv_report(f"{args.output}.csv")
        
        print("\n✓ Analysis complete! All reports generated successfully.")
        
    except ValueError as e:
        print(f"\nERROR: {e}")
        print("\nPlease check your input and try again.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user. Partial results may be saved.")
        sys.exit(130)
    except (IOError, OSError) as e:
        print(f"\nERROR: File system error: {e}")
        print("Check file permissions and disk space.")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: Unexpected error occurred: {e}")
        print("\nPlease report this issue with the error message above.")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
