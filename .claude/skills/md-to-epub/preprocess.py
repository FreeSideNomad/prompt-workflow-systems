#!/usr/bin/env python3
"""
Markdown preprocessing script for EPUB conversion.
Cleans and normalizes markdown files, extracts metadata, and prepares for pandoc.
"""

import argparse
import sys
import yaml
import re
from pathlib import Path


def extract_frontmatter(content):
    """
    Extract YAML frontmatter from markdown content.

    Args:
        content: The markdown file content as string

    Returns:
        tuple: (metadata_dict, content_without_frontmatter)
    """
    frontmatter_pattern = r'^---\s*\n(.*?\n)---\s*\n'
    match = re.match(frontmatter_pattern, content, re.DOTALL)

    if match:
        try:
            metadata = yaml.safe_load(match.group(1))
            content_without_fm = content[match.end():]
            return metadata or {}, content_without_fm
        except yaml.YAMLError as e:
            print(f"Warning: Failed to parse YAML frontmatter: {e}", file=sys.stderr)
            return {}, content

    return {}, content


def normalize_markdown(content):
    """
    Normalize and clean markdown content.

    Args:
        content: The markdown content as string

    Returns:
        str: Normalized markdown content
    """
    # Remove multiple consecutive blank lines
    content = re.sub(r'\n{3,}', '\n\n', content)

    # Ensure proper spacing around headers
    content = re.sub(r'([^\n])\n(#{1,6} )', r'\1\n\n\2', content)

    # Ensure code blocks have proper spacing
    content = re.sub(r'([^\n])\n```', r'\1\n\n```', content)
    content = re.sub(r'```\n([^\n])', r'```\n\n\1', content)

    # Ensure blank line before lists (bullet points and numbered lists)
    # Match: non-blank line followed by single newline and then a list item
    content = re.sub(r'([^\n])\n([-*+] )', r'\1\n\n\2', content)  # Unordered lists
    content = re.sub(r'([^\n])\n(\d+\. )', r'\1\n\n\2', content)  # Ordered lists

    return content.strip() + '\n'


def fix_image_paths(content, input_file_path):
    """
    Convert relative image paths to absolute paths.

    Args:
        content: The markdown content
        input_file_path: Path to the input markdown file

    Returns:
        str: Content with fixed image paths
    """
    input_dir = Path(input_file_path).parent.resolve()

    # Find markdown image syntax: ![alt](path)
    def replace_image_path(match):
        alt_text = match.group(1)
        image_path = match.group(2)

        # Skip if already absolute or URL
        if image_path.startswith(('http://', 'https://', '/')):
            return match.group(0)

        # Convert to absolute path
        abs_path = (input_dir / image_path).resolve()
        return f'![{alt_text}]({abs_path})'

    content = re.sub(r'!\[(.*?)\]\((.*?)\)', replace_image_path, content)

    return content


def create_pandoc_metadata(metadata, title_override=None, author_override=None):
    """
    Create pandoc-compatible metadata block.

    Args:
        metadata: Dictionary of metadata from frontmatter
        title_override: Optional title override
        author_override: Optional author override (can be comma-separated for multiple authors)

    Returns:
        str: YAML metadata block for pandoc
    """
    pandoc_meta = {}

    # Handle title
    if title_override:
        pandoc_meta['title'] = title_override
    elif 'title' in metadata:
        pandoc_meta['title'] = metadata['title']

    # Handle author - support multiple authors
    if author_override:
        # Split by comma or semicolon and create list of authors
        authors = [a.strip() for a in re.split(r'[,;]', author_override)]
        if len(authors) > 1:
            pandoc_meta['author'] = authors
        else:
            pandoc_meta['author'] = author_override
    elif 'author' in metadata:
        pandoc_meta['author'] = metadata['author']

    # Handle other common fields
    for field in ['date', 'lang', 'language', 'subtitle', 'description']:
        if field in metadata:
            pandoc_meta[field] = metadata[field]

    if not pandoc_meta:
        return ''

    # Create YAML block
    yaml_block = '---\n'
    yaml_block += yaml.dump(pandoc_meta, default_flow_style=False, allow_unicode=True)
    yaml_block += '---\n\n'

    return yaml_block


def preprocess(input_file, output_file, title=None, author=None):
    """
    Main preprocessing function.

    Args:
        input_file: Path to input markdown file
        output_file: Path to output preprocessed file
        title: Optional title override
        author: Optional author override
    """
    try:
        # Read input file
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract frontmatter
        metadata, content = extract_frontmatter(content)

        # Normalize markdown
        content = normalize_markdown(content)

        # Fix image paths
        content = fix_image_paths(content, input_file)

        # Create pandoc metadata
        pandoc_meta = create_pandoc_metadata(metadata, title, author)

        # Combine metadata and content
        output_content = pandoc_meta + content

        # Write output file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(output_content)

        print(f"Preprocessing complete: {output_file}", file=sys.stderr)

        # Print metadata info for debugging
        if pandoc_meta:
            print("Extracted metadata:", file=sys.stderr)
            for key, value in metadata.items():
                if key in ['title', 'author', 'date']:
                    print(f"  {key}: {value}", file=sys.stderr)

    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error during preprocessing: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """Parse arguments and run preprocessing."""
    parser = argparse.ArgumentParser(
        description='Preprocess markdown files for EPUB conversion'
    )
    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Input markdown file path'
    )
    parser.add_argument(
        '-o', '--output',
        required=True,
        help='Output preprocessed file path'
    )
    parser.add_argument(
        '-t', '--title',
        help='Override title from frontmatter'
    )
    parser.add_argument(
        '-a', '--author',
        help='Override author from frontmatter'
    )

    args = parser.parse_args()

    preprocess(args.input, args.output, args.title, args.author)


if __name__ == '__main__':
    main()
