# 💾 Disk Usage Analyzer

> A high-performance disk usage analyzer with an interactive modern web interface for visualizing and analyzing disk space usage by directory and file extension.

[![Python](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Flask](https://img.shields.io/badge/flask-2.0.3+-red.svg)](https://flask.palletsprojects.com/)

**Author:** Kedar Joshi  
**License:** MIT  
**Python Version:** 3.6+

---

## 📋 Table of Contents

- [Features](#-features)
- [Screenshots](#-screenshots)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Usage](#-usage)
  - [Command-Line Tools](#command-line-tools)
  - [Automation Scripts](#automation-scripts)
  - [Web Interface](#web-interface)
- [Performance](#-performance)
- [API Reference](#-api-reference)
- [Error Handling](#-error-handling)
- [Troubleshooting](#-troubleshooting)
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)
- [License](#-license)
- [Changelog](#-changelog)

---

## ✨ Features

### 🚀 Core Functionality
- **High-Performance Scanning**: Multi-threaded directory scanning with configurable workers (up to 64+)
- **Smart Caching**: Flask-Caching for API responses with 5-minute TTL
- **Massive Dataset Support**: Handles multi-GB JSON files (tested with 1.1GB+ files, 3.5M items)
- **Preprocessing System**: Converts large JSON to optimized cache format (SQLite + compressed pickles)
- **Comprehensive Error Handling**: Meaningful error messages with recovery suggestions
- **Real-time Progress**: Progress indicators for large dataset processing

### 🎨 Modern Web Interface
- **Interactive Dashboard**: Modern, responsive UI with Bootstrap 5
- **Dark Mode**: Full dark mode support with theme toggle and localStorage persistence
- **Real-time Statistics**: Total files, directories, and sizes at a glance
- **Hierarchical Navigation**: Drill down through directories without page reloads
- **Extension Analysis**: Analyze disk usage by file type with sortable statistics
- **Smart Search**: Free-text search across files, directories, and extensions
- **Loading Indicators**: Visual feedback for all async operations
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile devices

### 📊 Analysis Features
- **Extension Filtering**: Click any extension to view all matching files grouped by directory
- **Directory Distribution**: See which directories contain specific file types
- **Size Formatting**: Automatic GB/MB display for large sizes (≥1024 MB shows GB)
- **Sortable Tables**: Sort by file count, size, name, or any column
- **CSV Export**: Generate CSV reports for spreadsheet analysis
- **JSON Export**: Structured JSON for programmatic access
- **Text Reports**: Human-readable text format for quick viewing

### ⚡ Performance Features
- **On-Demand Loading**: Files loaded only when directory groups are expanded
- **Compressed Caching**: Gzip compression for metadata and tree structures (~90% size reduction)
- **SQLite Integration**: Fast searches without loading entire dataset
- **API Response Caching**: Reduced server load with intelligent caching
- **Optimized Tree Building**: Bottom-up aggregation for accurate directory sizes
- **Parallel Processing**: Concurrent directory scanning with ThreadPoolExecutor

---

## 📸 Screenshots

### Dashboard - Light Mode
Modern, clean interface with real-time statistics

### Dashboard - Dark Mode
Eye-friendly dark theme with perfect contrast

### File Explorer
Hierarchical directory navigation with drill-down capability

### Extension Analysis
Comprehensive view of file types with directory distribution

---

## 🚀 Quick Start

### One-Command Setup

```bash
# 1. Setup environment (one-time)
./setup_env.sh

# 2. Run complete analysis
./run_analysis.sh --path /path/to/directory

# 3. Start web application
python3 app.py --cache cache/disk_usage_report.json
```

**Open browser**: http://localhost:5000

### Manual 3-Step Workflow

```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Analyze directory
python3 disk_analyzer.py --path /path/to/directory -f json -o report.json

# 3. Preprocess for speed (recommended for files > 100MB)
python3 preprocess_data.py --json report.json --output cache

# 4. Start web server
python3 app.py --cache cache/report
```

---

## 📦 Installation

### Prerequisites

- **Python 3.6+** (tested on 3.11)
- **Flask 2.0.3+**
- **Flask-Caching 2.0.0+**
- **Bash** (for automation scripts)

### Automated Installation

The setup script creates a virtual environment and installs all dependencies:

```bash
chmod +x setup_env.sh
./setup_env.sh
```

**What it does:**
- Creates virtual environment in `./venv`
- Upgrades pip to latest version
- Installs all dependencies from `requirements.txt`
- Checks for existing environment and prompts before recreating
- Provides activation instructions for all shells

### Manual Installation

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate      # bash/zsh
source venv/bin/activate.csh  # tcsh/csh
source venv/bin/activate.fish # fish

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### System Requirements

| Dataset Size | RAM Required | Preprocessing Time | Loading Time (Cached) |
|--------------|--------------|--------------------|-----------------------|
| < 100 MB     | 512 MB       | Not needed         | < 1 second            |
| 100-500 MB   | 1 GB         | 1-3 minutes        | < 2 seconds           |
| 500 MB - 2 GB | 2-4 GB      | 3-10 minutes       | < 5 seconds           |
| > 2 GB       | 8 GB+        | 10-30 minutes      | < 10 seconds          |

---

## 📖 Usage

### Command-Line Tools

#### 1. Disk Analyzer (`disk_analyzer.py`)

Recursively scans directories and generates comprehensive reports.

```bash
# Basic usage
python3 disk_analyzer.py --path /path/to/directory

# Specify output format and filename
python3 disk_analyzer.py --path /data -f json -o data_report

# High-performance scan for large directories
python3 disk_analyzer.py --path /large/dir --workers 64 --max-depth 10

# Generate all formats (JSON, TXT, CSV)
python3 disk_analyzer.py --path /home -f all -o home_analysis
```

**Arguments:**

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--path` | string | **Required.** Directory to analyze | - |
| `-f, --format` | choice | Output format: `json`, `txt`, `csv`, `all` | `all` |
| `-o, --output` | string | Output filename (without extension) | `disk_usage_report` |
| `--max-depth` | int | Maximum directory depth to scan | Unlimited |
| `--workers` | int | Number of parallel worker threads | `32` |

**Examples:**

```bash
# Analyze home directory
python3 disk_analyzer.py --path ~ -f json -o home_report

# Analyze with depth limit (faster for deep hierarchies)
python3 disk_analyzer.py --path /var/log --max-depth 5 -f json

# Maximum performance for massive directories
python3 disk_analyzer.py --path /data --workers 64 --max-depth 8 -f json
```

**Output Files:**
- `report.json` - Structured data for web interface
- `report.txt` - Human-readable summary
- `report.csv` - Spreadsheet-compatible format

**Error Handling:**
- ✅ Validates directory exists and is accessible
- ✅ Checks for permission denied and skips inaccessible files
- ✅ Handles invalid parameters with clear error messages
- ✅ Graceful Ctrl+C interrupt handling (exit code 130)
- ✅ Shows detailed error messages for file I/O failures

#### 2. Preprocessor (`preprocess_data.py`)

Converts large JSON files into optimized cache format for instant web loading.

```bash
# Basic preprocessing
python3 preprocess_data.py --json disk_usage_report.json

# Custom cache directory
python3 preprocess_data.py --json report.json --output /path/to/cache

# Process large file (1GB+)
python3 preprocess_data.py --json large_report.json --output cache
```

**Arguments:**

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `--json` | string | **Required.** Path to JSON report file | - |
| `--output` | string | Output directory for cache files | `cache` |

**Generated Cache Files:**

```
cache/
├── report_metadata.pkl.gz     # Compressed metadata (~KB)
├── report_extensions.pkl.gz   # Extension index with file lists
├── report_tree.pkl.gz         # Complete directory tree
└── report.db                  # SQLite database for searches
```

**Performance Benefits:**
- **Size Reduction**: ~90% compression (1.1GB → ~110MB)
- **Load Time**: 1-2 seconds vs. several minutes
- **Memory Usage**: Reduced by 80%+
- **API Responses**: Instant vs. minutes for large datasets

**Progress Indicators:**
- Shows progress every 100,000 items
- Displays time elapsed and estimated completion
- Reports total processing time

**Error Handling:**
- ✅ Validates JSON file exists and is readable
- ✅ Checks JSON structure integrity
- ✅ Verifies cache directory write permissions
- ✅ Handles corrupted JSON files gracefully
- ✅ Graceful Ctrl+C interrupt handling

#### 3. Web Application (`app.py`)

Starts the interactive Flask web server.

```bash
# Load from cache (recommended for large files)
python3 app.py --cache cache/report

# Load from JSON directly
python3 app.py -j report.json

# Custom port
python3 app.py --cache cache/report -p 8080

# Debug mode with auto-reload
python3 app.py --cache cache/report -d
```

**Arguments:**

| Argument | Type | Description | Default |
|----------|------|-------------|---------|
| `-j, --json` | string | Path to JSON report file | `disk_usage_report.json` |
| `--cache` | string | Load from preprocessed cache (prefix without extension) | - |
| `-p, --port` | int | Server port number | `5000` |
| `-d, --debug` | flag | Enable debug mode with auto-reload | `False` |

**Cache vs. JSON Loading:**

| Mode | Load Time | Extension View | Memory | Recommendation |
|------|-----------|----------------|--------|----------------|
| Cache | 1-2 seconds | Instant | Low | **Recommended for files > 100MB** |
| JSON | Minutes (1GB+) | Slow | High | Only for small files |

**Error Handling:**
- ✅ Validates cache files exist with helpful error messages
- ✅ Shows expected cache file names and generation commands
- ✅ Warns about large JSON files (> 100MB) with preprocessing suggestions
- ✅ Handles port conflicts and suggests alternative ports
- ✅ Graceful server shutdown on Ctrl+C
- ✅ API endpoints return proper HTTP status codes (404, 500)

#### 4. Test Data Generator (`generate_test_data.py`)

Creates realistic test data for development and testing.

```bash
# Generate in default 'test_dir'
python3 generate_test_data.py

# Custom directory
python3 generate_test_data.py --directory my_test_data
```

**Generated Structure:**
- **277+ files** across 20+ file extensions
- **~630 MB** of realistic test data
- **21 nested directories** (source, data, media, logs, etc.)
- **Variety of sizes**: Small files (KB) to large files (100MB+)
- **File types**: Code, data, media, documents, archives, logs

---

### Automation Scripts

#### `setup_env.sh` - Environment Setup

Automates virtual environment creation and dependency installation.

```bash
chmod +x setup_env.sh
./setup_env.sh
```

**Features:**
- Creates Python virtual environment in `./venv`
- Upgrades pip to latest version
- Installs all dependencies from `requirements.txt`
- Checks for existing environment and prompts before recreating
- Provides shell-specific activation instructions (bash/zsh/tcsh/fish)
- Validates successful installation

#### `run_analysis.sh` - Complete Workflow Automation

Runs full analysis and preprocessing in one command.

```bash
# Basic usage
./run_analysis.sh --path /path/to/directory

# Advanced options
./run_analysis.sh --path /large/dir \
                  -f json \
                  -o myreport \
                  --max-depth 10 \
                  --workers 64 \
                  --cache-dir custom_cache

# Skip preprocessing (direct JSON only)
./run_analysis.sh --path /path/to/dir --skip-cache
```

**What It Does:**

1. ✅ Validates virtual environment exists
2. ✅ Runs `disk_analyzer.py` with all provided arguments
3. ✅ Automatically runs `preprocess_data.py` on generated JSON
4. ✅ Creates optimized cache files for instant web loading
5. ✅ Displays ready-to-use commands for viewing results

**Options:**
- Supports all `disk_analyzer.py` arguments
- `--skip-cache` - Skip preprocessing step
- `--cache-dir DIR` - Specify custom cache directory

**Example Output:**

```
✓ Analysis complete!
✓ Preprocessing complete!

To view results, run:
  python3 app.py --cache cache/disk_usage_report.json

Then open: http://localhost:5000
```

---

### Web Interface

#### Overview Tab

**Dashboard Statistics:**
- 📄 **Total Files**: Count of all files scanned
- 📁 **Total Directories**: Count of all directories
- 💾 **Total Size**: Combined size (auto-format GB/MB)

**Features:**
- Modern card-based layout
- Color-coded statistics (blue, green, orange)
- Dark mode with proper contrast
- Real-time data from backend

#### File Explorer Tab

**Navigation:**
- 🗂️ **Directory Tree**: Hierarchical view of all directories
- 🔙 **Back Button**: Return to parent directory
- 📍 **Breadcrumb Path**: Current location indicator
- 🔍 **Drill-Down**: Click any directory to explore

**File/Directory Information:**
- Full path
- Type (file or directory)
- Size in MB/GB
- For directories: file and subdirectory counts

**Search:**
- Free-text search across all files and directories
- Real-time filtering as you type
- Searches paths, names, and extensions

#### Extension Analysis Tab

**Statistics Table:**

| Column | Description | Sortable |
|--------|-------------|----------|
| Extension | File type (e.g., `.py`, `.log`) | ✅ |
| File Count | Total number of files | ✅ |
| Total Size | Combined size (MB/GB) | ✅ (default sort) |

**Sorting:**
- Click column header to sort
- First click: Ascending
- Second click: Descending
- Arrow indicator shows current sort direction (↑/↓)
- Default: Sorted by Total Size (descending)

**Interactive Features:**
- 🖱️ **Click to Filter**: Click any extension to view all matching files
- 📂 **Directory Groups**: Files grouped by containing directory
- 📥 **On-Demand Loading**: Files loaded only when expanding directory groups
- ⏳ **Loading Indicators**: Spinners for async operations
- 🔄 **Reset Filter**: Clear filter and return to overview

**Search:**
- Filter extensions by name
- Real-time results as you type

#### Dark Mode

**Features:**
- 🌙 **Theme Toggle**: Fixed button in top-right corner
- 💾 **Persistence**: Theme preference saved in localStorage
- 🎨 **Full Coverage**: All UI elements properly themed
- 🔄 **Smooth Transitions**: Animated theme switching
- ♿ **Accessibility**: Proper contrast ratios in both modes

**Colors:**
- Light mode: Clean whites and grays
- Dark mode: Deep blues with proper contrast
- Stat cards: Darker gradients in dark mode with white text

---

## ⚡ Performance

### Scan Speed

| Directory Size | File Count | Time | Notes |
|----------------|------------|------|-------|
| Small | < 1,000 | < 1 second | Instant |
| Medium | 1K - 10K | 1-5 seconds | Very fast |
| Large | 10K - 100K | 5-30 seconds | Fast |
| Very Large | 100K - 1M | 1-5 minutes | Acceptable |
| Massive | 1M+ | 5-30 minutes | Use `--workers 64` |

### Preprocessing Speed

**Tested with 1.1GB JSON (3.5M items):**
- Processing Time: ~5 minutes
- Output Size: ~110MB (90% reduction)
- Progress Updates: Every 100,000 items

### Web Application Performance

**Initial Load:**
- Cached (< 100MB): < 1 second
- Cached (1GB+): 1-2 seconds
- JSON (< 100MB): < 5 seconds
- JSON (1GB+): Several minutes

**Runtime Performance:**
- Directory navigation: < 50ms
- Extension view (cached): Instant
- Extension view (JSON, millions of files): Minutes
- Sorting: Instant (client-side)
- On-demand file loading: < 500ms per directory
- API responses (cached): < 10ms

### Optimization Techniques

**Backend Optimizations:**
- Flask-Caching for API responses (5-minute TTL)
- Pre-calculated aggregates (no runtime iteration)
- On-demand file loading (not all at once)
- Compressed pickles with gzip (~90% size reduction)
- SQLite for fast searches
- Bottom-up tree aggregation for accurate sizes

**Frontend Optimizations:**
- Client-side filtering and sorting
- Lazy rendering of large lists
- Efficient DOM updates
- Minimal API calls
- CSS transitions (GPU-accelerated)

**Scanning Optimizations:**
- `os.scandir()` for fastest traversal
- `ThreadPoolExecutor` for parallel processing
- Configurable worker count (up to 64+)
- Optional depth limiting
- Memory-efficient processing (streaming)

---

## 🔌 API Reference

The Flask application exposes REST API endpoints for programmatic access.

### Endpoints

#### `GET /`
Render main web interface

**Response:** HTML page

---

#### `GET /api/metadata`
Get summary metadata about the scanned directory

**Caching:** 5 minutes

**Response:**
```json
{
  "root_directory": "/path/to/scanned",
  "total_files": 15420,
  "total_directories": 2341,
  "total_size_mb": 45678.90,
  "total_size_bytes": 47890123456,
  "scan_duration_seconds": 12.34,
  "timestamp": "2025-11-18T10:30:45"
}
```

**Status Codes:**
- `200 OK` - Success
- `404 Not Found` - No data loaded

---

#### `GET /api/directory?path=/some/path`
Get directory contents for hierarchical navigation

**Parameters:**
- `path` (query, string): Directory path (empty string for root)

**Caching:** 5 minutes (per path)

**Response:**
```json
{
  "path": "/some/path",
  "name": "path",
  "type": "directory",
  "size_mb": 1234.56,
  "size_bytes": 1294967296,
  "file_count": 45,
  "dir_count": 12,
  "children": {
    "subdir1": { ... },
    "file1.txt": { ... }
  }
}
```

**Status Codes:**
- `200 OK` - Success
- `404 Not Found` - Directory not found or no data loaded

---

#### `GET /api/extensions`
Get file statistics grouped by extension (lightweight)

**Caching:** 5 minutes

**Response:**
```json
[
  {
    "extension": ".log",
    "file_count": 1250,
    "total_size_mb": 3456.78,
    "total_size_bytes": 3623878656,
    "directories": [
      {
        "directory": "/var/log",
        "file_count": 850,
        "total_size_mb": 2100.50,
        "total_size_bytes": 2201645056
      }
    ]
  }
]
```

**Notes:**
- Sorted by total size (descending)
- Does NOT include file lists (use `/api/extension-files` for files)
- Includes directory distribution for each extension

**Status Codes:**
- `200 OK` - Success
- `404 Not Found` - No data loaded

---

#### `GET /api/extension-files/{extension}?directory=/some/path`
Get files for a specific extension and optional directory

**Parameters:**
- `extension` (path, string): File extension (e.g., `.log`, `.py`)
- `directory` (query, optional): Filter by directory path

**Caching:** 5 minutes (per extension/directory combination)

**Response:**
```json
{
  "files": [
    {
      "path": "/var/log/app.log",
      "name": "app.log",
      "size_mb": 45.67,
      "size_bytes": 47890123
    }
  ],
  "count": 1
}
```

**Status Codes:**
- `200 OK` - Success
- `404 Not Found` - No data loaded

---

### Error Responses

All errors return JSON with error message:

```json
{
  "error": "Description of what went wrong"
}
```

---

## 🛡️ Error Handling

The application provides comprehensive error handling with meaningful messages throughout.

### Disk Analyzer Errors

| Error Type | Cause | Message Example | Exit Code |
|------------|-------|-----------------|-----------|
| ValueError | Directory doesn't exist | "Directory does not exist: /invalid/path" | 1 |
| ValueError | Not a directory | "Path is not a directory: /file.txt" | 1 |
| ValueError | Permission denied | "Directory is not readable: /restricted" | 1 |
| ValueError | Invalid workers | "max_workers must be at least 1, got 0" | 1 |
| ValueError | Invalid depth | "max_depth must be non-negative, got -1" | 1 |
| IOError | Cannot write report | "Failed to write JSON report to 'report.json': Permission denied" | 1 |
| KeyboardInterrupt | User cancelled | "Analysis interrupted by user. Partial results may be saved." | 130 |

**Example:**
```
ERROR: Directory does not exist: /nonexistent
Please provide a valid directory path.
```

### Preprocessor Errors

| Error Type | Cause | Message Example | Exit Code |
|------------|-------|-----------------|-----------|
| FileNotFoundError | JSON not found | "JSON file not found: report.json" | 1 |
| ValueError | Invalid JSON | "Invalid JSON file 'report.json': Expecting value: line 1 column 1 (char 0)" | 1 |
| IOError | Cannot create cache | "Cannot create cache directory 'cache': Permission denied" | 1 |
| IOError | Cannot write cache | "Failed to write metadata cache: Disk full" | 1 |
| KeyboardInterrupt | User cancelled | "Preprocessing interrupted by user." | 130 |

**Example:**
```
ERROR: Invalid JSON file 'report.json': Expecting value: line 1 column 1
The JSON file may be corrupted or in wrong format.
```

### Web Application Errors

| Error Type | Cause | Message Example | Action |
|------------|-------|-----------------|--------|
| Cache not found | Missing cache files | "Cache files not found" + file list | Shows generation command |
| JSON not found | Missing JSON file | "JSON file not found: report.json" | Shows generation command |
| Invalid JSON | Corrupted JSON | "Invalid JSON structure: missing 'items' key" | Suggests regeneration |
| Port in use | Port conflict | "Port 5000 is already in use" | Suggests alternative port |
| Failed to load | Data loading error | "Failed to load JSON data" | Returns from main() |

**Example:**
```
ERROR: Cache files not found: cache/report_metadata.pkl.gz
Expected files:
  - cache/report_metadata.pkl.gz
  - cache/report_extensions.pkl.gz
  - cache/report_tree.pkl.gz
  - cache/report.db

To generate cache files, run:
  python3 preprocess_data.py --json <json_file> --output cache
```

### Client-Side Error Handling

**JavaScript error handling:**
- API request failures with retry option
- Network timeouts with user notification
- Empty data sets with helpful messages
- Loading state management
- User-friendly error displays

**Example:**
```javascript
catch (error) {
    console.error('Error loading metadata:', error);
    container.innerHTML = `
        <div class="alert alert-danger">
            <i class="bi bi-exclamation-triangle"></i>
            Error loading metadata. Please refresh the page.
        </div>
    `;
}
```

---

## 🔧 Troubleshooting

### Common Issues

#### "JSON file not found"

**Cause:** No JSON report has been generated yet.

**Solution:**
```bash
python3 disk_analyzer.py --path /your/directory -f json -o report.json
```

---

#### "Cache files not found"

**Cause:** Preprocessing hasn't been run on the JSON file.

**Solution:**
```bash
python3 preprocess_data.py --json report.json --output cache
```

---

#### "Port 5000 already in use"

**Cause:** Another process is using port 5000.

**Solution:**
```bash
# Option 1: Use different port
python3 app.py --cache cache/report -p 8080

# Option 2: Find and kill process using port 5000
lsof -ti:5000 | xargs kill -9  # Unix/Linux/Mac
netstat -ano | findstr :5000   # Windows
```

---

#### "Permission denied" during scan

**Cause:** Insufficient permissions to read certain directories.

**Solution:** The analyzer automatically skips inaccessible files and continues. If you need to scan restricted directories:
```bash
sudo python3 disk_analyzer.py --path /restricted -f json -o report.json
```

---

#### "Module 'flask' not found"

**Cause:** Dependencies not installed.

**Solution:**
```bash
# Option 1: Use setup script
./setup_env.sh

# Option 2: Manual installation
pip install -r requirements.txt
```

---

#### Web page shows "No data loaded"

**Causes:**
- JSON file path incorrect
- Cache files corrupted or incomplete
- JSON structure invalid

**Solutions:**
```bash
# 1. Verify file exists
ls -lh report.json

# 2. Try direct JSON loading with debug
python3 app.py -j report.json -d

# 3. Regenerate cache
python3 preprocess_data.py --json report.json --output cache

# 4. Regenerate report entirely
python3 disk_analyzer.py --path /your/dir -f json -o report.json
```

---

#### Preprocessing very slow or hangs

**Causes:**
- Very large dataset (millions of items)
- Low available memory
- Disk I/O bottleneck

**Solutions:**
```bash
# 1. Close other applications (free RAM)

# 2. Check available memory
free -h  # Linux
top      # Unix/Mac

# 3. Use SSD storage for cache if available

# 4. Process smaller dataset (limit depth)
python3 disk_analyzer.py --path /large --max-depth 8 -f json
```

---

#### Out of memory error

**Cause:** Dataset too large for available RAM.

**Solutions:**
```bash
# 1. Limit scan depth
python3 disk_analyzer.py --path /large --max-depth 5 -f json

# 2. Increase system swap space

# 3. Use a machine with more RAM

# 4. Process directory in smaller chunks
python3 disk_analyzer.py --path /large/subdir1 -f json -o part1.json
python3 disk_analyzer.py --path /large/subdir2 -f json -o part2.json
```

---

#### Dark mode icons/text not visible

**Status:** Fixed in current version (v2.0+)

Stat cards now use proper dark mode colors with white text/icons.

---

#### API responses very slow

**Causes:**
- Loading from large JSON without preprocessing
- Cache not enabled
- Flask-Caching not installed

**Solutions:**
```bash
# 1. Use preprocessing
python3 preprocess_data.py --json report.json --output cache
python3 app.py --cache cache/report

# 2. Verify Flask-Caching installed
pip list | grep Flask-Caching

# 3. Reinstall dependencies
pip install -r requirements.txt
```

---

#### Loading indicators don't show

**Status:** Fixed in current version (v2.0+)

All async operations now have loading spinners.

---

## 📁 Project Structure

```
disk_analyzer/
├── disk_analyzer.py           # Core analyzer script (418 lines)
│   ├── DiskAnalyzer class
│   ├── Multi-threaded scanning
│   ├── Report generation (JSON/TXT/CSV)
│   └── Command-line interface
│
├── app.py                      # Flask web application (592 lines)
│   ├── DiskDataProcessor class
│   ├── Flask-Caching integration
│   ├── REST API endpoints
│   └── Error handling
│
├── preprocess_data.py          # Large file optimizer (373 lines)
│   ├── JSON to cache converter
│   ├── SQLite database creation
│   ├── Tree building with sizes
│   └── Progress indicators
│
├── generate_test_data.py       # Test data generator (330 lines)
│   ├── Multi-format file creation
│   ├── Nested directory structure
│   └── Realistic file sizes
│
├── setup_env.sh                # Environment setup (executable)
│   ├── Virtual environment creation
│   ├── Dependency installation
│   └── Shell-specific instructions
│
├── run_analysis.sh             # Analysis automation (executable)
│   ├── Full workflow automation
│   ├── Preprocessing integration
│   └── Result display
│
├── requirements.txt            # Python dependencies
│   ├── Flask>=2.0.3
│   └── Flask-Caching>=2.0.0
│
├── README.md                   # This comprehensive guide
├── LICENSE                     # MIT License
├── .gitignore                  # Git ignore patterns
│
├── templates/
│   ├── index.html             # Main web interface (850 lines)
│   │   ├── Dashboard with stats
│   │   ├── File explorer tab
│   │   ├── Extension analysis tab
│   │   ├── Dark mode CSS
│   │   └── Theme toggle
│   └── index.html.backup      # Backup before dark mode
│
├── static/
│   └── app.js                 # Client-side JavaScript (640 lines)
│       ├── Theme management
│       ├── API calls
│       ├── Extension filtering
│       ├── On-demand loading
│       └── Loading indicators
│
├── cache/                     # Preprocessed cache files (gitignored)
│   ├── report_metadata.pkl.gz
│   ├── report_extensions.pkl.gz
│   ├── report_tree.pkl.gz
│   └── report.db
│
└── test_dir/                  # Test data directory (gitignored)
    ├── source/               # Code files
    ├── data/                 # Data files
    ├── media/                # Media files
    ├── documents/            # Documents
    └── logs/                 # Log files
```

**Total Lines of Code:**
- Python: ~1,713 lines (core functionality)
- Shell scripts: ~150 lines (automation)
- HTML/CSS: ~850 lines (web interface)
- JavaScript: ~640 lines (client-side logic)
- **Total: ~3,353 lines**

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### Getting Started

1. **Fork the repository**
2. **Clone your fork**
   ```bash
   git clone https://github.com/yourusername/disk_analyzer.git
   cd disk_analyzer
   ```
3. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Set up development environment**
   ```bash
   ./setup_env.sh
   source venv/bin/activate
   ```

### Making Changes

1. **Make your changes**
   - Follow existing code style
   - Add comprehensive error handling
   - Update documentation
   - Add comments for complex logic

2. **Test thoroughly**
   ```bash
   # Test with small dataset
   python3 disk_analyzer.py --path test_dir -f json
   
   # Test preprocessing
   python3 preprocess_data.py --json disk_usage_report.json
   
   # Test web interface
   python3 app.py --cache cache/disk_usage_report.json
   
   # Test with large dataset (if available)
   ```

3. **Update documentation**
   - Update README.md if adding features
   - Add docstrings to new functions
   - Update API reference if changing endpoints

### Code Guidelines

**Python:**
- Follow PEP 8 style guide
- Use type hints where applicable
- Add comprehensive docstrings
- Handle all exceptions with meaningful messages
- Use f-strings for formatting
- Keep functions focused and single-purpose

**JavaScript:**
- Use modern ES6+ syntax
- Add JSDoc comments for functions
- Handle all async errors
- Provide user feedback for all actions
- Keep functions small and testable

**Error Handling:**
- Always validate inputs
- Provide clear error messages
- Suggest recovery actions
- Use appropriate exit codes
- Log errors for debugging

**Performance:**
- Profile code for bottlenecks
- Use appropriate data structures
- Minimize API calls
- Cache expensive computations
- Consider memory usage

### Submitting Changes

1. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add: Brief description of changes"
   ```

2. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

3. **Create a Pull Request**
   - Describe your changes in detail
   - Reference any related issues
   - Include screenshots for UI changes
   - List any breaking changes

### Reporting Issues

When reporting bugs or requesting features, please include:

- **Bug Reports:**
  - Python version
  - Operating system
  - Dataset size (number of files/directories)
  - Full error message and traceback
  - Steps to reproduce
  - Expected vs. actual behavior

- **Feature Requests:**
  - Clear description of the feature
  - Use case and benefits
  - Potential implementation approach
  - Any related features

### Development Setup

**Recommended Tools:**
- Python 3.11+ for development
- VS Code with Python extension
- Browser DevTools for frontend debugging
- Git for version control

**Running Tests:**
```bash
# Generate test data
python3 generate_test_data.py --directory test_dir

# Run analysis
python3 disk_analyzer.py --path test_dir -f json

# Test preprocessing
python3 preprocess_data.py --json disk_usage_report.json

# Test web app
python3 app.py --cache cache/disk_usage_report.json -d
```

---

## 📄 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2025 Kedar Joshi

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

See [LICENSE](LICENSE) file for the complete license text.

---

## 📝 Changelog

### Version 2.0.0 (2025-11-18)

**Major Features:**
- ✨ Comprehensive error handling throughout entire codebase
- ✨ Flask-Caching implementation for API responses (5-minute TTL)
- ✨ Dark mode with theme toggle and localStorage persistence
- ✨ Modern UI redesign with CSS variables and improved aesthetics
- ✨ Loading indicators for all async operations
- ✨ On-demand file loading for extension directory groups

**Improvements:**
- 📝 Complete documentation rewrite with comprehensive README
- 🐛 Fixed dark mode visibility issues for stat cards (proper gradients and white text)
- 🚀 Performance optimizations for large datasets
- 🛡️ Enhanced error messages with recovery suggestions
- ⚡ Query-aware caching for directory and extension-files endpoints
- 📊 Improved progress indicators for preprocessing (every 100k items)
- 🎨 Full-width layout with container-fluid
- 🔄 Smooth theme transitions

**Bug Fixes:**
- Fixed double-counting in total size calculation
- Fixed directory sizes showing 0 MB
- Fixed preprocessing KeyError for missing size_bytes
- Fixed JavaScript extraction to separate file
- Fixed stat card colors in dark mode

**New Files:**
- `static/app.js` - Extracted JavaScript (640 lines)
- `requirements.txt` - Updated with Flask-Caching
- `README.md` - Comprehensive documentation

**Technical:**
- Replaced pathlib with os.path for better compatibility
- Added argparse to all Python scripts
- Standardized CLI arguments (--path, --json, --output, --directory)
- Created automation scripts (setup_env.sh, run_analysis.sh)
- Added comprehensive error handling to all functions
- Implemented proper HTTP status codes for API errors

---

### Version 1.0.0 (2025-11-15)

**Initial Release:**
- 🎉 Core disk analyzer with recursive scanning
- 📊 Flask web application with Bootstrap 5 UI
- 🗂️ Interactive file explorer with drill-down navigation
- 📁 Extension analysis with sortable statistics
- 🔍 Search functionality (files, directories, extensions)
- ⚡ Multi-threaded scanning with ThreadPoolExecutor
- 💾 JSON/TXT/CSV output formats
- 🚀 Preprocessing system for large files
- 🧪 Test data generator
- 📝 Initial documentation

**Features:**
- Parallel directory scanning (32 workers default)
- Hierarchical tree structure with sizes
- Extension-based file grouping
- Directory distribution for extensions
- GB/MB automatic formatting
- RESTful API endpoints
- Responsive Bootstrap UI
- SQLite database for searches

---

## 🙏 Acknowledgments

- **Bootstrap 5** - Modern responsive UI framework
- **Bootstrap Icons** - Comprehensive icon library
- **Flask** - Lightweight Python web framework
- **Flask-Caching** - Simple and powerful caching solution

---

## 📧 Contact

**Kedar Joshi**

For questions, suggestions, or issues, please use the [GitHub issue tracker](https://github.com/yourusername/disk_analyzer/issues).

---

## ⭐ Star History

If you find this project useful, please consider giving it a star on GitHub!

---

## 🚀 Quick Command Reference

```bash
# Setup (one-time)
./setup_env.sh

# Analyze directory
python3 disk_analyzer.py --path /your/directory -f json

# Preprocess (recommended for large files)
python3 preprocess_data.py --json disk_usage_report.json

# Start web app
python3 app.py --cache cache/disk_usage_report.json

# Complete workflow (automated)
./run_analysis.sh --path /your/directory

# Open browser
http://localhost:5000
```

---

## 💡 Tips & Tricks

**For Best Performance:**
1. Always preprocess files > 100MB
2. Use `--workers 64` for massive directories
3. Limit depth with `--max-depth 10` for deep hierarchies
4. Use SSD storage for cache files
5. Close other applications during preprocessing

**For Large Datasets (TB+):**
1. Use automation script: `./run_analysis.sh`
2. Monitor RAM usage during preprocessing
3. Consider processing in chunks if needed
4. Always use cache mode for web app
5. Increase worker count for faster scanning

**For Development:**
1. Use debug mode: `python3 app.py -d`
2. Generate test data: `python3 generate_test_data.py`
3. Test with small datasets first
4. Check error messages carefully
5. Use browser DevTools for frontend debugging

---

<div align="center">

**Built with ❤️ by Kedar Joshi**

[⬆ Back to Top](#-disk-usage-analyzer)

</div>
