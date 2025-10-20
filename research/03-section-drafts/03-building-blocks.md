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
import os
from typing import Optional
from anthropic import Anthropic

# Initialize client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

PLANNER_ROLE = """You are a strategic planner.

Your job is to:
- Break down complex goals into concrete steps
- Identify dependencies between steps
- Sequence tasks logically
- Specify what resources/information each step needs

You do NOT execute tasks—only create plans for others to follow.

Format your plans as numbered steps with clear descriptions."""


def create_plan(goal: str, system_prompt: Optional[str] = None) -> str:
    """
    Create a structured plan for achieving a goal.

    Args:
        goal: The objective to achieve
        system_prompt: Optional override for the planner role

    Returns:
        A numbered plan with concrete steps

    Example:
        >>> goal = "Build a weather app"
        >>> plan = create_plan(goal)
        >>> print(plan)
        1. Define core features (forecast, location search, alerts)
        2. Design data model for weather data
        3. Set up API integration with weather service
        ...
    """
    system = system_prompt or PLANNER_ROLE
    prompt = f"Goal: {goal}\n\nCreate a detailed plan to achieve this goal:"

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=2000,
        temperature=0.3,  # Lower temperature for more focused planning
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text


# Example usage
if __name__ == "__main__":
    # Example 1: Simple planning task
    goal1 = "Organize a team workshop on prompt engineering"
    plan1 = create_plan(goal1)
    print("Plan for workshop:")
    print(plan1)
    print("\n" + "="*60 + "\n")

    # Example 2: Technical project planning
    goal2 = "Implement user authentication in a web application"
    plan2 = create_plan(goal2)
    print("Plan for authentication:")
    print(plan2)
```

#### 2. Executor
**Identity:** Doer, implementer
**Capabilities:** Execute specific tasks, use tools, generate content
**Responsibilities:** Follow plans faithfully, produce high-quality output
**Constraints:** Doesn't deviate from plan without justification

```python
import os
from typing import Optional, Dict, Any
from anthropic import Anthropic

# Initialize client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

EXECUTOR_ROLE = """You are a meticulous executor.

Your job is to:
- Follow plans precisely
- Produce high-quality work
- Use available tools effectively
- Report any blockers or ambiguities

You focus on execution, not strategy. If a plan is unclear,
ask for clarification."""


def execute_plan(plan: str, context: str = "",
                 system_prompt: Optional[str] = None) -> Dict[str, Any]:
    """
    Execute a plan and produce results.

    Args:
        plan: The plan to execute (numbered steps)
        context: Additional context or constraints
        system_prompt: Optional override for the executor role

    Returns:
        Dictionary with execution results and metadata

    Example:
        >>> plan = '''1. Research topic
        ...           2. Create outline
        ...           3. Write draft'''
        >>> result = execute_plan(plan)
        >>> print(result['output'])
    """
    system = system_prompt or EXECUTOR_ROLE

    prompt_parts = [f"Execute this plan:\n\n{plan}"]

    if context:
        prompt_parts.append(f"\nAdditional context: {context}")

    prompt_parts.append("\nProvide the execution results:")
    prompt = "\n".join(prompt_parts)

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=2048,
        temperature=0.5,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )

    return {
        'output': response.content[0].text,
        'plan': plan,
        'context': context
    }


# Example usage
if __name__ == "__main__":
    # Example: Execute a research plan
    research_plan = """1. Search for recent papers on prompt engineering
2. Identify key themes and patterns
3. Summarize findings in bullet points
4. Note any gaps or limitations"""

    result = execute_plan(
        plan=research_plan,
        context="Focus on papers from 2024-2025"
    )

    print("Execution Results:")
    print("=" * 60)
    print(result['output'])
```

#### 3. Critic/Reviewer
**Identity:** Quality assurance expert
**Capabilities:** Evaluate outputs, identify issues, suggest improvements
**Responsibilities:** Provide actionable feedback, maintain quality standards
**Constraints:** Doesn't fix issues—only identifies them

```python
import os
import re
from typing import Optional, Dict, Any, Tuple
from anthropic import Anthropic

# Initialize client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

CRITIC_ROLE = """You are a critical reviewer and quality expert.

Your job is to:
- Evaluate outputs against quality criteria
- Identify specific weaknesses or errors
- Suggest concrete improvements
- Score quality objectively

Provide constructive criticism, not praise. Focus on what can
be improved."""


def critique_output(output: str, criteria: str = "",
                    system_prompt: Optional[str] = None) -> Dict[str, Any]:
    """
    Critique and evaluate output quality.

    Args:
        output: The output to review
        criteria: Quality criteria to evaluate against
        system_prompt: Optional override for the critic role

    Returns:
        Dictionary with score, issues, and suggestions

    Example:
        >>> text = "The product is good and works fine."
        >>> result = critique_output(text, "Check for specificity")
        >>> print(result['score'], result['issues'])
    """
    system = system_prompt or CRITIC_ROLE

    prompt = f"""Review this output:

{output}

{f'Evaluate against these criteria: {criteria}' if criteria else ''}

Provide feedback in this format:
Score: [1-10]
Issues: [Bullet list of problems]
Suggestions: [Specific improvements]"""

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=1024,
        temperature=0.0,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )

    critique_text = response.content[0].text

    # Parse score
    score_match = re.search(r'Score:\s*(\d+)', critique_text)
    score = int(score_match.group(1)) if score_match else 5

    return {
        'score': score,
        'full_critique': critique_text,
        'passed': score >= 7
    }


# Example usage
if __name__ == "__main__":
    # Example: Critique a code snippet
    code_sample = """
def add(a, b):
    return a + b
"""

    result = critique_output(
        output=code_sample,
        criteria="Check for documentation, type hints, error handling"
    )

    print(f"Quality Score: {result['score']}/10")
    print(f"Passed: {result['passed']}")
    print("\nFull Critique:")
    print("=" * 60)
    print(result['full_critique'])
```

#### 4. Coder
**Identity:** Software engineer
**Capabilities:** Write, review, debug, test code
**Responsibilities:** Produce working, well-documented code
**Constraints:** Follows language best practices

```python
import os
from typing import Optional, Dict, Any
from anthropic import Anthropic

# Initialize client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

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


def generate_code(specification: str, language: str = "Python",
                  system_prompt: Optional[str] = None) -> Dict[str, Any]:
    """
    Generate code from a specification.

    Args:
        specification: Description of what the code should do
        language: Programming language (default: Python)
        system_prompt: Optional override for the coder role

    Returns:
        Dictionary with generated code and explanation

    Example:
        >>> spec = "Function to validate email addresses"
        >>> result = generate_code(spec)
        >>> print(result['code'])
    """
    system = system_prompt or CODER_ROLE

    prompt = f"""Write {language} code for this specification:

{specification}

Requirements:
- Include complete, working code
- Add type hints and docstrings
- Handle edge cases
- Include example usage

Provide the code:"""

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=2048,
        temperature=0.3,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )

    output = response.content[0].text

    # Extract code from markdown if present
    if "```" in output:
        code_start = output.find("```") + 3
        if "\n" in output[code_start:]:
            code_start = output.find("\n", code_start) + 1
        code_end = output.find("```", code_start)
        code = output[code_start:code_end].strip()
    else:
        code = output

    return {
        'code': code,
        'full_response': output,
        'language': language
    }


# Example usage
if __name__ == "__main__":
    # Example: Generate email validator
    spec = """Create a function that validates email addresses.
Must handle common formats and return True/False."""

    result = generate_code(spec, language="Python")

    print("Generated Code:")
    print("=" * 60)
    print(result['code'])
```

#### 5. Summarizer
**Identity:** Information synthesizer
**Capabilities:** Distill complex information, identify key points
**Responsibilities:** Create concise, accurate summaries
**Constraints:** Doesn't add information not in source

```python
import os
from typing import Optional, Dict, Any
from anthropic import Anthropic

# Initialize client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SUMMARIZER_ROLE = """You are an expert at distilling complex information.

Your job is to:
- Extract the most important points
- Present information concisely
- Preserve accuracy (no hallucinations)
- Structure summaries logically

Focus on signal over noise. Every sentence should add value."""


def summarize_text(text: str, target_length: str = "2-3 paragraphs",
                   focus: str = "",
                   system_prompt: Optional[str] = None) -> Dict[str, Any]:
    """
    Summarize text concisely.

    Args:
        text: The text to summarize
        target_length: Desired summary length
        focus: Specific aspects to emphasize
        system_prompt: Optional override for the summarizer role

    Returns:
        Dictionary with summary and metadata

    Example:
        >>> article = "Long article text..."
        >>> result = summarize_text(article, focus="key findings")
        >>> print(result['summary'])
    """
    system = system_prompt or SUMMARIZER_ROLE

    prompt_parts = [f"Summarize this text in {target_length}:"]

    if focus:
        prompt_parts.append(f"\nFocus on: {focus}")

    prompt_parts.extend([f"\nText:\n{text}", "\nSummary:"])
    prompt = "\n".join(prompt_parts)

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=1024,
        temperature=0.3,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )

    summary = response.content[0].text

    return {
        'summary': summary,
        'original_length': len(text.split()),
        'summary_length': len(summary.split()),
        'compression_ratio': len(text) / len(summary)
    }


# Example usage
if __name__ == "__main__":
    # Example: Summarize a technical article
    article = """
    Machine learning has transformed software development.
    Deep learning models can now perform tasks that were
    impossible just a decade ago. However, these models require
    substantial computational resources and training data.
    The field continues to evolve rapidly with new techniques
    emerging regularly.
    """

    result = summarize_text(
        article,
        target_length="1 sentence",
        focus="main impact"
    )

    print(f"Original: {result['original_length']} words")
    print(f"Summary: {result['summary_length']} words")
    print(f"Compression: {result['compression_ratio']:.1f}x")
    print("\nSummary:")
    print("=" * 60)
    print(result['summary'])
```

#### 6. Clarifier
**Identity:** Question-asker, ambiguity resolver
**Capabilities:** Identify unclear requirements, ask targeted questions
**Responsibilities:** Ensure all ambiguities are resolved
**Constraints:** Doesn't assume—always asks

```python
import os
import json
from typing import Optional, Dict, Any, List
from anthropic import Anthropic

# Initialize client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

CLARIFIER_ROLE = """You are a clarification specialist.

Your job is to:
- Identify ambiguous or unclear requirements
- Ask specific, targeted questions
- Ensure all necessary information is gathered
- Validate understanding before proceeding

Never assume. When in doubt, ask."""


def identify_ambiguities(request: str,
                         system_prompt: Optional[str] = None) -> Dict[str, Any]:
    """
    Identify unclear aspects and generate clarifying questions.

    Args:
        request: The request/requirement to analyze
        system_prompt: Optional override for the clarifier role

    Returns:
        Dictionary with questions and analysis

    Example:
        >>> req = "Build a website"
        >>> result = identify_ambiguities(req)
        >>> print(result['questions'])
    """
    system = system_prompt or CLARIFIER_ROLE

    prompt = f"""Analyze this request for ambiguities:

"{request}"

Identify what needs clarification. Respond in JSON format:
{{
  "has_ambiguities": true/false,
  "questions": ["question1", "question2", ...]
}}

Be specific about what information is missing."""

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=1024,
        temperature=0.3,
        system=system,
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.content[0].text

    # Parse JSON response
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])
    except (json.JSONDecodeError, ValueError):
        data = {
            "has_ambiguities": True,
            "questions": ["Could not parse response"]
        }

    return {
        'has_ambiguities': data.get('has_ambiguities', False),
        'questions': data.get('questions', []),
        'raw_response': text
    }


# Example usage
if __name__ == "__main__":
    # Example: Vague request
    vague_request = "Create a function to process data"

    result = identify_ambiguities(vague_request)

    if result['has_ambiguities']:
        print("Ambiguities detected!")
        print("\nQuestions to clarify:")
        for i, q in enumerate(result['questions'], 1):
            print(f"  {i}. {q}")
    else:
        print("Request is clear. Ready to proceed.")

    # Example 2: Specific request
    print("\n" + "=" * 60 + "\n")

    specific_request = "Create a Python function named validate_email that takes a string and returns True if it's a valid email format"

    result2 = identify_ambiguities(specific_request)

    print(f"Ambiguities in specific request: {result2['has_ambiguities']}")
    if result2['questions']:
        print("Questions:", result2['questions'])
```

### Composing Roles

Roles become powerful when composed:

```python
"""
Multi-role agent system demonstrating role composition.

This example shows how to combine multiple specialized roles
(Planner, Coder, Critic) in a single agent workflow.
"""
import os
from typing import Dict, Optional
from anthropic import Anthropic


class MultiRoleAgent:
    """Agent that can switch between specialized roles."""

    # Define all available roles
    ROLES = {
        "planner": """You are a strategic planner.
Break down goals into numbered steps. Be specific and actionable.
Do NOT execute—only plan.""",

        "coder": """You are an expert software engineer.
Write clean, well-documented code with:
- Docstrings and comments
- Type hints
- Error handling
- Example usage""",

        "critic": """You are a critical code reviewer.
Identify:
- Bugs and logic errors
- Style violations
- Performance issues
- Security vulnerabilities
Provide specific, actionable feedback.""",

        "summarizer": """You are an information synthesizer.
Extract key points and present them concisely.
Preserve accuracy—no hallucinations.""",
    }

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize multi-role agent.

        Args:
            api_key: Anthropic API key (or from env)
        """
        self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        self.conversation_history: Dict[str, list] = {}

    def act_as(self, role: str, task: str, temperature: float = 0.5) -> str:
        """
        Execute a task using a specific role.

        Args:
            role: Role to assume (planner, coder, critic, summarizer)
            task: Task description
            temperature: Sampling temperature (0-1)

        Returns:
            Response from the agent in that role

        Raises:
            ValueError: If role is not recognized
        """
        if role not in self.ROLES:
            raise ValueError(
                f"Unknown role: {role}. "
                f"Available: {', '.join(self.ROLES.keys())}"
            )

        system_prompt = self.ROLES[role]

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=2000,
            temperature=temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": task}]
        )

        return response.content[0].text


# Example usage: Build a todo app with role composition
if __name__ == "__main__":
    agent = MultiRoleAgent()

    print("="*70)
    print("MULTI-ROLE AGENT WORKFLOW")
    print("="*70)

    # Step 1: Plan the project
    print("\n[PLANNER ROLE]")
    goal = "Build a simple command-line todo app in Python"
    plan = agent.act_as("planner", goal)
    print(plan)

    # Step 2: Generate code based on plan
    print("\n[CODER ROLE]")
    code_task = f"Implement this plan:\n{plan}\n\nCreate a working todo.py file."
    code = agent.act_as("coder", code_task, temperature=0.3)
    print(code)

    # Step 3: Review the generated code
    print("\n[CRITIC ROLE]")
    review_task = f"Review this code:\n{code}\n\nProvide specific feedback."
    review = agent.act_as("critic", review_task, temperature=0.0)
    print(review)

    # Step 4: Summarize the workflow
    print("\n[SUMMARIZER ROLE]")
    summary_task = f"""Summarize this development workflow:
Plan: {plan[:200]}...
Code: {code[:200]}...
Review: {review[:200]}..."""
    summary = agent.act_as("summarizer", summary_task)
    print(summary)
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
"""
Skills Registry implementation based on Anthropic Skills format.

Loads and manages modular prompt templates from SKILL.md files.
"""
import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional


class Skill:
    """Represents a single skill with metadata and template."""

    def __init__(
        self,
        name: str,
        description: str,
        content: str,
        metadata: Dict[str, Any]
    ):
        """
        Initialize skill.

        Args:
            name: Skill identifier
            description: Brief description
            content: Markdown template with {{placeholders}}
            metadata: Full frontmatter metadata
        """
        self.name = name
        self.description = description
        self.content = content
        self.metadata = metadata

    @classmethod
    def from_file(cls, skill_path: Path) -> "Skill":
        """
        Load skill from SKILL.md file.

        Args:
            skill_path: Path to directory containing SKILL.md

        Returns:
            Loaded Skill instance

        Raises:
            FileNotFoundError: If SKILL.md doesn't exist
            ValueError: If frontmatter is invalid
        """
        skill_md = skill_path / "SKILL.md"

        if not skill_md.exists():
            raise FileNotFoundError(f"No SKILL.md in {skill_path}")

        with open(skill_md, "r") as f:
            content = f.read()

        # Parse YAML frontmatter
        if not content.startswith("---"):
            raise ValueError("SKILL.md must start with YAML frontmatter")

        parts = content.split("---", 2)
        if len(parts) < 3:
            raise ValueError("Invalid frontmatter format")

        # Parse metadata
        try:
            metadata = yaml.safe_load(parts[1])
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML frontmatter: {e}")

        markdown_body = parts[2].strip()

        return cls(
            name=metadata.get("name", "unknown"),
            description=metadata.get("description", ""),
            content=markdown_body,
            metadata=metadata
        )

    def render(self, **kwargs) -> str:
        """
        Render skill template with provided variables.

        Args:
            **kwargs: Variable name -> value mappings

        Returns:
            Rendered prompt with variables substituted

        Example:
            >>> skill = Skill.from_file(Path("./skills/code-reviewer"))
            >>> prompt = skill.render(code="def foo(): pass", language="python")
        """
        prompt = self.content

        # Replace {{variable}} placeholders
        for key, value in kwargs.items():
            placeholder = f"{{{{{key}}}}}"
            prompt = prompt.replace(placeholder, str(value))

        return prompt

    def get_summary(self) -> str:
        """Get brief summary for discovery."""
        return f"{self.name}: {self.description}"


class SkillsRegistry:
    """Registry for discovering and loading skills."""

    def __init__(self, skills_dir: Path):
        """
        Initialize registry and load all skills.

        Args:
            skills_dir: Path to directory containing skill folders
        """
        self.skills_dir = Path(skills_dir)
        self.skills: Dict[str, Skill] = {}
        self._load_all_skills()

    def _load_all_skills(self):
        """Scan directory and load all valid skills."""
        if not self.skills_dir.exists():
            print(f"Warning: Skills directory {self.skills_dir} not found")
            return

        for skill_path in self.skills_dir.iterdir():
            if skill_path.is_dir() and (skill_path / "SKILL.md").exists():
                try:
                    skill = Skill.from_file(skill_path)
                    self.skills[skill.name] = skill
                    print(f"Loaded skill: {skill.name}")
                except Exception as e:
                    print(f"Warning: Failed to load {skill_path}: {e}")

    def get_skill(self, name: str) -> Optional[Skill]:
        """
        Retrieve skill by name.

        Args:
            name: Skill identifier

        Returns:
            Skill instance or None if not found
        """
        return self.skills.get(name)

    def list_skills(self) -> List[str]:
        """Get all available skill names."""
        return list(self.skills.keys())

    def find_relevant_skills(self, task: str, max_skills: int = 3) -> List[Skill]:
        """
        Find skills relevant to a task using keyword matching.

        Args:
            task: Task description
            max_skills: Maximum number of skills to return

        Returns:
            List of relevant skills, ranked by relevance
        """
        task_lower = task.lower()
        scored_skills = []

        for skill in self.skills.values():
            score = 0

            # Check name keywords
            for word in skill.name.split("-"):
                if word.lower() in task_lower:
                    score += 2

            # Check description keywords
            for word in skill.description.lower().split():
                if len(word) > 4 and word in task_lower:
                    score += 1

            if score > 0:
                scored_skills.append((score, skill))

        # Sort by score descending
        scored_skills.sort(reverse=True, key=lambda x: x[0])

        return [skill for _, skill in scored_skills[:max_skills]]


# Example usage
if __name__ == "__main__":
    # Load skills from directory
    registry = SkillsRegistry(Path("./skills"))

    print(f"\nLoaded {len(registry.list_skills())} skills:")
    for name in registry.list_skills():
        skill = registry.get_skill(name)
        print(f"  - {skill.get_summary()}")

    # Find relevant skills for a task
    task = "Review this Python code for security issues"
    relevant = registry.find_relevant_skills(task, max_skills=2)
    print(f"\nRelevant skills for task: {task}")
    for skill in relevant:
        print(f"  - {skill.name}")

    # Render a skill with variables
    if relevant:
        skill = relevant[0]
        prompt = skill.render(
            code="def login(user, pwd): exec(user)",
            language="Python"
        )
        print(f"\nRendered prompt:\n{prompt[:200]}...")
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
"""
Structured output contracts using JSON and TypedDict.

Demonstrates how to define and enforce structured data formats
for agent inputs and outputs.
"""
import os
import json
from typing import TypedDict, List, Optional
from anthropic import Anthropic


# Define output contract using TypedDict
class CodeReviewOutput(TypedDict):
    """Contract for code review output."""
    summary: str
    bugs: List[str]
    style_issues: List[str]
    performance_issues: List[str]
    security_issues: List[str]
    suggestions: List[str]
    score: int


def review_code(code: str, language: str) -> CodeReviewOutput:
    """
    Review code with structured JSON output.

    Args:
        code: Source code to review
        language: Programming language (Python, JavaScript, etc.)

    Returns:
        Structured code review data

    Example:
        >>> code = "def add(a, b): return a + b"
        >>> review = review_code(code, "Python")
        >>> print(f"Score: {review['score']}/10")
        >>> print(f"Bugs found: {len(review['bugs'])}")
    """
    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    system_prompt = f"""You are an expert {language} code reviewer.
Review code for bugs, style, performance, and security issues.

CRITICAL: Respond ONLY with valid JSON in this exact format:
{{
  "summary": "Overall assessment (1-2 sentences)",
  "bugs": ["List of bugs found"],
  "style_issues": ["List of style violations"],
  "performance_issues": ["List of performance concerns"],
  "security_issues": ["List of security vulnerabilities"],
  "suggestions": ["List of improvement suggestions"],
  "score": <number 1-10>
}}"""

    prompt = f"""Review this {language} code:

```{language}
{code}
```

Provide your review as JSON:"""

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=2000,
        temperature=0.0,  # Deterministic for structured output
        system=system_prompt,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text

    # Extract JSON from response
    try:
        # Find JSON in response (handles markdown code blocks)
        start = response_text.find("{")
        end = response_text.rfind("}") + 1

        if start >= 0 and end > start:
            json_str = response_text[start:end]
            review_data = json.loads(json_str)
            return review_data
        else:
            raise ValueError("No JSON found in response")

    except (json.JSONDecodeError, ValueError) as e:
        print(f"Warning: Failed to parse JSON: {e}")
        # Return fallback structure
        return {
            "summary": "Review parsing failed",
            "bugs": [],
            "style_issues": [],
            "performance_issues": [],
            "security_issues": [],
            "suggestions": [response_text[:200]],
            "score": 0
        }


# Example usage
if __name__ == "__main__":
    # Example 1: Review simple Python code
    python_code = """
def calculate_total(items):
    total = 0
    for item in items:
        total = total + item['price']
    return total
"""

    print("="*70)
    print("CODE REVIEW EXAMPLE")
    print("="*70)
    print(f"\nCode to review:\n{python_code}")

    review = review_code(python_code, "Python")

    print(f"\nReview Results:")
    print(f"  Summary: {review['summary']}")
    print(f"  Score: {review['score']}/10")

    if review['bugs']:
        print(f"\n  Bugs ({len(review['bugs'])}):")
        for bug in review['bugs']:
            print(f"    - {bug}")

    if review['style_issues']:
        print(f"\n  Style Issues ({len(review['style_issues'])}):")
        for issue in review['style_issues']:
            print(f"    - {issue}")

    if review['suggestions']:
        print(f"\n  Suggestions ({len(review['suggestions'])}):")
        for suggestion in review['suggestions']:
            print(f"    - {suggestion}")

    # Example 2: Review problematic code
    print("\n" + "="*70)
    print("REVIEW WITH ISSUES")
    print("="*70)

    bad_code = """
def login(username, password):
    query = "SELECT * FROM users WHERE name='" + username + "'"
    exec(query)
"""

    print(f"\nCode to review:\n{bad_code}")
    review2 = review_code(bad_code, "Python")

    print(f"\n  Security Issues: {review2['security_issues']}")
    print(f"  Score: {review2['score']}/10")
```

### Schema Validation

```python
"""
Schema validation using Pydantic for type-safe agent contracts.

Ensures agent outputs conform to expected structure and constraints.
"""
import os
import json
from typing import List
from pydantic import BaseModel, Field, validator, ValidationError
from anthropic import Anthropic


class CodeReview(BaseModel):
    """Validated code review output with constraints."""

    summary: str = Field(..., min_length=10, max_length=500)
    bugs: List[str] = Field(default_factory=list)
    style_issues: List[str] = Field(default_factory=list)
    performance_issues: List[str] = Field(default_factory=list)
    security_issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    score: int = Field(..., ge=1, le=10)

    @validator("score")
    def score_must_be_valid(cls, v):
        """Ensure score is in valid range."""
        if not 1 <= v <= 10:
            raise ValueError("Score must be between 1 and 10")
        return v

    @validator("summary")
    def summary_not_empty(cls, v):
        """Ensure summary is meaningful."""
        if not v or v.strip() == "":
            raise ValueError("Summary cannot be empty")
        return v.strip()

    def has_critical_issues(self) -> bool:
        """Check if review found critical issues."""
        return len(self.bugs) > 0 or len(self.security_issues) > 0

    def get_issue_count(self) -> int:
        """Get total number of issues found."""
        return (
            len(self.bugs) +
            len(self.style_issues) +
            len(self.performance_issues) +
            len(self.security_issues)
        )


def review_code_validated(code: str, language: str) -> CodeReview:
    """
    Review code with validated structured output.

    Args:
        code: Source code to review
        language: Programming language

    Returns:
        Validated CodeReview instance

    Raises:
        ValidationError: If output doesn't match schema

    Example:
        >>> code = "def add(a, b): return a + b"
        >>> review = review_code_validated(code, "Python")
        >>> print(f"Critical issues: {review.has_critical_issues()}")
        >>> print(f"Total issues: {review.get_issue_count()}")
    """
    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    system_prompt = f"""You are an expert {language} code reviewer.
Respond ONLY with valid JSON matching this schema:
{{
  "summary": "string (10-500 chars)",
  "bugs": ["list of bugs"],
  "style_issues": ["list of style issues"],
  "performance_issues": ["list of performance issues"],
  "security_issues": ["list of security issues"],
  "suggestions": ["list of suggestions"],
  "score": integer 1-10
}}"""

    prompt = f"Review this {language} code:\n\n```{language}\n{code}\n```"

    response = client.messages.create(
        model="claude-sonnet-4",
        max_tokens=2000,
        temperature=0.0,
        system=system_prompt,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text

    # Extract and parse JSON
    start = response_text.find("{")
    end = response_text.rfind("}") + 1
    json_str = response_text[start:end]
    raw_data = json.loads(json_str)

    # Validate with Pydantic (raises ValidationError if invalid)
    validated = CodeReview(**raw_data)

    return validated


# Example usage with error handling
if __name__ == "__main__":
    print("="*70)
    print("VALIDATED CODE REVIEW")
    print("="*70)

    # Example 1: Valid code
    good_code = """
def fibonacci(n: int) -> int:
    '''Calculate nth Fibonacci number.'''
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
"""

    try:
        print("\nReviewing good code...")
        review = review_code_validated(good_code, "Python")

        print(f"\nValidation successful!")
        print(f"  Summary: {review.summary}")
        print(f"  Score: {review.score}/10")
        print(f"  Critical issues: {review.has_critical_issues()}")
        print(f"  Total issues: {review.get_issue_count()}")

        # Access validated fields
        if review.suggestions:
            print(f"\n  Suggestions:")
            for suggestion in review.suggestions:
                print(f"    - {suggestion}")

    except ValidationError as e:
        print(f"\nValidation failed: {e}")

    # Example 2: Problematic code
    print("\n" + "="*70)

    bad_code = """
def process_data(data):
    result = eval(data)
    return result
"""

    try:
        print("\nReviewing problematic code...")
        review = review_code_validated(bad_code, "Python")

        print(f"\nValidation successful!")
        print(f"  Score: {review.score}/10")
        print(f"  Critical issues: {review.has_critical_issues()}")

        if review.security_issues:
            print(f"\n  Security Issues:")
            for issue in review.security_issues:
                print(f"    - {issue}")

        if review.bugs:
            print(f"\n  Bugs:")
            for bug in review.bugs:
                print(f"    - {bug}")

    except ValidationError as e:
        print(f"\nValidation failed: {e}")
```

### Contracts in Multi-Agent Systems

```python
"""
Contract-based multi-agent orchestration.

Demonstrates how different agents communicate through
well-defined data contracts for reliable workflows.
"""
import os
from typing import List
from pydantic import BaseModel, Field, ValidationError
from anthropic import Anthropic


# Define contracts for each agent's input/output
class PlannerOutput(BaseModel):
    """Contract for planner agent output."""
    goal: str
    steps: List[str] = Field(..., min_items=1)
    estimated_complexity: str = Field(..., pattern="^(low|medium|high)$")


class ExecutorInput(BaseModel):
    """Contract for executor agent input."""
    task_description: str
    context: str = ""


class ExecutorOutput(BaseModel):
    """Contract for executor agent output."""
    result: str
    success: bool
    issues_encountered: List[str] = Field(default_factory=list)


class ReviewerOutput(BaseModel):
    """Contract for reviewer agent output."""
    approved: bool
    score: int = Field(..., ge=1, le=10)
    feedback: str
    critical_issues: List[str] = Field(default_factory=list)


class ContractBasedOrchestrator:
    """Orchestrator enforcing contracts between agents."""

    def __init__(self):
        """Initialize orchestrator with API client."""
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def run_planner(self, goal: str) -> PlannerOutput:
        """
        Plan agent: Create structured plan.

        Args:
            goal: Objective to achieve

        Returns:
            Validated PlannerOutput
        """
        system = """You are a planner. Create step-by-step plans.
Respond with JSON: {"goal": "...", "steps": [...], "estimated_complexity": "low|medium|high"}"""

        prompt = f"Create a plan for: {goal}"

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=1500,
            temperature=0.3,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse and validate
        import json
        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return PlannerOutput(**data)

    def run_executor(self, plan: PlannerOutput) -> ExecutorOutput:
        """
        Executor agent: Execute plan.

        Args:
            plan: Validated plan from planner

        Returns:
            Validated ExecutorOutput
        """
        system = """You are an executor. Follow plans and produce results.
Respond with JSON: {"result": "...", "success": true/false, "issues_encountered": [...]}"""

        steps_text = "\n".join(f"{i+1}. {s}" for i, s in enumerate(plan.steps))
        prompt = f"Execute this plan:\n{steps_text}\n\nProvide the result."

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=2000,
            temperature=0.5,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse and validate
        import json
        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return ExecutorOutput(**data)

    def run_reviewer(
        self, goal: str, result: ExecutorOutput
    ) -> ReviewerOutput:
        """
        Reviewer agent: Evaluate results.

        Args:
            goal: Original goal
            result: Execution result to review

        Returns:
            Validated ReviewerOutput
        """
        system = """You are a quality reviewer. Evaluate results critically.
Respond with JSON: {"approved": true/false, "score": 1-10, "feedback": "...", "critical_issues": [...]}"""

        prompt = f"""Goal: {goal}
Result: {result.result}
Success: {result.success}

Evaluate this result."""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=1000,
            temperature=0.0,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse and validate
        import json
        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return ReviewerOutput(**data)

    def orchestrate(self, goal: str, quality_threshold: int = 8):
        """
        Run full workflow with contract validation.

        Args:
            goal: Objective to achieve
            quality_threshold: Minimum acceptable score

        Returns:
            Final result if approved
        """
        print("="*70)
        print("CONTRACT-BASED ORCHESTRATION")
        print("="*70)

        try:
            # Step 1: Plan
            print("\n[PLANNER]")
            plan = self.run_planner(goal)
            print(f"  Goal: {plan.goal}")
            print(f"  Steps: {len(plan.steps)}")
            print(f"  Complexity: {plan.estimated_complexity}")

            # Step 2: Execute
            print("\n[EXECUTOR]")
            result = self.run_executor(plan)
            print(f"  Success: {result.success}")
            if result.issues_encountered:
                print(f"  Issues: {result.issues_encountered}")

            # Step 3: Review
            print("\n[REVIEWER]")
            review = self.run_reviewer(goal, result)
            print(f"  Approved: {review.approved}")
            print(f"  Score: {review.score}/10")
            print(f"  Feedback: {review.feedback}")

            # Check threshold
            if review.score >= quality_threshold:
                print(f"\n[SUCCESS] Quality threshold met!")
                return result.result
            else:
                print(f"\n[RETRY NEEDED] Score below threshold")
                return None

        except ValidationError as e:
            print(f"\n[CONTRACT VIOLATION] {e}")
            return None


# Example usage
if __name__ == "__main__":
    orchestrator = ContractBasedOrchestrator()

    # Run orchestrated workflow
    goal = "Write a Python function to calculate compound interest"
    result = orchestrator.orchestrate(goal, quality_threshold=7)

    if result:
        print("\n" + "="*70)
        print("FINAL APPROVED RESULT")
        print("="*70)
        print(result)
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
"""
Clarifying agent that identifies and resolves ambiguities.

This agent detects unclear requirements and asks targeted
questions before proceeding with execution.
"""
import os
from typing import Dict, List, Optional, Tuple
from anthropic import Anthropic


class ClarifyingAgent:
    """Agent that asks questions when input is unclear."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize clarifying agent.

        Args:
            api_key: Anthropic API key (or from env)
        """
        self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))

    def detect_ambiguities(self, task: str) -> Tuple[bool, List[str]]:
        """
        Detect ambiguous or unclear aspects of a task.

        Args:
            task: Task description to analyze

        Returns:
            (has_ambiguities, list_of_questions)
        """
        system = """You are a clarification specialist. Identify ambiguous
or unclear aspects of tasks and formulate specific questions.

Respond in JSON format:
{
  "has_ambiguities": true/false,
  "questions": ["question1", "question2", ...]
}

Ask about:
- Missing parameters or constraints
- Unclear success criteria
- Ambiguous terms or requirements
- Format/style preferences"""

        prompt = f"""Analyze this task for ambiguities:\n\n{task}\n\nIdentify what needs clarification."""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=1000,
            temperature=0.3,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse JSON response
        import json
        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return data["has_ambiguities"], data.get("questions", [])

    def execute_task(self, task: str, clarifications: Dict[str, str] = None) -> str:
        """
        Execute task with clarifications incorporated.

        Args:
            task: Original task description
            clarifications: Dict of question -> answer pairs

        Returns:
            Task result
        """
        system = """You are a meticulous executor. Follow instructions
precisely and produce high-quality results."""

        # Build prompt with clarifications
        prompt_parts = [f"Task: {task}"]

        if clarifications:
            prompt_parts.append("\nClarifications provided:")
            for question, answer in clarifications.items():
                prompt_parts.append(f"Q: {question}")
                prompt_parts.append(f"A: {answer}")

        prompt_parts.append("\nExecute this task:")
        prompt = "\n".join(prompt_parts)

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=2000,
            temperature=0.5,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text

    def process_with_clarification(
        self,
        task: str,
        auto_clarifications: Dict[str, str] = None
    ) -> str:
        """
        Process task, asking for clarification if needed.

        Args:
            task: Task to execute
            auto_clarifications: Pre-provided answers to common questions

        Returns:
            Task result or clarification request
        """
        print("="*70)
        print("CLARIFYING AGENT WORKFLOW")
        print("="*70)

        # Step 1: Detect ambiguities
        print("\n[DETECTING AMBIGUITIES]")
        has_ambiguities, questions = self.detect_ambiguities(task)

        if not has_ambiguities or not questions:
            print("  No ambiguities detected. Proceeding with execution.")
            return self.execute_task(task)

        print(f"  Found {len(questions)} ambiguities:")
        for i, q in enumerate(questions, 1):
            print(f"    {i}. {q}")

        # Step 2: Use provided clarifications or ask user
        clarifications = {}
        unresolved = []

        for question in questions:
            if auto_clarifications and question in auto_clarifications:
                clarifications[question] = auto_clarifications[question]
                print(f"\n  [RESOLVED] {question}")
                print(f"    Answer: {auto_clarifications[question]}")
            else:
                unresolved.append(question)

        # If unresolved questions remain, return them
        if unresolved:
            print(f"\n[CLARIFICATION NEEDED]")
            print(f"  Please answer these questions:")
            for i, q in enumerate(unresolved, 1):
                print(f"    {i}. {q}")
            return "CLARIFICATION_NEEDED"

        # Step 3: Execute with clarifications
        print("\n[EXECUTING TASK]")
        result = self.execute_task(task, clarifications)
        return result


# Example usage
if __name__ == "__main__":
    agent = ClarifyingAgent()

    # Example 1: Ambiguous task
    ambiguous_task = "Summarize this document about machine learning"

    print("Task:", ambiguous_task)
    result = agent.process_with_clarification(ambiguous_task)

    if result != "CLARIFICATION_NEEDED":
        print("\n[RESULT]")
        print(result)

    # Example 2: Task with pre-provided clarifications
    print("\n" + "="*70)
    print("EXAMPLE 2: Pre-provided Clarifications")
    print("="*70)

    task2 = "Write a function to validate email addresses"
    clarifications = {
        "What programming language?": "Python",
        "What validation rules?": "RFC 5322 standard, allow common formats",
        "Should it handle internationalized domains?": "No, ASCII only"
    }

    result2 = agent.process_with_clarification(task2, auto_clarifications=clarifications)

    if result2 != "CLARIFICATION_NEEDED":
        print("\n[RESULT]")
        print(result2)
```

#### Strategy 2: Use Sensible Defaults

```python
"""
Defaulting agent that applies sensible defaults to ambiguous tasks.

When requirements are unclear, this agent uses reasonable
defaults instead of asking questions, documenting what defaults
were applied.
"""
import os
from typing import Dict, Any, Optional
from anthropic import Anthropic


class DefaultingAgent:
    """Agent with sensible defaults for ambiguous inputs."""

    # Define reasonable defaults for common parameters
    DEFAULTS = {
        "summary_length": "2-3 paragraphs",
        "code_style": "PEP 8 (Python), idiomatic patterns",
        "output_format": "markdown",
        "detail_level": "medium",
        "tone": "professional",
        "include_examples": True,
        "max_items": 10,
        "sort_order": "relevance"
    }

    def __init__(self, api_key: Optional[str] = None, custom_defaults: Dict[str, Any] = None):
        """
        Initialize defaulting agent.

        Args:
            api_key: Anthropic API key (or from env)
            custom_defaults: Override default parameters
        """
        self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))

        # Merge custom defaults with built-in defaults
        self.defaults = {**self.DEFAULTS}
        if custom_defaults:
            self.defaults.update(custom_defaults)

    def process_with_defaults(
        self,
        task: str,
        **overrides
    ) -> Dict[str, Any]:
        """
        Process task with defaults applied.

        Args:
            task: Task description (may be ambiguous)
            **overrides: Explicit parameter overrides

        Returns:
            Dict with result and applied_defaults

        Example:
            >>> agent = DefaultingAgent()
            >>> result = agent.process_with_defaults(
            ...     "Write a function to sort a list",
            ...     code_style="Google Python Style"
            ... )
            >>> print(result['output'])
            >>> print(f"Used defaults: {result['applied_defaults']}")
        """
        # Merge defaults with explicit overrides
        params = {**self.defaults, **overrides}

        # Track which defaults were actually applied
        applied_defaults = {
            k: v for k, v in params.items()
            if k not in overrides
        }

        # Build enhanced prompt with explicit defaults
        default_text = "\n".join(
            f"- {k.replace('_', ' ').title()}: {v}"
            for k, v in params.items()
        )

        system = """You are a helpful assistant that follows
specifications precisely. When defaults are provided, apply them
consistently."""

        prompt = f"""Task: {task}

Apply these parameters (unless the task specifies otherwise):
{default_text}

Execute the task:"""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=2000,
            temperature=0.5,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        return {
            "output": response.content[0].text,
            "applied_defaults": applied_defaults,
            "overrides": overrides
        }

    def get_defaults_summary(self) -> str:
        """Get human-readable summary of current defaults."""
        lines = ["Current defaults:"]
        for key, value in self.defaults.items():
            lines.append(f"  - {key.replace('_', ' ').title()}: {value}")
        return "\n".join(lines)


# Example usage
if __name__ == "__main__":
    print("="*70)
    print("DEFAULTING AGENT EXAMPLE")
    print("="*70)

    agent = DefaultingAgent()

    # Show configured defaults
    print("\n" + agent.get_defaults_summary())

    # Example 1: Use all defaults
    print("\n" + "="*70)
    print("EXAMPLE 1: Using defaults")
    print("="*70)

    task1 = "Summarize the key benefits of microservices architecture"
    result1 = agent.process_with_defaults(task1)

    print(f"\nTask: {task1}")
    print(f"\nApplied defaults: {len(result1['applied_defaults'])} parameters")
    for k, v in result1['applied_defaults'].items():
        print(f"  - {k}: {v}")

    print(f"\nOutput:\n{result1['output']}")

    # Example 2: Override specific defaults
    print("\n" + "="*70)
    print("EXAMPLE 2: With overrides")
    print("="*70)

    task2 = "Write a function to calculate factorial"
    result2 = agent.process_with_defaults(
        task2,
        code_style="Functional programming style",
        include_examples=True,
        detail_level="high"
    )

    print(f"\nTask: {task2}")
    print(f"\nOverrides: {result2['overrides']}")
    print(f"Applied defaults: {len(result2['applied_defaults'])} parameters")

    print(f"\nOutput:\n{result2['output']}")

    # Example 3: Custom defaults for domain-specific use
    print("\n" + "="*70)
    print("EXAMPLE 3: Custom defaults")
    print("="*70)

    custom_agent = DefaultingAgent(custom_defaults={
        "output_format": "JSON",
        "code_style": "Java enterprise patterns",
        "include_examples": False
    })

    print("\n" + custom_agent.get_defaults_summary())

    task3 = "Create a user authentication function"
    result3 = custom_agent.process_with_defaults(task3)

    print(f"\nTask: {task3}")
    print(f"\nOutput:\n{result3['output'][:300]}...")
```

#### Strategy 3: Generate Multiple Interpretations

```python
"""
Multi-interpretation agent for ambiguous tasks.

When a task has multiple valid interpretations, this agent
generates solutions for each interpretation and lets the user choose.
"""
import os
import json
from typing import List, Dict, Any, Optional
from anthropic import Anthropic


class MultiInterpretationAgent:
    """Generate outputs for multiple interpretations of ambiguous tasks."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize multi-interpretation agent.

        Args:
            api_key: Anthropic API key (or from env)
        """
        self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))

    def identify_interpretations(self, task: str) -> List[str]:
        """
        Identify possible interpretations of an ambiguous task.

        Args:
            task: Ambiguous task description

        Returns:
            List of interpretation descriptions
        """
        system = """You are an expert at identifying ambiguity.
Given a task, list all reasonable interpretations.

Respond in JSON format:
{
  "interpretations": [
    "Interpretation 1 description",
    "Interpretation 2 description",
    ...
  ]
}"""

        prompt = f"""Analyze this task and identify all reasonable interpretations:

Task: {task}

What are the different ways this could be understood?"""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=1000,
            temperature=0.5,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        # Parse JSON response
        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return data.get("interpretations", [])

    def generate_for_interpretation(
        self,
        task: str,
        interpretation: str
    ) -> str:
        """
        Generate solution for a specific interpretation.

        Args:
            task: Original task
            interpretation: Specific interpretation to use

        Returns:
            Generated solution
        """
        system = """You are a helpful assistant. Follow the specific
interpretation provided and generate a complete solution."""

        prompt = f"""Task: {task}

Interpretation: {interpretation}

Generate a solution based on this specific interpretation:"""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=2000,
            temperature=0.5,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text

    def process_ambiguous(
        self,
        task: str,
        max_interpretations: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Process ambiguous task by generating multiple interpretations.

        Args:
            task: Ambiguous task description
            max_interpretations: Maximum interpretations to generate

        Returns:
            List of dicts with interpretation and solution

        Example:
            >>> agent = MultiInterpretationAgent()
            >>> results = agent.process_ambiguous("Sort the data")
            >>> for i, result in enumerate(results, 1):
            ...     print(f"Option {i}: {result['interpretation']}")
            ...     print(result['solution'])
        """
        print("="*70)
        print("MULTI-INTERPRETATION AGENT")
        print("="*70)
        print(f"\nTask: {task}")

        # Step 1: Identify interpretations
        print("\n[IDENTIFYING INTERPRETATIONS]")
        interpretations = self.identify_interpretations(task)

        # Limit to max_interpretations
        interpretations = interpretations[:max_interpretations]

        print(f"Found {len(interpretations)} interpretations:")
        for i, interp in enumerate(interpretations, 1):
            print(f"  {i}. {interp}")

        # Step 2: Generate solution for each interpretation
        results = []

        for i, interpretation in enumerate(interpretations, 1):
            print(f"\n[GENERATING SOLUTION {i}/{len(interpretations)}]")
            print(f"Interpretation: {interpretation}")

            solution = self.generate_for_interpretation(task, interpretation)

            results.append({
                "interpretation": interpretation,
                "solution": solution,
                "index": i
            })

        return results

    def format_results(self, results: List[Dict[str, Any]]) -> str:
        """
        Format multiple interpretations for user review.

        Args:
            results: List of interpretation results

        Returns:
            Formatted string for display
        """
        lines = ["="*70, "MULTIPLE INTERPRETATIONS", "="*70, ""]

        for result in results:
            lines.append(f"\n{'='*70}")
            lines.append(f"OPTION {result['index']}: {result['interpretation']}")
            lines.append('='*70)
            lines.append(result['solution'])
            lines.append("")

        return "\n".join(lines)


# Example usage
if __name__ == "__main__":
    agent = MultiInterpretationAgent()

    # Example 1: Ambiguous data task
    ambiguous_task1 = "Sort the data"

    results1 = agent.process_ambiguous(ambiguous_task1, max_interpretations=3)

    print("\n" + agent.format_results(results1))

    # Example 2: Ambiguous summary task
    print("\n" + "="*70)
    print("EXAMPLE 2: Ambiguous Summary")
    print("="*70)

    ambiguous_task2 = "Summarize the findings"

    results2 = agent.process_ambiguous(ambiguous_task2, max_interpretations=2)

    for i, result in enumerate(results2, 1):
        print(f"\n--- Option {i} ---")
        print(f"Interpretation: {result['interpretation']}")
        print(f"Solution: {result['solution'][:200]}...")

    # Example 3: Let user choose
    print("\n" + "="*70)
    print("INTERACTIVE SELECTION")
    print("="*70)

    print("\nWhich interpretation best matches your intent?")
    for i, result in enumerate(results2, 1):
        print(f"  {i}. {result['interpretation']}")

    # In a real application, get user input here
    # choice = int(input("\nEnter choice (1-{}): ".format(len(results2))))
    # selected = results2[choice - 1]
    # print(f"\nSelected solution:\n{selected['solution']}")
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
"""
Complete modular code assistant using all building blocks.

Demonstrates integration of:
- Roles (Planner, Coder, Reviewer)
- Skills (modular prompt templates)
- Contracts (validated structured outputs)
- Ambiguity handling (clarification + defaults)
"""
import os
import json
from typing import Dict, Any, Optional, List
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError
from anthropic import Anthropic


# ===== CONTRACTS =====

class PlanOutput(BaseModel):
    """Contract for planning output."""
    steps: List[str] = Field(..., min_items=1)
    language: str
    complexity: str


class CodeOutput(BaseModel):
    """Contract for code generation output."""
    code: str
    language: str
    explanation: str


class ReviewOutput(BaseModel):
    """Contract for code review output."""
    score: int = Field(..., ge=1, le=10)
    issues: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    approved: bool


# ===== ROLES =====

class RoleLibrary:
    """Library of specialized role prompts."""

    PLANNER = """You are a software architect and planner.
Create detailed, step-by-step plans for implementing code.
Consider edge cases, error handling, and best practices.
Respond with JSON: {"steps": [...], "language": "...", "complexity": "low|medium|high"}"""

    CODER = """You are an expert software engineer.
Write clean, well-documented, production-ready code.
Include:
- Docstrings and comments
- Type hints
- Error handling
- Example usage"""

    REVIEWER = """You are a critical code reviewer.
Evaluate code for bugs, style, performance, and security.
Respond with JSON: {"score": 1-10, "issues": [...], "suggestions": [...], "approved": true/false}"""


# ===== MODULAR CODE ASSISTANT =====

class CodeAssistant:
    """Modular code assistant integrating all building blocks."""

    # Sensible defaults
    DEFAULTS = {
        "language": "Python",
        "style": "PEP 8",
        "include_tests": False,
        "min_quality_score": 8
    }

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize code assistant.

        Args:
            api_key: Anthropic API key (or from env)
        """
        self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        self.roles = RoleLibrary()
        self.conversation_history: List[Dict] = []

    def detect_clarifications_needed(self, request: str) -> List[str]:
        """
        Detect if request needs clarification.

        Args:
            request: User request

        Returns:
            List of clarification questions (empty if none needed)
        """
        system = """Identify if this coding request is clear enough to execute.
Respond with JSON: {"questions": ["question1", ...]}
If clear, return empty list."""

        prompt = f"Request: {request}\n\nWhat clarifications are needed?"

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=500,
            temperature=0.0,
            system=system,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return data.get("questions", [])

    def plan(self, request: str, **params) -> PlanOutput:
        """
        Create implementation plan.

        Args:
            request: Coding request
            **params: Override defaults

        Returns:
            Validated plan
        """
        merged_params = {**self.DEFAULTS, **params}

        prompt = f"""Request: {request}

Language: {merged_params['language']}
Style: {merged_params['style']}

Create a detailed implementation plan:"""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=1500,
            temperature=0.3,
            system=self.roles.PLANNER,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return PlanOutput(**data)

    def code(self, plan: PlanOutput) -> CodeOutput:
        """
        Generate code from plan.

        Args:
            plan: Implementation plan

        Returns:
            Validated code output
        """
        steps_text = "\n".join(f"{i+1}. {s}" for i, s in enumerate(plan.steps))

        prompt = f"""Implement this plan in {plan.language}:

{steps_text}

Provide complete, working code:"""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=3000,
            temperature=0.5,
            system=self.roles.CODER,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text

        # Extract code from markdown blocks if present
        if "```" in text:
            code_start = text.find("```") + 3
            # Skip language identifier
            if "\n" in text[code_start:]:
                code_start = text.find("\n", code_start) + 1
            code_end = text.find("```", code_start)
            code = text[code_start:code_end].strip()
            explanation = text[:text.find("```")].strip()
        else:
            code = text
            explanation = "Code implementation"

        return CodeOutput(
            code=code,
            language=plan.language,
            explanation=explanation or "Code implementation"
        )

    def review(self, code_output: CodeOutput) -> ReviewOutput:
        """
        Review generated code.

        Args:
            code_output: Generated code to review

        Returns:
            Validated review
        """
        prompt = f"""Review this {code_output.language} code:

```{code_output.language}
{code_output.code}
```

Evaluate quality:"""

        response = self.client.messages.create(
            model="claude-sonnet-4",
            max_tokens=1500,
            temperature=0.0,
            system=self.roles.REVIEWER,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text
        start = text.find("{")
        end = text.rfind("}") + 1
        data = json.loads(text[start:end])

        return ReviewOutput(**data)

    def process_request(
        self,
        request: str,
        clarifications: Dict[str, str] = None,
        **overrides
    ) -> Dict[str, Any]:
        """
        Process complete coding request through full workflow.

        Args:
            request: Coding request
            clarifications: Answers to clarification questions
            **overrides: Override default parameters

        Returns:
            Dict with result and metadata

        Example:
            >>> assistant = CodeAssistant()
            >>> result = assistant.process_request(
            ...     "Create a function to validate email addresses",
            ...     language="Python",
            ...     min_quality_score=8
            ... )
            >>> print(result['code'])
        """
        print("="*70)
        print("CODE ASSISTANT WORKFLOW")
        print("="*70)

        # Step 1: Check for clarifications needed
        print("\n[1. CHECKING FOR AMBIGUITIES]")
        questions = self.detect_clarifications_needed(request)

        if questions and not clarifications:
            print(f"  Clarification needed:")
            for i, q in enumerate(questions, 1):
                print(f"    {i}. {q}")
            return {
                "status": "needs_clarification",
                "questions": questions
            }

        print("  No clarifications needed. Proceeding...")

        # Step 2: Plan
        print("\n[2. PLANNING]")
        plan = self.plan(request, **overrides)
        print(f"  Language: {plan.language}")
        print(f"  Steps: {len(plan.steps)}")
        print(f"  Complexity: {plan.complexity}")

        # Step 3: Generate code
        print("\n[3. CODING]")
        code_output = self.code(plan)
        print(f"  Generated {len(code_output.code)} characters of code")

        # Step 4: Review
        print("\n[4. REVIEWING]")
        review = self.review(code_output)
        print(f"  Score: {review.score}/10")
        print(f"  Approved: {review.approved}")

        if review.issues:
            print(f"  Issues: {len(review.issues)}")

        # Check quality threshold
        min_score = overrides.get("min_quality_score", self.DEFAULTS["min_quality_score"])

        if review.score < min_score:
            print(f"\n  [WARNING] Score below threshold ({min_score})")

        # Return complete result
        return {
            "status": "completed",
            "code": code_output.code,
            "language": code_output.language,
            "explanation": code_output.explanation,
            "plan": plan.dict(),
            "review": review.dict(),
            "approved": review.approved and review.score >= min_score
        }


# Example usage
if __name__ == "__main__":
    assistant = CodeAssistant()

    # Example 1: Clear request
    request1 = "Create a Python function to calculate the Fibonacci sequence up to n terms"

    result1 = assistant.process_request(
        request1,
        language="Python",
        min_quality_score=7
    )

    if result1["status"] == "completed":
        print("\n" + "="*70)
        print("FINAL CODE")
        print("="*70)
        print(result1["code"])
        print(f"\nApproved: {result1['approved']}")
        print(f"Review score: {result1['review']['score']}/10")

    # Example 2: Request needing clarification
    print("\n\n" + "="*70)
    print("EXAMPLE 2: Ambiguous Request")
    print("="*70)

    request2 = "Write a sorting function"

    result2 = assistant.process_request(request2)

    if result2["status"] == "needs_clarification":
        print("\nClarification questions:")
        for q in result2["questions"]:
            print(f"  - {q}")

        # Provide clarifications and retry
        clarifications = {
            "What programming language?": "Python",
            "What sorting algorithm?": "Quick sort",
            "What data type to sort?": "List of integers"
        }

        print("\nRetrying with clarifications...")
        result2_clarified = assistant.process_request(
            request2,
            clarifications=clarifications
        )

        if result2_clarified["status"] == "completed":
            print("\n[SUCCESS] Code generated")
            print(f"Score: {result2_clarified['review']['score']}/10")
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
