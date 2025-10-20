# Research Report Generator - Case Study 3

A sophisticated research report generation system that combines three powerful AI agent patterns: **ReAct** (Reasoning + Acting), **Hierarchical Workflow**, and **Reflexion** (self-critique and improvement).

## Overview

This case study demonstrates how multiple agent patterns can be composed to create a complex, production-ready system. The Research Report Generator automatically produces comprehensive, high-quality research reports on any topic by:

1. **Researching** the topic using tool-based information gathering (ReAct)
2. **Organizing** work through multi-level orchestration (Hierarchical)
3. **Improving** quality through iterative self-critique (Reflexion)

## Architecture

```
Root Orchestrator (Hierarchical)
    |
    +-- Introduction Sub-Orchestrator
    |       |
    |       +-- Executive Summary Worker (ReAct + Reflexion)
    |       +-- Background Worker (ReAct + Reflexion)
    |
    +-- Main Content Sub-Orchestrator
    |       |
    |       +-- Key Findings Worker (ReAct + Reflexion)
    |       +-- Analysis Worker (ReAct + Reflexion)
    |       +-- Case Studies Worker (ReAct + Reflexion)
    |
    +-- Conclusion Sub-Orchestrator
            |
            +-- Summary Worker (ReAct + Reflexion)
            +-- Future Directions Worker (ReAct + Reflexion)
```

## Pattern Composition

### 1. ReAct Pattern (Tool-Based Research)

Each section worker uses ReAct to gather information:

- **Thought**: Reason about what information is needed
- **Action**: Execute tools (search, fetch, summarize, fact-check)
- **Observation**: Process tool results
- **Repeat**: Continue until sufficient information gathered

### 2. Hierarchical Workflow (Organization)

Three levels of orchestration enable scalability:

- **Root Orchestrator**: Manages overall report structure
- **Sub-Orchestrators**: Handle major parts (Intro, Content, Conclusion)
- **Workers**: Create individual sections

### 3. Reflexion Pattern (Quality Improvement)

Each section undergoes iterative refinement:

- **Attempt**: Write section based on research
- **Evaluate**: Score quality against requirements
- **Reflect**: Analyze failures and plan improvements
- **Retry**: Rewrite incorporating reflection insights

## Installation

```bash
# Navigate to the case study directory
cd code/examples/case-studies/03-research-report

# Set up environment variables
export PROMPT_API_KEY="your-api-key"
export PROMPT_API_MODEL="claude-sonnet-4"  # or gpt-4o
```

Or use a `.env` file in the project root:

```
PROMPT_API_KEY=your-api-key
PROMPT_API_MODEL=claude-sonnet-4
```

## Usage

### Basic Usage

```python
from research_report_generator import (
    create_standard_report_generator
)

# Create generator
generator = create_standard_report_generator()

# Generate report
result = generator.generate_report(
    topic="AI Safety Research Overview 2024",
    report_type="comprehensive"
)

# Access the report
print(result["report"])

# View statistics
stats = result["statistics"]
print(f"Sections: {stats['total_sections']}")
print(f"Quality: {stats['average_quality']:.2f}/10")
```

### Custom Report Structure

```python
from research_report_generator import (
    RootOrchestrator,
    SubOrchestrator,
    SectionWorker,
)

# Create custom structure
root = RootOrchestrator()

# Add custom parts
analysis = SubOrchestrator("Analysis", "analysis")
analysis.add_worker(
    SectionWorker("Data Overview", "data")
)
analysis.add_worker(
    SectionWorker("Statistical Analysis", "statistics")
)

root.add_sub_orchestrator(analysis)

# Generate
result = root.generate_report(
    topic="Climate Change Data 2024"
)
```

### Running the Demo

```bash
# Run the main example
python research_report_generator.py

# Run tests
python test_research_report.py

# View template examples
python report_templates.py
```

## Example Topics

The system works with any research topic. Examples:

- **AI & Technology**: "Large Language Models 2024", "Quantum Computing Advances"
- **Climate & Environment**: "Renewable Energy Technologies", "Carbon Capture Methods"
- **Science & Medicine**: "CRISPR Applications", "Vaccine Development Trends"
- **Economics & Policy**: "Digital Currency Adoption", "Remote Work Impact"

## Components

### Core Files

- `research_report_generator.py` - Main generator with all patterns
- `research_tools.py` - Mock research tools (search, fetch, etc.)
- `report_templates.py` - Report formatting utilities
- `test_research_report.py` - Comprehensive test suite

### Research Tools

The system includes mock implementations of:

- **search_tool**: Search for information on topics
- **fetch_content_tool**: Retrieve content from URLs
- **summarize_tool**: Condense long text
- **fact_check_tool**: Verify factual claims

In production, replace with real APIs (Google Search, web scraping, etc.)

## Configuration

### Quality Threshold

Control how much improvement is required:

```python
from research_report_generator import ReflexionReporter

reporter = ReflexionReporter(
    quality_threshold=8.0,  # Require 8/10 or better
    max_attempts=5          # Try up to 5 times
)
```

### Research Depth

Control research thoroughness:

```python
from research_report_generator import ReActResearcher

researcher = ReActResearcher()
result = researcher.research(
    query="AI safety challenges",
    max_steps=10  # More steps = deeper research
)
```

## Output Format

Reports include:

```
Research Report: [Topic]
======================================================================
Generated: [Timestamp]
======================================================================

INTRODUCTION
----------------------------------------------------------------------

Executive Summary
[Content]

Background
[Content]

MAIN CONTENT
----------------------------------------------------------------------

Key Findings
[Content]

Analysis
[Content]

Case Studies
[Content]

CONCLUSION
----------------------------------------------------------------------

Summary
[Content]

Future Directions
[Content]

======================================================================
END OF REPORT
======================================================================
Report Statistics:
  Total Parts: 3
  Total Sections: 7
  Average Quality: 8.5/10
  Total Writing Attempts: 12
======================================================================
```

## Performance

Typical generation metrics:

- **Time**: 2-5 minutes per comprehensive report
- **Quality**: 7.5-9.0/10 average section scores
- **Research Steps**: 3-6 per section
- **Writing Attempts**: 1-3 per section (usually 1-2)
- **Token Usage**: ~50K-100K tokens total

## Testing

Run the comprehensive test suite:

```bash
python test_research_report.py
```

Tests cover:

- Research tools functionality
- ReAct researcher logic
- Reflexion reporter evaluation
- Hierarchical orchestration
- Report template formatting
- Full integration scenarios

## Advanced Features

### Custom Evaluation Criteria

```python
def custom_evaluator(section_text, requirements):
    # Your custom evaluation logic
    score = calculate_score(section_text)
    feedback = generate_feedback(section_text)
    return score, feedback

# Use in reporter
reporter._evaluate_section = custom_evaluator
```

### Export Formats

```python
from report_templates import MarkdownFormatter

# Convert to Markdown
markdown = MarkdownFormatter.format_header(
    "Research Report",
    level=1
)
# Add to your report formatting
```

## Limitations

Current mock implementation limitations:

1. **Research Tools**: Mock data only (replace with real APIs)
2. **Knowledge Base**: Limited predefined topics
3. **Fact Checking**: Simplified verification logic
4. **Citations**: No proper academic citation format

## Production Deployment

For production use, enhance:

1. **Real Research APIs**: Integrate Google Scholar, PubMed, etc.
2. **Citation Management**: Add proper reference tracking
3. **Persistent Storage**: Save reports and research history
4. **User Interface**: Add web UI for topic input
5. **Caching**: Cache research results to reduce API calls
6. **Quality Metrics**: More sophisticated evaluation

## Pattern Benefits

This multi-pattern approach provides:

- **Modularity**: Each component has clear responsibility
- **Scalability**: Easy to add new sections or parts
- **Quality**: Reflexion ensures high-quality output
- **Thoroughness**: ReAct enables comprehensive research
- **Organization**: Hierarchical structure manages complexity

## Learning Outcomes

This case study demonstrates:

1. How to **compose multiple patterns** effectively
2. When to use **hierarchical organization** for complex tasks
3. How **ReAct enables tool use** for information gathering
4. How **Reflexion improves quality** through iteration
5. **Production considerations** for AI agent systems

## Related Patterns

- Example 02: Basic ReAct pattern
- Example 06: Basic Reflexion pattern
- Example 15: Basic Hierarchical Workflow
- Case Study 1-2: Other multi-pattern compositions

## License

Part of the Prompt-Driven Agent Workflows project.

## Support

For questions or issues, see the main project documentation.
