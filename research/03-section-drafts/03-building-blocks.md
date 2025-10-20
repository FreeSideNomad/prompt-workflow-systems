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
class MultiRoleAgent:
    """Agent that can switch between roles."""

    ROLES = {
        "planner": PLANNER_ROLE,
        "executor": EXECUTOR_ROLE,
        "critic": CRITIC_ROLE,
        "coder": CODER_ROLE,
    }

    def __init__(self, client):
        self.client = client

    def act_as(self, role: str, task: str) -> str:
        """Execute task in specified role."""
        role_prompt = self.ROLES[role]

        prompt = f"{role_prompt}\n\n{task}"

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text

# Usage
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
import yaml
from pathlib import Path
from typing import Dict, Any

class Skill:
    """Represents a single skill."""

    def __init__(self, path: Path):
        content = path.read_text()

        # Split frontmatter and body
        parts = content.split("---", 2)
        self.metadata = yaml.safe_load(parts[1])
        self.template = parts[2].strip()

    def render(self, **kwargs) -> str:
        """Render skill template with variables."""
        prompt = self.template

        # Simple template substitution
        for key, value in kwargs.items():
            prompt = prompt.replace(f"{{{{{key}}}}}", str(value))

        return prompt


class SkillsRegistry:
    """Manages collection of skills."""

    def __init__(self, skills_dir: str = "skills"):
        self.skills_dir = Path(skills_dir)
        self.skills: Dict[str, Skill] = {}
        self._load_skills()

    def _load_skills(self):
        """Load all skills from directory."""
        for skill_file in self.skills_dir.glob("*.md"):
            skill = Skill(skill_file)
            self.skills[skill.metadata["name"]] = skill

    def get(self, name: str) -> Skill:
        """Get skill by name."""
        return self.skills[name]

    def list(self) -> list:
        """List all available skills."""
        return [
            {
                "name": skill.metadata["name"],
                "description": skill.metadata["description"],
                "version": skill.metadata["version"]
            }
            for skill in self.skills.values()
        ]


# Usage
registry = SkillsRegistry("./skills")

# List available skills
print(registry.list())

# Use a skill
reviewer_skill = registry.get("code_reviewer")
prompt = reviewer_skill.render(
    language="Python",
    code="def divide(a, b):\n    return a / b"
)

response = client.messages.create(
    model="claude-sonnet-4-5",
    max_tokens=1000,
    messages=[{"role": "user", "content": prompt}]
)

print(response.content[0].text)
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
import json
from typing import TypedDict, List

class CodeReviewOutput(TypedDict):
    summary: str
    bugs: List[str]
    style_issues: List[str]
    performance_issues: List[str]
    security_issues: List[str]
    suggestions: List[str]
    score: int


def review_code(code: str, language: str) -> CodeReviewOutput:
    """Review code with structured output."""

    prompt = f"""Review this {language} code and respond with ONLY valid JSON (no markdown, no explanation):

{code}

JSON format:
{{
  "summary": "string",
  "bugs": ["string"],
  "style_issues": ["string"],
  "performance_issues": ["string"],
  "security_issues": ["string"],
  "suggestions": ["string"],
  "score": number
}}"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )

    # Parse JSON
    review_json = json.loads(response.content[0].text)

    return review_json
```

### Schema Validation

```python
from pydantic import BaseModel, Field, validator

class CodeReview(BaseModel):
    """Validated code review output."""

    summary: str = Field(..., min_length=10, max_length=500)
    bugs: List[str]
    style_issues: List[str]
    performance_issues: List[str]
    security_issues: List[str]
    suggestions: List[str]
    score: int = Field(..., ge=1, le=10)

    @validator('score')
    def score_must_be_valid(cls, v):
        if v < 1 or v > 10:
            raise ValueError('Score must be between 1 and 10')
        return v


def review_code_validated(code: str, language: str) -> CodeReview:
    """Review code with schema validation."""

    # Get LLM response
    raw_output = review_code(code, language)

    # Validate against schema
    validated = CodeReview(**raw_output)

    return validated

# Usage
try:
    review = review_code_validated(python_code, "Python")
    print(f"Score: {review.score}/10")
    print(f"Found {len(review.bugs)} bugs")
except Exception as e:
    print(f"Validation failed: {e}")
```

### Contracts in Multi-Agent Systems

```python
class PlannerOutput(BaseModel):
    steps: List[str]
    dependencies: Dict[str, List[str]]
    estimated_time: int  # minutes

class ExecutorInput(BaseModel):
    step_description: str
    context: Dict[str, Any]
    tools_available: List[str]

class ExecutorOutput(BaseModel):
    result: str
    tools_used: List[str]
    success: bool
    errors: List[str]


class ContractBasedOrchestrator:
    """Orchestrator using strict contracts."""

    def __init__(self, planner, executor):
        self.planner = planner
        self.executor = executor

    def execute_workflow(self, goal: str) -> List[ExecutorOutput]:
        # Planner produces PlannerOutput
        plan: PlannerOutput = self.planner.plan(goal)

        results = []
        for step in plan.steps:
            # Create validated input for executor
            executor_input = ExecutorInput(
                step_description=step,
                context={},
                tools_available=["search", "calculator"]
            )

            # Executor produces ExecutorOutput
            output: ExecutorOutput = self.executor.execute(executor_input)
            results.append(output)

        return results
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
class ClarifyingAgent:
    """Agent that asks questions when input is unclear."""

    def __init__(self, client):
        self.client = client

    def process_with_clarification(self, task: str) -> str:
        # Check if task is clear
        clarification_check = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": f"""Analyze this task for ambiguities:

Task: {task}

If the task is completely clear, respond with "CLEAR".
If ambiguous, respond with "AMBIGUOUS" followed by specific questions.

Response:"""}]
        ).content[0].text

        if clarification_check.startswith("AMBIGUOUS"):
            # Extract questions
            questions = clarification_check.replace("AMBIGUOUS", "").strip()
            print(f"Need clarification:\n{questions}")
            return "CLARIFICATION_NEEDED"

        # Task is clear, proceed
        return self.execute_task(task)

    def execute_task(self, task: str) -> str:
        # Execute the task
        return self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1000,
            messages=[{"role": "user", "content": task}]
        ).content[0].text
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
class MultiInterpretationAgent:
    """Generate outputs for multiple interpretations."""

    def process_ambiguous(self, task: str) -> List[Dict]:
        # Identify possible interpretations
        interpretations = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": f"""List 2-3 reasonable interpretations of this task:

Task: {task}

Interpretations:"""}]
        ).content[0].text.split("\n")

        # Generate output for each interpretation
        results = []
        for interp in interpretations:
            if interp.strip():
                output = llm(f"{task}\n\nInterpretation: {interp}")
                results.append({
                    "interpretation": interp,
                    "output": output
                })

        return results

# Usage
agent = MultiInterpretationAgent(client)
results = agent.process_ambiguous("Make the report better")

for i, result in enumerate(results):
    print(f"\n=== Interpretation {i+1} ===")
    print(result["interpretation"])
    print(result["output"][:200] + "...")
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
class CodeAssistant:
    """Modular code assistant using all building blocks."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.skills = SkillsRegistry("./skills")

    def process_request(self, request: str) -> Dict:
        """Process coding request using roles, skills, and contracts."""

        # Step 1: Clarify ambiguities
        clarifier = ClarifyingAgent(self.client)
        if clarifier.process_with_clarification(request) == "CLARIFICATION_NEEDED":
            return {"status": "needs_clarification"}

        # Step 2: Plan (using Planner role)
        planner_skill = self.skills.get("planner")
        plan = llm(planner_skill.render(goal=request))

        # Step 3: Execute (using Coder role)
        coder_skill = self.skills.get("coder")
        code = llm(coder_skill.render(plan=plan))

        # Step 4: Review (using Critic role + structured output)
        reviewer_skill = self.skills.get("code_reviewer")
        review_json = review_code_validated(code, "Python")

        # Step 5: Refine if needed
        if review_json.score < 8:
            refiner_skill = self.skills.get("code_refiner")
            code = llm(refiner_skill.render(
                code=code,
                feedback=review_json.suggestions
            ))

        return {
            "status": "success",
            "plan": plan,
            "code": code,
            "review": review_json,
        }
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
