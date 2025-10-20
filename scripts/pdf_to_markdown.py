#!/usr/bin/env python3
"""
PDF to Markdown Converter
Downloads academic PDFs and converts them to markdown format
"""

import os
import sys
import requests
import fitz  # PyMuPDF
from pathlib import Path
from typing import Optional
import re


class PDFToMarkdownConverter:
    """Convert PDF files to markdown format"""

    def __init__(self, sources_dir: str = "sources"):
        self.sources_dir = Path(sources_dir)
        self.sources_dir.mkdir(exist_ok=True)

    def download_pdf(self, url: str, filename: str) -> Optional[Path]:
        """Download PDF from URL to sources directory"""
        filepath = self.sources_dir / filename

        # Skip if already downloaded
        if filepath.exists():
            print(f"✓ PDF already exists: {filename}")
            return filepath

        print(f"Downloading: {url}")
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            with open(filepath, 'wb') as f:
                f.write(response.content)

            print(f"✓ Downloaded: {filename}")
            return filepath

        except Exception as e:
            print(f"✗ Error downloading {url}: {e}")
            return None

    def clean_text(self, text: str) -> str:
        """Clean extracted text for better markdown formatting"""
        # Remove multiple spaces
        text = re.sub(r' +', ' ', text)
        # Remove multiple newlines (keep max 2)
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Remove hyphenation at line breaks
        text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)
        return text.strip()

    def extract_metadata(self, doc: fitz.Document) -> dict:
        """Extract PDF metadata"""
        metadata = doc.metadata
        return {
            'title': metadata.get('title', 'Unknown'),
            'author': metadata.get('author', 'Unknown'),
            'subject': metadata.get('subject', ''),
            'pages': doc.page_count
        }

    def pdf_to_markdown(self, pdf_path: Path, output_path: Optional[Path] = None) -> Optional[Path]:
        """Convert PDF to markdown"""
        if not pdf_path.exists():
            print(f"✗ PDF not found: {pdf_path}")
            return None

        if output_path is None:
            output_path = pdf_path.with_suffix('.md')

        # Skip if markdown already exists
        if output_path.exists():
            print(f"✓ Markdown already exists: {output_path.name}")
            return output_path

        print(f"Converting to markdown: {pdf_path.name}")

        try:
            doc = fitz.open(pdf_path)
            metadata = self.extract_metadata(doc)

            # Build markdown content
            md_content = []

            # Add header with metadata
            md_content.append(f"# {metadata['title']}")
            md_content.append(f"\n**Author:** {metadata['author']}")
            md_content.append(f"**Pages:** {metadata['pages']}")
            if metadata['subject']:
                md_content.append(f"**Subject:** {metadata['subject']}")
            md_content.append(f"\n**Source:** {pdf_path.name}\n")
            md_content.append("---\n")

            # Extract text from each page
            for page_num in range(doc.page_count):
                page = doc[page_num]
                text = page.get_text()

                if text.strip():
                    md_content.append(f"\n## Page {page_num + 1}\n")
                    cleaned_text = self.clean_text(text)
                    md_content.append(cleaned_text + "\n")

            doc.close()

            # Write markdown file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(md_content))

            print(f"✓ Created markdown: {output_path.name}")
            return output_path

        except Exception as e:
            print(f"✗ Error converting {pdf_path}: {e}")
            return None

    def process_pdf_url(self, url: str, filename: str) -> Optional[Path]:
        """Download PDF and convert to markdown"""
        pdf_path = self.download_pdf(url, filename)
        if pdf_path:
            return self.pdf_to_markdown(pdf_path)
        return None


def main():
    """Main processing function"""
    converter = PDFToMarkdownConverter()

    # Define PDFs to process
    pdfs = [
        {
            'url': 'https://arxiv.org/pdf/2508.01186',
            'filename': 'yu_2025_agent_workflow_survey.pdf',
            'description': 'Yu et al. 2025 - Agent Workflow Survey'
        },
        {
            'url': 'https://www.dre.vanderbilt.edu/~schmidt/PDF/prompt-patterns.pdf',
            'filename': 'white_2023_prompt_pattern_catalog.pdf',
            'description': 'White et al. 2023 - Prompt Pattern Catalog'
        },
        {
            'url': 'https://arxiv.org/pdf/2201.11903',
            'filename': 'wei_2022_chain_of_thought.pdf',
            'description': 'Wei et al. 2022 - Chain-of-Thought Prompting'
        },
        {
            'url': 'https://arxiv.org/pdf/2305.10601',
            'filename': 'yao_2023_tree_of_thoughts.pdf',
            'description': 'Yao et al. 2023 - Tree of Thoughts'
        },
        {
            'url': 'https://arxiv.org/pdf/2210.03629',
            'filename': 'yao_2022_react.pdf',
            'description': 'Yao et al. 2022 - ReAct'
        }
    ]

    print("=" * 60)
    print("PDF to Markdown Converter")
    print("=" * 60 + "\n")

    results = []
    for pdf_info in pdfs:
        print(f"\nProcessing: {pdf_info['description']}")
        print("-" * 60)
        result = converter.process_pdf_url(pdf_info['url'], pdf_info['filename'])
        results.append({
            'description': pdf_info['description'],
            'success': result is not None,
            'path': result
        })
        print()

    # Print summary
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    success_count = sum(1 for r in results if r['success'])
    print(f"Processed: {success_count}/{len(pdfs)} PDFs successfully")
    print()

    for result in results:
        status = "✓" if result['success'] else "✗"
        print(f"{status} {result['description']}")

    print()


if __name__ == "__main__":
    main()
