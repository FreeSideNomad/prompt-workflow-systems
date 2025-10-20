---
name: MD to EPUB Converter
description: Converts Markdown files to EPUB format using Python preprocessing and pandoc. Automatically handles dependency installation and markdown cleanup.
---

# MD to EPUB Converter Skill

## Purpose
This skill converts Markdown (.md) files to EPUB format, suitable for e-readers and digital publishing. It handles preprocessing, metadata extraction, and format conversion automatically.

## Instructions

### When to Use This Skill
Use this skill when the user wants to:
- Convert markdown files to EPUB format
- Create e-books from markdown documentation
- Publish markdown content as EPUB

### How to Use

1. **Invoke the conversion script**:
   ```bash
   .claude/skills/md-to-epub/convert.sh -i <input.md> -o <output.epub> [options]
   ```

2. **Required Arguments**:
   - `-i, --input`: Input markdown file path
   - `-o, --output`: Output EPUB file path

3. **Optional Arguments**:
   - `-t, --title`: Book title (extracted from frontmatter if not provided)
   - `-a, --author`: Author name (extracted from frontmatter if not provided)
   - `-m, --metadata`: Additional pandoc metadata file

4. **The script will**:
   - Check if pandoc is installed (install if missing)
   - Set up Python virtual environment
   - Preprocess the markdown file
   - Convert to EPUB using pandoc

### Example Usage
```bash
# Basic conversion
.claude/skills/md-to-epub/convert.sh -i document.md -o book.epub

# With custom metadata
.claude/skills/md-to-epub/convert.sh -i document.md -o book.epub -t "My Book" -a "John Doe"
```

## Technical Details
- **Preprocessing**: Python script cleans markdown and extracts metadata
- **Conversion**: Pandoc handles the actual MD to EPUB conversion
- **Dependencies**: Automatically installed (pandoc, PyYAML, python-markdown)
- **Environment**: Uses Python venv for isolation

## Notes
- Requires Python 3.x
- Requires internet connection for initial dependency installation
- Supports YAML frontmatter for metadata
- Preserves image references and formatting
