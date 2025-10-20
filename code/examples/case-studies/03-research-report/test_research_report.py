#!/usr/bin/env python3
"""
Tests for Research Report Generator.

Tests individual components and full integration.
"""

import sys
import os
import unittest
from unittest.mock import Mock, patch

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../../..")
)

from research_tools import (
    search_tool,
    fetch_content_tool,
    summarize_tool,
    fact_check_tool,
    get_sources_for_topic,
    get_statistics_for_topic,
)
from research_report_generator import (
    ReActResearcher,
    ReflexionReporter,
    SectionWorker,
    SubOrchestrator,
    RootOrchestrator,
    create_standard_report_generator,
)
from report_templates import (
    ReportTemplate,
    ResearchReportTemplate,
    TableFormatter,
    MarkdownFormatter,
)


class TestResearchTools(unittest.TestCase):
    """Test mock research tools."""

    def test_search_tool_ai_safety(self):
        """Test search for AI safety topic."""
        result = search_tool("AI safety overview")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        self.assertIn("ai safety", result.lower())

    def test_search_tool_climate(self):
        """Test search for climate topic."""
        result = search_tool("climate change mitigation")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    def test_search_tool_no_results(self):
        """Test search with no specific matches."""
        result = search_tool("random unrelated query xyz")
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    def test_fetch_content_arxiv(self):
        """Test fetching arxiv paper."""
        result = fetch_content_tool(
            "https://arxiv.org/abs/2024.12345"
        )
        self.assertIn("arxiv", result.lower())
        self.assertIn("abstract", result.lower())

    def test_fetch_content_news(self):
        """Test fetching news article."""
        result = fetch_content_tool(
            "https://news.example.com/article"
        )
        self.assertIn("news", result.lower())

    def test_summarize_short_text(self):
        """Test summarizing short text."""
        text = "This is a short text."
        result = summarize_tool(text)
        self.assertEqual(result, text)

    def test_summarize_long_text(self):
        """Test summarizing long text."""
        text = (
            "This is a very long text. " * 50
        )  # Long text
        result = summarize_tool(text)
        self.assertLess(len(result), len(text))
        self.assertIn("Summary", result)

    def test_fact_check_verified(self):
        """Test fact checking verified claim."""
        result = fact_check_tool(
            "AI safety research is ongoing in 2024"
        )
        self.assertIn("VERIFIED", result)

    def test_fact_check_uncertain(self):
        """Test fact checking uncertain claim."""
        result = fact_check_tool(
            "AI safety is completely solved"
        )
        self.assertIn("UNCERTAIN", result)

    def test_get_sources(self):
        """Test getting sources for topic."""
        sources = get_sources_for_topic("AI safety")
        self.assertIsInstance(sources, list)
        self.assertGreater(len(sources), 0)

    def test_get_statistics(self):
        """Test getting statistics for topic."""
        stats = get_statistics_for_topic("AI research")
        self.assertIsInstance(stats, dict)
        self.assertGreater(len(stats), 0)


class TestReActResearcher(unittest.TestCase):
    """Test ReAct researcher component."""

    @patch('research_report_generator.create_client')
    def test_research_initialization(self, mock_create):
        """Test researcher initialization."""
        researcher = ReActResearcher()
        self.assertIsNotNone(researcher.tools)
        self.assertIn("search", researcher.tools)

    @patch('research_report_generator.create_client')
    def test_parse_action_valid(self, mock_create):
        """Test parsing valid action."""
        researcher = ReActResearcher()
        text = "Action: search[AI safety]"
        result = researcher._parse_action(text)
        self.assertEqual(result, ("search", "AI safety"))

    @patch('research_report_generator.create_client')
    def test_parse_action_invalid(self, mock_create):
        """Test parsing invalid action."""
        researcher = ReActResearcher()
        text = "No action here"
        result = researcher._parse_action(text)
        self.assertIsNone(result)


class TestReflexionReporter(unittest.TestCase):
    """Test Reflexion reporter component."""

    @patch('research_report_generator.create_client')
    def test_reporter_initialization(self, mock_create):
        """Test reporter initialization."""
        reporter = ReflexionReporter(
            quality_threshold=7.0,
            max_attempts=3
        )
        self.assertEqual(reporter.quality_threshold, 7.0)
        self.assertEqual(reporter.max_attempts, 3)


class TestSectionWorker(unittest.TestCase):
    """Test section worker component."""

    @patch('research_report_generator.create_client')
    def test_worker_initialization(self, mock_create):
        """Test worker initialization."""
        worker = SectionWorker(
            "Executive Summary",
            "summary"
        )
        self.assertEqual(
            worker.section_name,
            "Executive Summary"
        )
        self.assertEqual(worker.section_type, "summary")
        self.assertIsNotNone(worker.researcher)
        self.assertIsNotNone(worker.reporter)


class TestSubOrchestrator(unittest.TestCase):
    """Test sub-orchestrator component."""

    @patch('research_report_generator.create_client')
    def test_suborchestrator_initialization(
        self,
        mock_create
    ):
        """Test sub-orchestrator initialization."""
        sub_orch = SubOrchestrator(
            "Introduction",
            "introduction"
        )
        self.assertEqual(sub_orch.name, "Introduction")
        self.assertEqual(sub_orch.part_type, "introduction")
        self.assertEqual(len(sub_orch.workers), 0)

    @patch('research_report_generator.create_client')
    def test_add_worker(self, mock_create):
        """Test adding workers."""
        sub_orch = SubOrchestrator(
            "Introduction",
            "introduction"
        )
        worker = SectionWorker("Summary", "summary")
        sub_orch.add_worker(worker)
        self.assertEqual(len(sub_orch.workers), 1)

    @patch('research_report_generator.create_client')
    def test_parse_instructions(self, mock_create):
        """Test parsing instructions."""
        sub_orch = SubOrchestrator(
            "Introduction",
            "introduction"
        )
        text = """- Section1: Do this
- Section2: Do that
* Section3: Do other thing"""
        instructions = sub_orch._parse_instructions(text)
        self.assertEqual(len(instructions), 3)
        self.assertEqual(instructions[0], "Do this")


class TestRootOrchestrator(unittest.TestCase):
    """Test root orchestrator component."""

    @patch('research_report_generator.create_client')
    def test_root_initialization(self, mock_create):
        """Test root orchestrator initialization."""
        root = RootOrchestrator()
        self.assertEqual(len(root.sub_orchestrators), 0)

    @patch('research_report_generator.create_client')
    def test_add_sub_orchestrator(self, mock_create):
        """Test adding sub-orchestrators."""
        root = RootOrchestrator()
        sub_orch = SubOrchestrator(
            "Introduction",
            "introduction"
        )
        root.add_sub_orchestrator(sub_orch)
        self.assertEqual(len(root.sub_orchestrators), 1)


class TestReportTemplates(unittest.TestCase):
    """Test report templates."""

    def test_basic_template(self):
        """Test basic report template."""
        template = ReportTemplate("Test Report")
        self.assertEqual(template.title, "Test Report")
        header = template.format_header()
        self.assertIn("Test Report", header)

    def test_format_section(self):
        """Test section formatting."""
        template = ReportTemplate("Test")
        section = template.format_section(
            "Introduction",
            "This is content",
            level=1
        )
        self.assertIn("INTRODUCTION", section)
        self.assertIn("This is content", section)

    def test_format_list_bulleted(self):
        """Test bulleted list formatting."""
        template = ReportTemplate("Test")
        items = ["Item 1", "Item 2", "Item 3"]
        result = template.format_list(items, numbered=False)
        self.assertIn("- Item 1", result)
        self.assertIn("- Item 2", result)

    def test_format_list_numbered(self):
        """Test numbered list formatting."""
        template = ReportTemplate("Test")
        items = ["First", "Second", "Third"]
        result = template.format_list(items, numbered=True)
        self.assertIn("1. First", result)
        self.assertIn("2. Second", result)

    def test_research_template(self):
        """Test research report template."""
        template = ResearchReportTemplate("Research Report")
        summary = template.format_executive_summary(
            "This is a summary"
        )
        self.assertIn("Executive Summary", summary)
        self.assertIn("This is a summary", summary)


class TestTableFormatter(unittest.TestCase):
    """Test table formatter."""

    def test_format_simple_table(self):
        """Test formatting simple table."""
        headers = ["Name", "Age", "City"]
        rows = [
            ["Alice", "30", "NYC"],
            ["Bob", "25", "LA"],
        ]
        result = TableFormatter.format_table(headers, rows)
        self.assertIn("Name", result)
        self.assertIn("Alice", result)
        self.assertIn("|", result)
        self.assertIn("-", result)

    def test_format_table_with_title(self):
        """Test formatting table with title."""
        headers = ["Col1", "Col2"]
        rows = [["A", "B"]]
        result = TableFormatter.format_table(
            headers,
            rows,
            title="Test Table"
        )
        self.assertIn("Test Table", result)


class TestMarkdownFormatter(unittest.TestCase):
    """Test Markdown formatter."""

    def test_format_header(self):
        """Test Markdown header formatting."""
        result = MarkdownFormatter.format_header(
            "Title",
            level=1
        )
        self.assertEqual(result, "# Title\n")

    def test_format_bold(self):
        """Test bold formatting."""
        result = MarkdownFormatter.format_bold("text")
        self.assertEqual(result, "**text**")

    def test_format_italic(self):
        """Test italic formatting."""
        result = MarkdownFormatter.format_italic("text")
        self.assertEqual(result, "*text*")

    def test_format_code(self):
        """Test code block formatting."""
        result = MarkdownFormatter.format_code(
            "print('hello')",
            "python"
        )
        self.assertIn("```python", result)
        self.assertIn("print('hello')", result)

    def test_format_link(self):
        """Test link formatting."""
        result = MarkdownFormatter.format_link(
            "Google",
            "https://google.com"
        )
        self.assertEqual(
            result,
            "[Google](https://google.com)"
        )


class TestIntegration(unittest.TestCase):
    """Integration tests for full system."""

    @patch('research_report_generator.create_client')
    def test_create_standard_generator(self, mock_create):
        """Test creating standard report generator."""
        generator = create_standard_report_generator()
        self.assertIsInstance(generator, RootOrchestrator)
        self.assertEqual(len(generator.sub_orchestrators), 3)


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
