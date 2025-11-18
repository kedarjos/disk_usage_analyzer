#!/bin/bash
#
# Run Disk Analyzer with Preprocessing
# 
# This script runs disk_analyzer.py with all provided arguments,
# then automatically preprocesses the output JSON for fast web viewing.
#
# Copyright (c) 2025 Kedar Joshi
# Licensed under the MIT License

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/venv"
PYTHON="${VENV_DIR}/bin/python3"

# Check if virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Error: Virtual environment not found at $VENV_DIR"
    echo "Please run setup_env.sh first:"
    echo "  ./setup_env.sh"
    exit 1
fi

# Check if python exists in venv
if [ ! -f "$PYTHON" ]; then
    echo "Error: Python not found in virtual environment"
    echo "Please run setup_env.sh first:"
    echo "  ./setup_env.sh"
    exit 1
fi

# Show usage if no arguments
if [ $# -eq 0 ]; then
    echo "Usage: $0 --path <directory> [options]"
    echo ""
    echo "Required:"
    echo "  --path PATH          Directory path to analyze"
    echo ""
    echo "Options:"
    echo "  -f, --format FORMAT  Output format: json, txt, csv, all (default: all)"
    echo "  -o, --output NAME    Output file name without extension (default: disk_usage_report)"
    echo "  --max-depth N        Maximum directory depth to scan (default: unlimited)"
    echo "  --workers N          Number of parallel workers (default: 32)"
    echo "  --skip-cache         Skip preprocessing/caching step"
    echo "  --cache-dir DIR      Cache directory (default: cache)"
    echo ""
    echo "Examples:"
    echo "  $0 --path /path/to/directory"
    echo "  $0 --path /large/directory -f json -o myreport"
    echo "  $0 --path /path/to/dir --max-depth 8 --workers 64"
    echo "  $0 --path /path/to/dir --skip-cache"
    echo ""
    exit 1
fi

# Parse arguments
SKIP_CACHE=false
CACHE_DIR="cache"
OUTPUT_NAME="disk_usage_report"
ANALYZER_ARGS=()

while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-cache)
            SKIP_CACHE=true
            shift
            ;;
        --cache-dir)
            CACHE_DIR="$2"
            shift 2
            ;;
        -o|--output)
            OUTPUT_NAME="$2"
            ANALYZER_ARGS+=("$1" "$2")
            shift 2
            ;;
        *)
            ANALYZER_ARGS+=("$1")
            shift
            ;;
    esac
done

echo "====================================="
echo "Disk Analyzer - Full Analysis"
echo "====================================="
echo ""

# Step 1: Run disk analyzer
echo "Step 1: Running disk analyzer..."
echo "Command: $PYTHON $SCRIPT_DIR/disk_analyzer.py ${ANALYZER_ARGS[@]}"
echo ""

"$PYTHON" "$SCRIPT_DIR/disk_analyzer.py" "${ANALYZER_ARGS[@]}"

if [ $? -ne 0 ]; then
    echo ""
    echo "Error: Disk analysis failed"
    exit 1
fi

echo ""
echo "✓ Disk analysis complete"

# Step 2: Preprocess JSON for caching (if not skipped)
if [ "$SKIP_CACHE" = false ]; then
    JSON_FILE="${OUTPUT_NAME}.json"
    
    if [ -f "$JSON_FILE" ]; then
        echo ""
        echo "====================================="
        echo "Step 2: Preprocessing JSON for cache"
        echo "====================================="
        echo ""
        echo "This step creates optimized cache files for fast web viewing."
        echo "For large datasets (1GB+), this may take several minutes..."
        echo ""
        
        # Create cache directory if it doesn't exist
        mkdir -p "$CACHE_DIR"
        
        echo "Command: $PYTHON $SCRIPT_DIR/preprocess_data.py --json $JSON_FILE --output $CACHE_DIR"
        echo ""
        
        "$PYTHON" "$SCRIPT_DIR/preprocess_data.py" --json "$JSON_FILE" --output "$CACHE_DIR"
        
        if [ $? -ne 0 ]; then
            echo ""
            echo "Warning: Preprocessing failed, but analysis JSON is still available"
            echo "You can view the JSON directly (slower) or retry preprocessing later:"
            echo "  $PYTHON $SCRIPT_DIR/preprocess_data.py --json $JSON_FILE --output $CACHE_DIR"
        else
            echo ""
            echo "✓ Preprocessing complete"
            echo ""
            echo "Cache files created in: $CACHE_DIR"
            echo ""
            echo "To view results in web interface (FAST mode):"
            echo "  $PYTHON $SCRIPT_DIR/app.py --cache $CACHE_DIR/$(basename $JSON_FILE)"
        fi
    else
        echo ""
        echo "Warning: JSON file not found: $JSON_FILE"
        echo "Skipping preprocessing step"
    fi
else
    echo ""
    echo "Skipping cache generation (--skip-cache specified)"
fi

echo ""
echo "====================================="
echo "Analysis Complete!"
echo "====================================="
echo ""
echo "Generated files:"
if [ -f "${OUTPUT_NAME}.json" ]; then
    echo "  - ${OUTPUT_NAME}.json"
fi
if [ -f "${OUTPUT_NAME}.txt" ]; then
    echo "  - ${OUTPUT_NAME}.txt"
fi
if [ -f "${OUTPUT_NAME}.csv" ]; then
    echo "  - ${OUTPUT_NAME}.csv"
fi
echo ""

if [ "$SKIP_CACHE" = false ] && [ -f "${OUTPUT_NAME}.json" ]; then
    echo "To view in web interface:"
    echo "  $PYTHON $SCRIPT_DIR/app.py --json ${OUTPUT_NAME}.json  (slower, loads full JSON)"
    if [ -d "$CACHE_DIR" ]; then
        echo "  $PYTHON $SCRIPT_DIR/app.py --cache $CACHE_DIR/$(basename ${OUTPUT_NAME}.json)  (faster, uses cache)"
    fi
fi
echo ""
