"""
Report templates and formatting utilities.

Provides standard templates for different report types
and formatting helpers.
"""

from typing import Dict, List, Any
from datetime import datetime


class ReportTemplate:
    """Base report template."""

    def __init__(self, title: str):
        self.title = title
        self.created_at = datetime.now()

    def format_header(self) -> str:
        """Format report header."""
        return f"""
{'=' * 70}
{self.title.center(70)}
{'=' * 70}
Generated: {self.created_at.strftime('%Y-%m-%d %H:%M')}
{'=' * 70}
"""

    def format_section(
        self,
        section_name: str,
        content: str,
        level: int = 1
    ) -> str:
        """
        Format a report section.

        Args:
            section_name: Name of section
            content: Section content
            level: Heading level (1-3)

        Returns:
            Formatted section text
        """
        if level == 1:
            header = f"\n\n{section_name.upper()}"
            underline = "=" * len(section_name)
        elif level == 2:
            header = f"\n\n{section_name}"
            underline = "-" * len(section_name)
        else:
            header = f"\n\n{section_name}"
            underline = ""

        parts = [header]
        if underline:
            parts.append(underline)
        parts.append("")
        parts.append(content)

        return "\n".join(parts)

    def format_list(
        self,
        items: List[str],
        numbered: bool = False
    ) -> str:
        """Format a list of items."""
        if numbered:
            return "\n".join(
                f"{i}. {item}"
                for i, item in enumerate(items, 1)
            )
        else:
            return "\n".join(f"- {item}" for item in items)

    def format_footer(
        self,
        statistics: Dict[str, Any] = None
    ) -> str:
        """Format report footer."""
        footer_parts = [
            "\n\n" + "=" * 70,
            "END OF REPORT",
            "=" * 70,
        ]

        if statistics:
            footer_parts.append("\nReport Statistics:")
            for key, value in statistics.items():
                label = key.replace('_', ' ').title()
                footer_parts.append(f"  {label}: {value}")
            footer_parts.append("=" * 70)

        return "\n".join(footer_parts)


class ResearchReportTemplate(ReportTemplate):
    """Template for research reports."""

    def format_executive_summary(self, summary: str) -> str:
        """Format executive summary section."""
        return self.format_section(
            "Executive Summary",
            summary,
            level=1
        )

    def format_background(self, background: str) -> str:
        """Format background section."""
        return self.format_section(
            "Background",
            background,
            level=1
        )

    def format_findings(
        self,
        findings: List[Dict[str, str]]
    ) -> str:
        """
        Format key findings section.

        Args:
            findings: List of findings with title and desc

        Returns:
            Formatted findings section
        """
        content_parts = []

        for i, finding in enumerate(findings, 1):
            content_parts.append(
                f"{i}. {finding.get('title', 'Finding')}"
            )
            content_parts.append(
                f"   {finding.get('description', '')}"
            )
            content_parts.append("")

        content = "\n".join(content_parts)

        return self.format_section(
            "Key Findings",
            content,
            level=1
        )

    def format_analysis(self, analysis: str) -> str:
        """Format analysis section."""
        return self.format_section(
            "Analysis",
            analysis,
            level=1
        )

    def format_case_studies(
        self,
        case_studies: List[Dict[str, str]]
    ) -> str:
        """
        Format case studies section.

        Args:
            case_studies: List of case studies

        Returns:
            Formatted case studies section
        """
        content_parts = []

        for i, case in enumerate(case_studies, 1):
            content_parts.append(
                f"Case Study {i}: "
                f"{case.get('title', 'Example')}"
            )
            content_parts.append("")
            content_parts.append(
                case.get('description', '')
            )
            content_parts.append("")

        content = "\n".join(content_parts)

        return self.format_section(
            "Case Studies",
            content,
            level=1
        )

    def format_conclusions(self, conclusions: str) -> str:
        """Format conclusions section."""
        return self.format_section(
            "Conclusions",
            conclusions,
            level=1
        )

    def format_future_directions(
        self,
        directions: str
    ) -> str:
        """Format future directions section."""
        return self.format_section(
            "Future Directions",
            directions,
            level=1
        )

    def format_references(
        self,
        references: List[str]
    ) -> str:
        """Format references section."""
        content = self.format_list(references, numbered=True)
        return self.format_section(
            "References",
            content,
            level=1
        )


class TechnicalReportTemplate(ReportTemplate):
    """Template for technical reports."""

    def format_abstract(self, abstract: str) -> str:
        """Format abstract section."""
        return self.format_section(
            "Abstract",
            abstract,
            level=1
        )

    def format_methodology(self, methodology: str) -> str:
        """Format methodology section."""
        return self.format_section(
            "Methodology",
            methodology,
            level=1
        )

    def format_results(self, results: str) -> str:
        """Format results section."""
        return self.format_section(
            "Results",
            results,
            level=1
        )

    def format_discussion(self, discussion: str) -> str:
        """Format discussion section."""
        return self.format_section(
            "Discussion",
            discussion,
            level=1
        )


class TableFormatter:
    """Utility for formatting tables in text reports."""

    @staticmethod
    def format_table(
        headers: List[str],
        rows: List[List[str]],
        title: str = None
    ) -> str:
        """
        Format a simple text table.

        Args:
            headers: Column headers
            rows: Data rows
            title: Optional table title

        Returns:
            Formatted table as string
        """
        # Calculate column widths
        col_widths = [len(h) for h in headers]

        for row in rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(
                        col_widths[i],
                        len(str(cell))
                    )

        # Build table
        parts = []

        if title:
            parts.append(title)
            parts.append("")

        # Header
        header_row = " | ".join(
            headers[i].ljust(col_widths[i])
            for i in range(len(headers))
        )
        parts.append(header_row)

        # Separator
        separator = "-+-".join(
            "-" * col_widths[i]
            for i in range(len(headers))
        )
        parts.append(separator)

        # Data rows
        for row in rows:
            data_row = " | ".join(
                str(row[i]).ljust(col_widths[i])
                if i < len(row)
                else " " * col_widths[i]
                for i in range(len(headers))
            )
            parts.append(data_row)

        return "\n".join(parts)


class MarkdownFormatter:
    """Utility for Markdown-formatted reports."""

    @staticmethod
    def format_header(text: str, level: int = 1) -> str:
        """Format Markdown header."""
        return f"{'#' * level} {text}\n"

    @staticmethod
    def format_bold(text: str) -> str:
        """Format bold text."""
        return f"**{text}**"

    @staticmethod
    def format_italic(text: str) -> str:
        """Format italic text."""
        return f"*{text}*"

    @staticmethod
    def format_code(text: str, language: str = "") -> str:
        """Format code block."""
        return f"```{language}\n{text}\n```"

    @staticmethod
    def format_link(text: str, url: str) -> str:
        """Format hyperlink."""
        return f"[{text}]({url})"

    @staticmethod
    def format_list(
        items: List[str],
        ordered: bool = False
    ) -> str:
        """Format Markdown list."""
        if ordered:
            return "\n".join(
                f"{i}. {item}"
                for i, item in enumerate(items, 1)
            )
        else:
            return "\n".join(f"- {item}" for item in items)


def create_sample_report() -> str:
    """
    Create a sample formatted report.

    Returns:
        Sample report text
    """
    template = ResearchReportTemplate(
        "Sample Research Report: AI Safety"
    )

    parts = [
        template.format_header(),

        template.format_executive_summary(
            "This report provides an overview of AI safety "
            "research in 2024, covering key developments, "
            "challenges, and future directions. Major advances "
            "include improved alignment techniques and enhanced "
            "interpretability methods."
        ),

        template.format_background(
            "AI safety research focuses on ensuring artificial "
            "intelligence systems remain beneficial and aligned "
            "with human values. The field has grown significantly "
            "as AI capabilities have advanced."
        ),

        template.format_findings([
            {
                "title": "Constitutional AI Progress",
                "description": (
                    "New methods for value alignment "
                    "showing improved performance."
                ),
            },
            {
                "title": "Interpretability Advances",
                "description": (
                    "Better understanding of neural "
                    "network internal representations."
                ),
            },
        ]),

        template.format_conclusions(
            "Significant progress has been made in AI safety "
            "research, though major challenges remain. Continued "
            "investment and collaboration are essential."
        ),

        template.format_footer({
            "total_sections": 5,
            "word_count": "~500",
        }),
    ]

    return "\n".join(parts)


if __name__ == "__main__":
    # Demonstrate template usage
    print(create_sample_report())
