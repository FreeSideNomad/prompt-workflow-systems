# Research Report Generator - Quick Reference

## One-Liner
Multi-pattern AI system generating research reports using ReAct (research) + Hierarchical (organization) + Reflexion (quality).

## Usage

```python
from research_report_generator import (
    create_standard_report_generator
)

# Create generator
generator = create_standard_report_generator()

# Generate report
result = generator.generate_report(
    topic="Your Research Topic",
    report_type="comprehensive"
)

# Access results
print(result["report"])              # Full report text
print(result["statistics"])          # Performance metrics
```

## File Guide

| File | Purpose | Lines |
|------|---------|-------|
| research_report_generator.py | Main system | 650 |
| research_tools.py | Mock research tools | 450 |
| report_templates.py | Formatting utilities | 380 |
| test_research_report.py | Unit tests | 450 |
| README.md | User guide | 350 |
| GUIDE.md | 4,400-word narrative | - |
| ARCHITECTURE.md | Technical diagrams | 400 |
| example_output.txt | Sample output | - |

## Architecture Layers

```
Layer 1: Root Orchestrator
         ↓ (plans parts)
Layer 2: Sub-Orchestrators (3)
         ↓ (plans sections)
Layer 3: Section Workers (7)
         ↓ (executes)
         Research (ReAct) → Write (Reflexion)
```

## Key Classes

```python
# Top level
RootOrchestrator()
├── add_sub_orchestrator(sub)
└── generate_report(topic, report_type)

# Middle level
SubOrchestrator(name, part_type)
├── add_worker(worker)
└── create_part(topic, instructions)

# Worker level
SectionWorker(section_name, section_type)
└── create_section(topic, instructions)
    ├── ReActResearcher.research(query)
    └── ReflexionReporter.write_section(...)

# Pattern implementations
ReActResearcher()
└── research(query, max_steps=6)
    └── Returns: {findings, sources, steps}

ReflexionReporter(threshold=7.0, max_attempts=3)
└── write_section(name, content, requirements)
    └── Returns: {text, score, attempts, status}
```

## Pattern Cheat Sheet

### ReAct Pattern
```python
# Each worker researches with tools
researcher = ReActResearcher()
result = researcher.research("Query")

# Available tools:
- search[query]          # Search information
- fetch[url]            # Get content
- summarize[text]       # Condense text
- fact_check[claim]     # Verify claim
```

### Hierarchical Pattern
```python
# 3-level structure
root = RootOrchestrator()
sub = SubOrchestrator("Part Name", "part_type")
worker = SectionWorker("Section Name", "type")

sub.add_worker(worker)
root.add_sub_orchestrator(sub)
```

### Reflexion Pattern
```python
# Iterative improvement
reporter = ReflexionReporter(
    quality_threshold=7.0,  # Min acceptable score
    max_attempts=3          # Max retry attempts
)

# Automatically: Write → Evaluate → Reflect → Retry
```

## Configuration

```python
# Quality threshold
reporter = ReflexionReporter(
    quality_threshold=8.0,  # Higher = stricter
    max_attempts=5          # More attempts allowed
)

# Research depth
researcher = ReActResearcher()
result = researcher.research(
    query="...",
    max_steps=10  # More steps = deeper research
)
```

## Standard Report Structure

```
Introduction
├── Executive Summary
└── Background

Main Content
├── Key Findings
├── Analysis
└── Case Studies

Conclusion
├── Summary
└── Future Directions
```

## Custom Structure Example

```python
root = RootOrchestrator()

# Custom part
analysis = SubOrchestrator("Analysis", "analysis")
analysis.add_worker(
    SectionWorker("Data Analysis", "data")
)
analysis.add_worker(
    SectionWorker("Statistical Tests", "statistics")
)

root.add_sub_orchestrator(analysis)
result = root.generate_report(topic="...")
```

## Tool Registry

Add custom tools:

```python
def my_tool(arg: str) -> str:
    """Your tool implementation."""
    return "result"

# In ReActResearcher.__init__:
self.tools = {
    "search": search_tool,
    "fetch": fetch_content_tool,
    "my_tool": my_tool,  # Add here
}
```

## Metrics

```python
result = generator.generate_report(topic)

stats = result["statistics"]
# {
#     "total_parts": 3,
#     "total_sections": 7,
#     "average_quality": 8.1,
#     "total_writing_attempts": 11
# }
```

## Testing

```bash
# Run all tests
python test_research_report.py

# Run specific test
python -m unittest test_research_report.TestReActResearcher

# With verbose output
python test_research_report.py -v
```

## Common Patterns

### Generate Report
```python
generator = create_standard_report_generator()
result = generator.generate_report(
    topic="AI Safety 2024"
)
print(result["report"])
```

### Access Section Details
```python
for part in result["parts"]:
    print(f"Part: {part['part_name']}")
    for section in part["sections"]:
        print(f"  Section: {section['section_name']}")
        print(f"  Quality: {section['quality_score']}")
        print(f"  Attempts: {section['attempts']}")
```

### Custom Evaluation
```python
def my_evaluator(text, requirements):
    # Your scoring logic
    score = calculate_score(text)
    feedback = generate_feedback(text)
    return score, feedback

reporter._evaluate_section = my_evaluator
```

## Environment Setup

```bash
# .env file
PROMPT_API_KEY=your-api-key
PROMPT_API_MODEL=claude-sonnet-4

# Or export
export PROMPT_API_KEY="your-key"
export PROMPT_API_MODEL="claude-sonnet-4"
```

## Performance

| Metric | Typical |
|--------|---------|
| Time | 2-4 min |
| Quality | 7.8/10 |
| Research | 4 steps/section |
| Attempts | 1-2/section |
| Tokens | 60K-80K |

## Error Handling

System includes fallbacks:
- Parsing failures → Default values
- Unknown tools → Error observation
- Quality evaluation → Default 5.0 score
- Max iterations → Return best attempt

## Debug Tips

1. **Check conversation history**: `result['conversation']`
2. **View reflections**: `result['reflections']`
3. **Examine research steps**: Count in conversation
4. **Quality scores**: In section metadata

## Extending

### Add Section Type
```python
# 1. Create worker
new_worker = SectionWorker(
    "Methodology",
    "methodology"
)

# 2. Add to sub-orchestrator
sub.add_worker(new_worker)
```

### Add Tool
```python
# 1. Implement tool function
def analyze_tool(data):
    return analysis_result

# 2. Register in TOOLS dict
TOOLS["analyze"] = analyze_tool
```

### Change Structure
```python
# Create custom hierarchy
root = RootOrchestrator()

# Add your parts
literature = SubOrchestrator("Literature", "review")
methods = SubOrchestrator("Methods", "methodology")
results = SubOrchestrator("Results", "findings")

root.add_sub_orchestrator(literature)
root.add_sub_orchestrator(methods)
root.add_sub_orchestrator(results)
```

## Troubleshooting

**Low quality scores?**
- Increase max_attempts
- Lower quality_threshold
- Improve prompts in reporter

**Generic content?**
- Add topic to knowledge base
- Use real research APIs
- Increase research steps

**Parsing errors?**
- Check LLM output format
- Review regex patterns
- Add fallback parsing

**Slow generation?**
- Reduce max_steps
- Reduce max_attempts
- Use faster model

## Production Checklist

- [ ] Replace mock tools with real APIs
- [ ] Add authentication/authorization
- [ ] Implement caching for research
- [ ] Add database for report storage
- [ ] Create web UI
- [ ] Set up monitoring
- [ ] Configure rate limiting
- [ ] Add proper citation format
- [ ] Implement parallel execution
- [ ] Add export to PDF/DOCX

## Related Examples

- Example 02: Basic ReAct
- Example 06: Basic Reflexion
- Example 15: Basic Hierarchical Workflow
- Case Study 1-2: Other multi-pattern systems

## Support

See main README.md and GUIDE.md for detailed documentation.
