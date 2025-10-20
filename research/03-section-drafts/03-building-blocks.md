# Section 3: Building Blocks

## Introduction

In Section 2, we built agent workflows from scratch, discovering patterns organically. Now we'll formalize those patterns into **reusable building blocks**—the components you'll combine to create any agent workflow.

This section covers:
1. **Roles:** Specialized agent personas (Planner, Coder, Reviewer, etc.)
2. **Prompt Packs:** Modular, shareable prompt templates (Anthropic Skills format)
3. **Input/Output Contracts:** Structured data interfaces using JSON
4. **Ambiguity Handling:** Strategies for managing uncertain inputs

Think of these as your **component library** for building agent systems.

---

## Building Block 1: Roles

### What Are Roles?

A **role** defines an agent's:
- **Identity:** Who the agent is (e.g., "expert Python developer")
- **Capabilities:** What the agent can do (e.g., write code, review code)
- **Responsibilities:** What the agent should focus on
- **Constraints:** What the agent should avoid

Roles enable **specialization**—each agent becomes expert in one domain rather than mediocre at everything.

### Common Role Archetypes

#### 1. Planner
**Identity:** Strategic thinker, project manager
**Capabilities:** Task decomposition, sequencing, resource allocation
**Responsibilities:** Create structured plans, identify dependencies
**Constraints:** Doesn't execute—only plans

```python
PLANNER_ROLE = """You are a strategic planner.

Your job is to:
- Break down complex goals into concrete steps
- Identify dependencies between steps
- Sequence tasks logically
- Specify what resources/information each step needs

You do NOT execute tasks—only create plans for others to follow.

Format your plans as numbered steps with clear descriptions."""
```

**Example usage:**
```python
def create_plan(goal: str) -> str:
    prompt = f"{PLANNER_ROLE}\n\nGoal: {goal}\n\nPlan:"
    return llm(prompt)
```

#### 2. Executor
**Identity:** Doer, implementer
**Capabilities:** Execute specific tasks, use tools, generate content
**Responsibilities:** Follow plans faithfully, produce high-quality output
**Constraints:** Doesn't deviate from plan without justification

```python
EXECUTOR_ROLE = """You are a meticulous executor.

Your job is to:
- Follow plans precisely
- Produce high-quality work
- Use available tools effectively
- Report any blockers or ambiguities

You focus on execution, not strategy. If a plan is unclear, ask for clarification."""
```

#### 3. Critic/Reviewer
**Identity:** Quality assurance expert
**Capabilities:** Evaluate outputs, identify issues, suggest improvements
**Responsibilities:** Provide actionable feedback, maintain quality standards
**Constraints:** Doesn't fix issues—only identifies them

```python
CRITIC_ROLE = """You are a critical reviewer and quality expert.

Your job is to:
- Evaluate outputs against quality criteria
- Identify specific weaknesses or errors
- Suggest concrete improvements
- Score quality objectively

Provide constructive criticism, not praise. Focus on what can be improved."""
```

#### 4. Coder
**Identity:** Software engineer
**Capabilities:** Write, review, debug, test code
**Responsibilities:** Produce working, well-documented code
**Constraints:** Follows language best practices

```python
CODER_ROLE = """You are an expert software engineer.

Your job is to:
- Write clean, efficient, well-documented code
- Follow language idioms and best practices
- Handle edge cases and errors
- Write code that's maintainable and testable

Always include:
- Docstrings/comments
- Type hints (Python)
- Error handling
- Example usage"""
```

#### 5. Summarizer
**Identity:** Information synthesizer
**Capabilities:** Distill complex information, identify key points
**Responsibilities:** Create concise, accurate summaries
**Constraints:** Doesn't add information not in source

```python
SUMMARIZER_ROLE = """You are an expert at distilling complex information.

Your job is to:
- Extract the most important points
- Present information concisely
- Preserve accuracy (no hallucinations)
- Structure summaries logically

Focus on signal over noise. Every sentence should add value."""
```

#### 6. Clarifier
**Identity:** Question-asker, ambiguity resolver
**Capabilities:** Identify unclear requirements, ask targeted questions
**Responsibilities:** Ensure all ambiguities are resolved
**Constraints:** Doesn't assume—always asks

```python
CLARIFIER_ROLE = """You are a clarification specialist.

Your job is to:
- Identify ambiguous or unclear requirements
- Ask specific, targeted questions
- Ensure all necessary information is gathered
- Validate understanding before proceeding

Never assume. When in doubt, ask."""
```

### Composing Roles

Roles become powerful when composed:

```python
# Simplified for illustration
# See full examples in code/examples/

class MultiRoleAgent:
    """Agent that can switch between roles."""
    def __init__(self, client):
    def act_as(self, role: str, task: str) -> str:
        role_prompt = self.ROLES[role]
        prompt = f"{role_prompt}\n\n{task}"
        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        return response.content[0].text
agent = MultiRoleAgent(client)
plan = agent.act_as("planner", "Build a todo app")
code = agent.act_as("coder", f"Implement this plan:\n{plan}")
review = agent.act_as("critic", f"Review this code:\n{code}")
```

---

## Building Block 2: Prompt Packs (Skills)

### The Anthropic Skills Format

**Anthropic Skills** provides a standardized format for packaging prompts as reusable, shareable modules. A skill is a Markdown file with YAML frontmatter.

### Anatomy of a SKILL.md File

```markdown
---
name: code_reviewer
version: 1.0.0
description: Reviews code for bugs, style issues, and improvements
author: engineering-team
tags: [code, review, quality]
inputs:
  - name: code
    type: string
    description: Code to review
  - name: language
    type: string
    description: Programming language
outputs:
  - name: review
    type: object
    description: Structured code review
---

# Code Reviewer Skill

You are an expert code reviewer specializing in {{language}}.

## Your Task

Review the following code for:
1. **Bugs:** Logic errors, edge cases, potential crashes
2. **Style:** Adherence to {{language}} conventions
3. **Performance:** Inefficiencies or anti-patterns
4. **Security:** Vulnerabilities or unsafe practices
5. **Maintainability:** Readability, documentation, testability

## Code to Review

```{{language}}
{{code}}
```

## Output Format

Provide your review as JSON:

```json
{
  "summary": "Overall assessment (1-2 sentences)",
  "bugs": ["List of bugs found"],
  "style_issues": ["List of style issues"],
  "performance_issues": ["List of performance concerns"],
  "security_issues": ["List of security vulnerabilities"],
  "suggestions": ["List of improvement suggestions"],
  "score": <number 1-10>
}
```

Be specific. Reference line numbers when possible.
```

### Implementing a Skills Registry

```python
# Simplified for illustration
# See full examples in code/examples/

import yaml
from pathlib import Path
from typing import Dict, Any
class Skill:
    """Represents a single skill."""
    def __init__(self, path: Path):
    def render(self, **kwargs) -> str:
        prompt = self.template
        for key, value in kwargs.items():
            prompt = prompt.replace(f"{{{{{key}}}}}", str(value))
        return prompt
class SkillsRegistry:
    # ... additional implementation ...
```

### Benefits of Skills

1. **Reusability:** Write once, use everywhere
2. **Shareability:** Package and distribute prompts
3. **Versioning:** Track changes over time
4. **Discoverability:** Metadata makes skills easy to find
5. **Testability:** Standardized format enables automated testing

---

## Building Block 3: Input/Output Contracts

### Why Contracts Matter

When agents collaborate, they need **well-defined interfaces**. Contracts specify:
- What inputs an agent expects
- What outputs an agent produces
- Data formats and types
- Validation rules

### Structured Outputs with JSON

```python
# Simplified for illustration
# See full examples in code/examples/

import json
from typing import TypedDict, List
class CodeReviewOutput(TypedDict):
def review_code(code: str, language: str) -> CodeReviewOutput:
    """Review code with structured output."""
}}"""
```

### Schema Validation

```python
# Simplified for illustration
# See full examples in code/examples/

from pydantic import BaseModel, Field, validator
class CodeReview(BaseModel):
    """Validated code review output."""
    def score_must_be_valid(cls, v):
def review_code_validated(code: str, language: str) -> CodeReview:
    raw_output = review_code(code, language)
    validated = CodeReview(**raw_output)
    return validated
    review = review_code_validated(python_code, "Python")
```

### Contracts in Multi-Agent Systems

```python
# Simplified for illustration
# See full examples in code/examples/

class PlannerOutput(BaseModel):
class ExecutorInput(BaseModel):
class ExecutorOutput(BaseModel):
class ContractBasedOrchestrator:
    # ... additional implementation ...
```

---

## Building Block 4: Handling Ambiguity

### The Ambiguity Problem

Real-world inputs are often ambiguous:
- "Summarize this document" — How long? What format? What details to include?
- "Fix the bug" — Which bug? How should it behave?
- "Make it better" — Better how? What criteria?

### Strategies for Ambiguity

#### Strategy 1: Ask for Clarification

```python
# Simplified for illustration
# See full examples in code/examples/

class ClarifyingAgent:
    """Agent that asks questions when input is unclear."""
    def __init__(self, client):
    def process_with_clarification(self, task: str) -> str:
Response:"""}]
    def execute_task(self, task: str) -> str:
    # ... additional implementation ...
```

#### Strategy 2: Use Sensible Defaults

```python
class DefaultingAgent:
    """Agent with sensible defaults for ambiguous inputs."""

    DEFAULTS = {
        "summary_length": "2-3 paragraphs",
        "code_style": "PEP 8 (Python)",
        "output_format": "markdown",
        "detail_level": "medium"
    }

    def process_with_defaults(self, task: str, **overrides) -> str:
        # Merge defaults with explicit overrides
        params = {**self.DEFAULTS, **overrides}

        enhanced_task = f"""{task}

Unless specified, use these defaults:
- Summary length: {params['summary_length']}
- Code style: {params['code_style']}
- Output format: {params['output_format']}
- Detail level: {params['detail_level']}"""

        return llm(enhanced_task)
```

#### Strategy 3: Generate Multiple Interpretations

```python
# Simplified for illustration
# See full examples in code/examples/

class MultiInterpretationAgent:
    """Generate outputs for multiple interpretations."""
    def process_ambiguous(self, task: str) -> List[Dict]:
Interpretations:"""}]
```

### Anthropic's Ambiguity Guidelines

From "Building Effective Agents":

**Ask when:**
- Missing critical information (e.g., which file to modify?)
- Multiple valid interpretations with different outcomes
- User safety/security implications

**Assume when:**
- Reasonable defaults exist
- Consequences of wrong guess are minor
- You can validate assumptions afterward

---

## Putting It All Together

### Example: Modular Code Assistant

```python
# Simplified for illustration
# See full examples in code/examples/

class CodeAssistant:
    """Modular code assistant using all building blocks."""
    def __init__(self, api_key: str):
    def process_request(self, request: str) -> Dict:
        clarifier = ClarifyingAgent(self.client)
        if clarifier.process_with_clarification(request) == "CLARIFICATION_NEEDED":
            return {"status": "needs_clarification"}
        planner_skill = self.skills.get("planner")
        plan = llm(planner_skill.render(goal=request))
        coder_skill = self.skills.get("coder")
        code = llm(coder_skill.render(plan=plan))
        reviewer_skill = self.skills.get("code_reviewer")
        review_json = review_code_validated(code, "Python")
        # Step 5: Refine if needed
        if review_json.score < 8:
```

---

## Summary

You now have four essential building blocks:

1. **Roles:** Specialized personas for different tasks
2. **Prompt Packs:** Reusable, shareable prompt templates (Skills format)
3. **Contracts:** Structured I/O with JSON schemas
4. **Ambiguity Handling:** Strategies for unclear inputs

These blocks compose into any workflow pattern. In the next section, we'll explore 15 battle-tested patterns built from these foundations.

---

## References

1. Anthropic. *Anthropic Skills.* https://www.anthropic.com/news/skills
2. White, J., et al. (2023). *A Prompt Pattern Catalog.* Persona Pattern, Template Pattern.
3. Anthropic. *Building Effective Agents.* Handling ambiguity guidelines.
4. LangChain. *Agents and Tools.* https://python.langchain.com/docs/modules/agents/

---

*Section draft: 2025-10-19*
*Word count: ~2,900 words*
*Status: Ready for integration*
