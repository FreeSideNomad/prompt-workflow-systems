#!/bin/bash

# MD to EPUB Converter Orchestration Script
# This script handles dependency installation and orchestrates the conversion process

set -e  # Exit on error

# Color output for better readability
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
TEMP_DIR="$(mktemp -d)"

# Cleanup on exit
cleanup() {
    if [ -d "$TEMP_DIR" ]; then
        rm -rf "$TEMP_DIR"
    fi
}
trap cleanup EXIT

# Function to print colored messages
info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check and install pandoc
check_install_pandoc() {
    if command_exists pandoc; then
        info "pandoc is already installed ($(pandoc --version | head -n 1))"
        return 0
    fi

    warn "pandoc is not installed. Attempting to install..."

    # Detect OS and install pandoc
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command_exists brew; then
            info "Installing pandoc via Homebrew..."
            brew install pandoc
        else
            error "Homebrew not found. Please install Homebrew first: https://brew.sh"
            error "Or install pandoc manually: https://pandoc.org/installing.html"
            exit 1
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command_exists apt-get; then
            info "Installing pandoc via apt..."
            sudo apt-get update && sudo apt-get install -y pandoc
        elif command_exists yum; then
            info "Installing pandoc via yum..."
            sudo yum install -y pandoc
        elif command_exists dnf; then
            info "Installing pandoc via dnf..."
            sudo dnf install -y pandoc
        else
            error "No supported package manager found (apt/yum/dnf)"
            error "Please install pandoc manually: https://pandoc.org/installing.html"
            exit 1
        fi
    else
        error "Unsupported operating system: $OSTYPE"
        error "Please install pandoc manually: https://pandoc.org/installing.html"
        exit 1
    fi

    # Verify installation
    if command_exists pandoc; then
        info "pandoc successfully installed ($(pandoc --version | head -n 1))"
    else
        error "pandoc installation failed"
        exit 1
    fi
}

# Function to setup Python virtual environment
setup_python_env() {
    if [ ! -d "$VENV_DIR" ]; then
        info "Creating Python virtual environment..."
        python3 -m venv "$VENV_DIR"
    fi

    info "Activating virtual environment..."
    source "$VENV_DIR/bin/activate"

    info "Installing/updating Python dependencies..."
    pip install --upgrade pip --quiet
    pip install -r "$SCRIPT_DIR/requirements.txt" --quiet

    info "Python environment ready"
}

# Function to display usage
usage() {
    cat << EOF
Usage: $0 -i INPUT_FILE -o OUTPUT_FILE [OPTIONS]

Convert Markdown files to EPUB format.

Required Arguments:
  -i, --input FILE      Input markdown file path
  -o, --output FILE     Output EPUB file path

Optional Arguments:
  -t, --title TITLE     Book title (overrides frontmatter)
  -a, --author AUTHOR   Author name (overrides frontmatter)
  -m, --metadata FILE   Additional pandoc metadata file
  -h, --help           Show this help message

Example:
  $0 -i document.md -o book.epub
  $0 -i document.md -o book.epub -t "My Book" -a "John Doe"

EOF
}

# Parse command line arguments
INPUT_FILE=""
OUTPUT_FILE=""
TITLE=""
AUTHOR=""
METADATA_FILE=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -i|--input)
            INPUT_FILE="$2"
            shift 2
            ;;
        -o|--output)
            OUTPUT_FILE="$2"
            shift 2
            ;;
        -t|--title)
            TITLE="$2"
            shift 2
            ;;
        -a|--author)
            AUTHOR="$2"
            shift 2
            ;;
        -m|--metadata)
            METADATA_FILE="$2"
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            error "Unknown option: $1"
            usage
            exit 1
            ;;
    esac
done

# Validate required arguments
if [ -z "$INPUT_FILE" ] || [ -z "$OUTPUT_FILE" ]; then
    error "Missing required arguments"
    usage
    exit 1
fi

# Check if input file exists
if [ ! -f "$INPUT_FILE" ]; then
    error "Input file not found: $INPUT_FILE"
    exit 1
fi

# Main execution
info "Starting MD to EPUB conversion..."
info "Input: $INPUT_FILE"
info "Output: $OUTPUT_FILE"

# Step 1: Check and install pandoc
check_install_pandoc

# Step 2: Setup Python environment
setup_python_env

# Step 3: Preprocess markdown
PREPROCESSED_FILE="$TEMP_DIR/preprocessed.md"
info "Preprocessing markdown file..."

PREPROCESS_CMD="python3 $SCRIPT_DIR/preprocess.py -i \"$INPUT_FILE\" -o \"$PREPROCESSED_FILE\""

if [ -n "$TITLE" ]; then
    PREPROCESS_CMD="$PREPROCESS_CMD -t \"$TITLE\""
fi

if [ -n "$AUTHOR" ]; then
    PREPROCESS_CMD="$PREPROCESS_CMD -a \"$AUTHOR\""
fi

eval $PREPROCESS_CMD

if [ ! -f "$PREPROCESSED_FILE" ]; then
    error "Preprocessing failed - output file not created"
    exit 1
fi

# Step 4: Convert to EPUB using pandoc
info "Converting to EPUB..."

PANDOC_CMD="pandoc \"$PREPROCESSED_FILE\" -o \"$OUTPUT_FILE\" --standalone"

# Add custom CSS for code blocks
CSS_FILE="$SCRIPT_DIR/epub-styles.css"
if [ -f "$CSS_FILE" ]; then
    PANDOC_CMD="$PANDOC_CMD --css=\"$CSS_FILE\""
fi

# Add metadata file if provided
if [ -n "$METADATA_FILE" ] && [ -f "$METADATA_FILE" ]; then
    PANDOC_CMD="$PANDOC_CMD --metadata-file=\"$METADATA_FILE\""
fi

eval $PANDOC_CMD

# Step 5: Verify output
if [ -f "$OUTPUT_FILE" ]; then
    info "Conversion successful!"
    info "EPUB file created: $OUTPUT_FILE"

    # Show file size
    if command_exists stat; then
        if [[ "$OSTYPE" == "darwin"* ]]; then
            FILE_SIZE=$(stat -f%z "$OUTPUT_FILE")
        else
            FILE_SIZE=$(stat -c%s "$OUTPUT_FILE")
        fi
        info "File size: $(numfmt --to=iec-i --suffix=B $FILE_SIZE 2>/dev/null || echo "$FILE_SIZE bytes")"
    fi
else
    error "Conversion failed - output file not created"
    exit 1
fi

info "Done!"
