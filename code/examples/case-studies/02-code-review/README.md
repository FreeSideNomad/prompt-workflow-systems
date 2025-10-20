# Code Review Assistant - Case Study 2

A sophisticated code review assistant demonstrating the composition of
three powerful patterns: **PEC (Planner-Executor-Critic)**,
**Orchestrator-Worker**, and **Skills**.

## Overview

This case study showcases how multiple architectural patterns can be
composed to create a comprehensive automated code review system that:

- Plans review strategy based on code structure
- Delegates specialized reviews to expert workers
- Evaluates review quality and provides feedback
- Uses modular skills for security, performance, style, and docs

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Code Review Assistant                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐         │
│  │ Planner  │───▶│ Executor │───▶│  Critic  │  (PEC)  │
│  └──────────┘    └────┬─────┘    └──────────┘         │
│                       │                                 │
│                  ┌────▼──────┐                         │
│                  │Orchestrator│     (Orchestrator)     │
│                  └────┬──────┘                         │
│                       │                                 │
│        ┌──────────────┼──────────────┐                │
│        │              │              │                 │
│   ┌────▼────┐   ┌────▼────┐   ┌────▼────┐           │
│   │Security │   │  Perf   │   │  Style  │  (Skills) │
│   │ Worker  │   │ Worker  │   │ Worker  │           │
│   └─────────┘   └─────────┘   └─────────┘           │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Pattern Composition

### 1. PEC Pattern (Strategic Layer)

- **Planner**: Analyzes files and creates review strategy
- **Executor**: Coordinates review execution via orchestrator
- **Critic**: Evaluates review quality and suggests improvements

### 2. Orchestrator-Worker (Coordination Layer)

- **Orchestrator**: Routes review tasks to specialized workers
- **Workers**: Execute focused reviews (security, performance, etc.)

### 3. Skills (Capability Layer)

- **Security Skill**: Vulnerability detection
- **Performance Skill**: Optimization opportunities
- **Style Skill**: Code quality and PEP 8 compliance
- **Documentation Skill**: Docstring and comment quality

## Installation

```bash
cd /Users/igor/code/prompt-workflow-systems/code/examples/case-studies/02-code-review

# Install dependencies (if not already installed)
pip install anthropic openai python-dotenv

# Ensure .env is configured with API key
cp ../../.env .env
```

## Usage

### Review Single File

```bash
python code_review_assistant.py sample_code/user_auth.py
```

### Review Directory

```bash
python code_review_assistant.py sample_code/
```

### Run Tests

```bash
python tests/test_code_review.py
```

## Example Output

```
Code Review Assistant
======================================================================

Found 5 Python files to review

Planning review strategy...
Review aspects: security, performance, style, documentation
Files prioritized: 5

Executing review...
  [1/5] user_auth.py
  [2/5] data_processor.py
  [3/5] api_handler.py
  [4/5] database_manager.py
  [5/5] utils.py

Evaluating review quality...
Quality score: 82.5/100

Code Review Summary
======================================================================

Files reviewed: 5
Total findings: 47
Average score: 65.2/100

Results by file:
----------------------------------------------------------------------

user_auth.py - Score: 60.0/100

  [CRITICAL] 2 issue(s)
    Line 12: Hardcoded credentials/secrets found
      Fix: Use environment variables or secure vault
    Line 13: Hardcoded credentials/secrets found
      Fix: Use environment variables or secure vault

  [HIGH] 3 issue(s)
    Line 18: Possible SQL injection via string concatenation
      Fix: Use parameterized queries with ? or %s placeholders
    ...
```

## Key Features

1. **Multi-aspect Review**: Security, performance, style, docs
2. **Pattern-based Detection**: Fast regex-based issue detection
3. **LLM-enhanced Analysis**: Deep semantic code understanding
4. **Quality Scoring**: Objective code quality metrics
5. **Self-evaluation**: Critic assesses review thoroughness

## Sample Files

The `sample_code/` directory contains Python files with intentional
issues for demonstration:

- `user_auth.py`: Security vulnerabilities
- `data_processor.py`: Performance problems
- `api_handler.py`: Style and documentation issues
- `database_manager.py`: SQL injection risks
- `utils.py`: Mixed quality issues

## Configuration

Environment variables (in `.env`):

```
PROMPT_API_KEY=your-api-key
PROMPT_API_MODEL=gpt-4o  # or claude-sonnet-4
```

## Project Structure

```
02-code-review/
├── code_review_assistant.py    # Main application
├── skills/                      # Review skills (workers)
│   ├── __init__.py
│   ├── security_review.py      # Security analysis
│   ├── performance_review.py   # Performance analysis
│   ├── style_review.py         # Style compliance
│   └── documentation_review.py # Documentation quality
├── sample_code/                 # Demo files to review
│   ├── user_auth.py
│   ├── data_processor.py
│   ├── api_handler.py
│   ├── database_manager.py
│   └── utils.py
├── tests/
│   └── test_code_review.py     # Unit tests
├── README.md                    # This file
└── GUIDE.md                     # Narrative guide
```

## Benefits of Pattern Composition

1. **Separation of Concerns**
   - Planning, execution, and evaluation are distinct
   - Each worker focuses on one aspect of review

2. **Scalability**
   - Easy to add new review skills
   - Workers can be parallelized

3. **Quality Assurance**
   - Critic provides meta-review
   - Self-improving through feedback

4. **Maintainability**
   - Modular skill implementation
   - Clear architectural boundaries

## Extending the System

### Add New Review Skill

1. Create new skill in `skills/new_skill.py`
2. Implement `review(code, file_path)` method
3. Return list of `ReviewFinding` objects
4. Register in `CodeReviewOrchestrator._load_workers()`

### Customize Review Aspects

Edit `CodeReviewPlanner.create_review_plan()` to adjust:
- Priority ordering logic
- Aspect selection criteria
- Review depth/breadth tradeoffs

## Performance Characteristics

- **Pattern-based checks**: <100ms per file
- **LLM analysis**: 2-5 seconds per file per aspect
- **Typical review**: 10-20 seconds for 5 files
- **Scalability**: Linear with file count

## Limitations

1. LLM analysis limited to ~3000 chars per file
2. Pattern matching may miss context-dependent issues
3. No cross-file dependency analysis
4. Requires API calls for deep analysis

## Future Enhancements

- [ ] Parallel worker execution
- [ ] Incremental review (only changed files)
- [ ] Cross-file analysis (imports, dependencies)
- [ ] Custom rule configuration
- [ ] Integration with CI/CD pipelines
- [ ] Interactive fix suggestions

## References

- See `GUIDE.md` for detailed architectural narrative
- Pattern implementations in `/code/examples/`
- Common utilities in `/code/common/`

## License

Part of the Prompt-Driven Agent Workflows project.
