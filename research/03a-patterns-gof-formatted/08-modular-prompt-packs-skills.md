# Modular Prompt Packs (Skills) Pattern

## Pattern Name and Classification

**Name:** Modular Prompt Packs (Skills)
**Classification:** Modularity and Composition Pattern
**Category:** Structural Pattern

---

## Intent

Enable reusable, composable, and portable agent capabilities through self-contained folders of instructions, examples, and resources that can be dynamically loaded and combined, allowing agents to specialize on-demand without retraining while maintaining consistency across platforms.

---

## Also Known As

- Skills Pattern
- Prompt Modules
- Capability Packs
- Agent Skills
- Dynamic Expertise Loading

---

## Motivation

### Problem Scenario

You're building an AI assistant that needs to handle diverse tasks:
- Excel spreadsheet manipulation
- PowerPoint generation
- Code review
- Brand guideline enforcement
- Customer support responses

**Traditional approaches fail:**

1. **Monolithic Prompts:**
```
System: You are an assistant that can do Excel, PowerPoint,
code review, brand guidelines, and customer support...
[10,000 token mega-prompt that's hard to maintain]
```
- Unwieldy
- Hard to update
- Cannot be shared
- All or nothing loading

2. **Separate Agents:**
```
excel_agent = Agent(excel_instructions)
ppt_agent = Agent(ppt_instructions)
code_agent = Agent(code_instructions)
...
```
- Duplication across projects
- No portability
- Hard to compose
- Reinventing the wheel

### Solution

Package capabilities as modular skills:

```
/skills/
├── excel-manipulation/
│   ├── SKILL.md          # Instructions, examples
│   ├── formulas.json     # Reference data
│   └── examples/
│       └── sample.xlsx
├── powerpoint-generation/
│   ├── SKILL.md
│   └── templates/
├── code-review/
│   ├── SKILL.md
│   └── checklist.md
└── brand-guidelines/
    ├── SKILL.md
    ├── style-guide.pdf
    └── examples.md
```

**Benefits:**
- **Composable:** Load excel + brand-guidelines together
- **Portable:** Same skill works across Claude.ai, Claude Code, API
- **Efficient:** Progressive disclosure (only load when needed)
- **Maintainable:** Update skill file, changes propagate everywhere
- **Shareable:** Distribute skills across teams/projects

---

## Applicability

Use Modular Prompt Packs when:

- **Multiple specialized capabilities needed:** Agent must handle diverse tasks
- **Want reusability:** Same expertise across projects
- **Team collaboration:** Share capabilities across developers
- **Dynamic loading beneficial:** Only load what's needed
- **Portable solutions:** Same code across platforms/contexts
- **Maintainability important:** Centralize expertise management
- **Combination valuable:** Skills stack together

Do NOT use when:
- **Single, simple task:** Overhead not justified
- **Highly contextual:** Cannot be generalized
- **Tightly coupled:** Skills cannot be separated
- **Extremely dynamic:** Requirements change too fast to package

---

## Structure

### Skill Package Architecture

```
skill-name/
├── SKILL.md              # Required: Core definition
│   ├── YAML Frontmatter  # Metadata
│   │   ├── name          # Unique identifier
│   │   └── description   # What skill does
│   └── Markdown Body     # Instructions, examples
├── resources/            # Optional: Supporting files
│   ├── data.json
│   ├── reference.pdf
│   └── templates/
├── examples/             # Optional: Demonstration files
│   └── sample-output.xlsx
└── scripts/              # Optional: Executable code
    └── helper.py
```

### SKILL.md Format

```markdown
---
name: skill-identifier
description: Clear explanation of what this skill enables
---

# Skill Name

## What This Skill Does
[Clear description]

## When to Use
[Situations where skill applies]

## Instructions
[Step-by-step guidance for agent]

## Examples
[Concrete demonstrations]

## Important Notes
[Edge cases, limitations, tips]
```

### System Integration

```
┌─────────────────────────────────────┐
│     Agent / LLM System              │
├─────────────────────────────────────┤
│  Core Capabilities                  │
│  + Dynamically Loaded Skills        │
└──────────────┬──────────────────────┘
               │
               │ (skill discovery)
               ↓
┌──────────────────────────────────────┐
│      Skills Registry                 │
│  ┌────────┐ ┌────────┐ ┌────────┐   │
│  │Excel   │ │ PPT    │ │Code    │   │
│  │Skill   │ │Skill   │ │Review  │   │
│  └────────┘ └────────┘ └────────┘   │
│       │          │          │        │
│       └──────────┼──────────┘        │
│                  │                   │
│     [Only load relevant skills]     │
│     [Progressive disclosure]        │
└──────────────────────────────────────┘
```

---

## Participants

### 1. Skill Definition (SKILL.md)
**Responsibilities:**
- Define capability name and description
- Provide clear instructions for agent
- Include examples and demonstrations
- Specify when skill should be used
- Document limitations and edge cases

### 2. Resource Files (Optional)
**Responsibilities:**
- Provide reference data (JSON, CSV, etc.)
- Store templates
- Include example outputs
- Supply helper scripts

### 3. Skills Registry
**Responsibilities:**
- Index available skills
- Enable skill discovery
- Manage skill metadata
- Handle skill loading

### 4. Skill Loader
**Responsibilities:**
- Read SKILL.md files
- Parse YAML frontmatter
- Load resources as needed
- Inject into agent context

### 5. Agent/LLM
**Responsibilities:**
- Discover relevant skills for task
- Load appropriate skills
- Apply skill instructions
- Use skill resources
- Compose multiple skills

---

## Collaborations

### Skill Loading Sequence

1. **User** submits task to **Agent**
2. **Agent** scans available **Skills Registry**
3. **Agent** identifies relevant skills (based on description matching)
4. **Skill Loader** reads SKILL.md for each relevant skill
5. **Skill Loader** injects instructions into **Agent** context
6. **Agent** applies skill guidance to task
7. **Agent** may access skill resources if needed
8. **Agent** returns result using skill expertise

### Progressive Disclosure

```
Task: "Create Excel report"
  ↓
Scan Skills:
  - excel-manipulation: ✓ relevant
  - powerpoint-generation: ✗ not relevant
  - brand-guidelines: ✓ relevant (for formatting)
  ↓
Load Summaries (few tokens each):
  - excel-manipulation: "Handles Excel operations"
  - brand-guidelines: "Enforces company branding"
  ↓
User confirms need for Excel
  ↓
Load Full excel-manipulation skill:
  - Instructions (500 tokens)
  - Examples (300 tokens)
  - Formulas reference (200 tokens)
  ↓
Execute with expertise
```

---

## Consequences

### Benefits

1. **Composability:**
   - Skills stack automatically
   - Agent coordinates multi-skill tasks
   - No conflicts between skills

2. **Portability:**
   - Same skill file across platforms
   - Works in Claude.ai, Claude Code, API
   - Share across projects

3. **Efficiency (Progressive Disclosure):**
   - Initial scan: few dozen tokens per skill
   - Full load: only when needed
   - Avoids context bloat

4. **Maintainability:**
   - Update skill file centrally
   - Changes propagate everywhere
   - Version control friendly (Git)

5. **Shareability:**
   - Distribute via GitHub, internal repos
   - Team libraries
   - Community skills

6. **Executable Code:**
   - Skills can include scripts
   - More reliable than token generation
   - Leverage traditional programming

7. **Discoverability:**
   - Clear descriptions
   - Easy to browse
   - Self-documenting

### Drawbacks

1. **Upfront Design:**
   - Need to package as skill
   - Requires thoughtful structure
   - Initial time investment

2. **Context Management:**
   - Loading many skills → large context
   - Need selective loading
   - May hit token limits

3. **Versioning Challenges:**
   - Skills evolve
   - Compatibility between versions
   - Need version management

4. **Discovery Overhead:**
   - Agent must scan available skills
   - Matching logic needed
   - May load unnecessary skills

5. **Platform Dependency:**
   - Relies on skill-loading infrastructure
   - Not all platforms support
   - May need custom implementation

---

## Implementation

### Basic Skill Structure

```yaml
# excel-manipulation/SKILL.md
---
name: excel-manipulation
description: Handle Excel spreadsheet operations including reading, writing, formula creation, and formatting
---

# Excel Manipulation Skill

## What This Skill Does
Enables comprehensive Excel operations including:
- Creating and modifying spreadsheets
- Writing formulas (SUM, VLOOKUP, IF, etc.)
- Formatting cells (colors, borders, number formats)
- Managing multiple sheets

## When to Use
- User asks to create/modify Excel files
- Task involves spreadsheet calculations
- Data needs to be organized in tabular format

## Instructions

### Creating a Spreadsheet
1. Define structure (columns, headers)
2. Populate data row by row
3. Apply formulas where needed
4. Format for readability

### Common Formulas
- `=SUM(A1:A10)` - Sum range
- `=AVERAGE(A1:A10)` - Average
- `=VLOOKUP(value, range, col, FALSE)` - Lookup
- `=IF(condition, true_val, false_val)` - Conditional

### Formatting
- Headers: Bold, background color
- Numbers: Appropriate decimal places
- Dates: MM/DD/YYYY or user preference
- Currency: $ prefix, 2 decimals

## Examples

### Example 1: Sales Report
```
| Product  | Q1 Sales | Q2 Sales | Total      |
|----------|----------|----------|------------|
| Widget A | 10000    | 12000    | =B2+C2     |
| Widget B | 8000     | 9500     | =B3+C3     |
| Total    | =SUM(B2:B3) | =SUM(C2:C3) | =SUM(D2:D3) |
```

## Important Notes
- Always validate formula syntax
- Use absolute references ($A$1) when needed
- Check for #DIV/0! errors
- Confirm number formatting matches user needs
```

### Skill Loader Implementation

```python
from typing import Dict, List, Optional
from pathlib import Path
import yaml

class Skill:
    """Represents a loaded skill."""

    def __init__(self, name: str, description: str, content: str, resources_path: Path):
        self.name = name
        self.description = description
        self.content = content  # Full markdown
        self.resources_path = resources_path

    @classmethod
    def from_file(cls, skill_path: Path) -> 'Skill':
        """Load skill from SKILL.md file."""
        skill_md_path = skill_path / "SKILL.md"

        if not skill_md_path.exists():
            raise FileNotFoundError(f"No SKILL.md in {skill_path}")

        with open(skill_md_path, 'r') as f:
            content = f.read()

        # Parse frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            frontmatter = yaml.safe_load(parts[1])
            markdown_body = parts[2].strip()
        else:
            raise ValueError(f"SKILL.md must start with YAML frontmatter")

        return cls(
            name=frontmatter['name'],
            description=frontmatter['description'],
            content=markdown_body,
            resources_path=skill_path
        )

    def get_summary(self) -> str:
        """Get brief summary for discovery (low token count)."""
        return f"{self.name}: {self.description}"

    def get_full_instructions(self) -> str:
        """Get complete skill instructions."""
        return f"# {self.name}\n\n{self.description}\n\n{self.content}"


class SkillsRegistry:
    """Manages available skills."""

    def __init__(self, skills_dir: Path):
        self.skills_dir = Path(skills_dir)
        self.skills: Dict[str, Skill] = {}
        self._load_all_skills()

    def _load_all_skills(self):
        """Load all skills from directory."""
        for skill_path in self.skills_dir.iterdir():
            if skill_path.is_dir() and (skill_path / "SKILL.md").exists():
                try:
                    skill = Skill.from_file(skill_path)
                    self.skills[skill.name] = skill
                except Exception as e:
                    print(f"Warning: Failed to load {skill_path}: {e}")

    def get_skill(self, name: str) -> Optional[Skill]:
        """Get specific skill by name."""
        return self.skills.get(name)

    def find_relevant_skills(self, task: str, max_skills: int = 5) -> List[Skill]:
        """Find skills relevant to task (simple keyword matching)."""
        task_lower = task.lower()
        relevant = []

        for skill in self.skills.values():
            # Simple relevance check: keyword matching
            if any(word in task_lower for word in skill.name.split('-')):
                relevant.append(skill)
            elif any(word in task_lower for word in skill.description.lower().split()):
                relevant.append(skill)

        return relevant[:max_skills]

    def list_skills(self) -> List[str]:
        """List all available skill names."""
        return list(self.skills.keys())


class SkillsAgent:
    """Agent with dynamic skill loading."""

    def __init__(self, api_key: str, skills_dir: Path):
        import anthropic
        self.client = anthropic.Anthropic(api_key=api_key)
        self.registry = SkillsRegistry(skills_dir)
        self.loaded_skills: List[Skill] = []

    def execute_with_skills(self, task: str, skill_names: List[str] = None) -> str:
        """Execute task with specified skills (or auto-detect)."""

        # Auto-detect skills if not specified
        if skill_names is None:
            relevant_skills = self.registry.find_relevant_skills(task)
            print(f"Auto-detected skills: {[s.name for s in relevant_skills]}")
        else:
            relevant_skills = [
                self.registry.get_skill(name)
                for name in skill_names
                if self.registry.get_skill(name)
            ]

        # Build prompt with skill instructions
        prompt = self._build_prompt_with_skills(task, relevant_skills)

        # Execute
        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        return response.content[0].text.strip()

    def _build_prompt_with_skills(self, task: str, skills: List[Skill]) -> str:
        """Build prompt with loaded skill instructions."""
        parts = []

        if skills:
            parts.append("You have access to these specialized skills:\n")
            for skill in skills:
                parts.append(f"\n{'='*60}")
                parts.append(skill.get_full_instructions())
                parts.append('='*60 + "\n")

            parts.append("Use the relevant skills above to complete this task.\n")

        parts.append(f"Task: {task}")

        return "\n".join(parts)


# Usage Example
def demo_skills():
    """Demonstrate skills usage."""

    # Assume skills are in /path/to/skills/
    # skills/
    # ├── excel-manipulation/
    # │   └── SKILL.md
    # ├── brand-guidelines/
    # │   └── SKILL.md
    # └── code-review/
    #     └── SKILL.md

    agent = SkillsAgent(
        api_key="your-api-key",
        skills_dir=Path("/path/to/skills")
    )

    # List available skills
    print("Available skills:")
    for skill_name in agent.registry.list_skills():
        skill = agent.registry.get_skill(skill_name)
        print(f"  - {skill.get_summary()}")

    # Execute task with auto-detected skills
    print("\n" + "="*60)
    result = agent.execute_with_skills(
        "Create an Excel sales report with Q1-Q4 data and totals"
    )
    print(result)

    # Execute with explicitly loaded skills
    print("\n" + "="*60)
    result = agent.execute_with_skills(
        "Review this Python code for best practices",
        skill_names=["code-review"]
    )
    print(result)

demo_skills()
```

---

## Sample Code

### Creating a Custom Skill

```bash
# Create skill directory
mkdir -p my-skills/python-best-practices

# Create SKILL.md
cat > my-skills/python-best-practices/SKILL.md << 'EOF'
---
name: python-best-practices
description: Review Python code for PEP 8 compliance, best practices, and common pitfalls
---

# Python Best Practices Skill

## What This Skill Does
Reviews Python code for:
- PEP 8 style compliance
- Common anti-patterns
- Performance issues
- Security vulnerabilities
- Pythonic idioms

## When to Use
- Code review requests
- Refactoring suggestions
- Learning/educational contexts

## Instructions

### Review Checklist
1. **Style (PEP 8)**
   - Line length ≤ 79 characters
   - 4-space indentation
   - Naming conventions (snake_case, CAPS_CONST)

2. **Best Practices**
   - Use list comprehensions where appropriate
   - Prefer `with` for file/resource handling
   - Use f-strings over .format() or %
   - Type hints for function signatures

3. **Anti-Patterns to Flag**
   - Mutable default arguments
   - Bare except clauses
   - Global variables
   - Comparing to True/False/None with ==

4. **Security**
   - SQL injection risks
   - Unsafe eval/exec usage
   - Hardcoded credentials

## Examples

### Bad Pattern
```python
def process(items=[]):  # Mutable default!
    items.append(1)
    return items
```

### Good Pattern
```python
def process(items=None):
    if items is None:
        items = []
    items.append(1)
    return items
```

## Output Format
Provide feedback as:
- ✓ Good: [what's well done]
- ⚠ Suggestion: [improvement]
- ✗ Issue: [problem with fix]
EOF
```

### Skill Composition Example

```python
def multi_skill_example():
    """Example: Task requiring multiple skills."""

    agent = SkillsAgent(
        api_key="your-key",
        skills_dir=Path("./skills")
    )

    # Task that benefits from multiple skills
    task = """
    Create a Python script that:
    1. Reads sales data from Excel
    2. Generates quarterly summary
    3. Follows company brand guidelines for output
    4. Meets Python best practices
    """

    # Load multiple skills
    result = agent.execute_with_skills(
        task,
        skill_names=[
            "excel-manipulation",
            "python-best-practices",
            "brand-guidelines"
        ]
    )

    # Agent coordinates all three skills
    print(result)
```

---

## Known Uses

### Anthropic Implementation
- **Claude Skills (October 2025):** Official implementation
  - GitHub: https://github.com/anthropics/skills
  - Available across Claude.ai, Claude Code, API
  - Pre-built skills: Excel, PowerPoint, Word, PDF

### Community Skills
- Brand guideline enforcement
- Code review checklists
- Internal communication templates
- Testing frameworks
- Algorithmic art generation

### Enterprise Use Cases
- Box: Document transformation skills
- Notion: Workflow automation skills
- Canva: Design agent customization
- Rakuten: Financial reporting automation

---

## Related Patterns

### Enables
- **Orchestrator-Worker:** Skills define worker specializations
- **Modular Architecture:** Skills are self-contained modules

### Composed With
- **Any pattern:** Skills enhance any agent pattern
- **ReAct:** Skills provide tools and guidance
- **Planner-Executor-Critic:** Skills guide execution

### Alternatives
- **Monolithic Prompts:** All instructions in one place
- **Fine-Tuned Models:** Bake expertise into weights
- **RAG:** Retrieve instructions vs package them

### Similar To
- **Plugin Architecture:** Software plugin pattern
- **Microservices:** Independent, composable services

---

## References

1. Anthropic. (2025). *Claude Skills: Customize AI for your workflows.* https://www.anthropic.com/news/skills

2. Anthropic. (2025). *Equipping agents for the real world with Agent Skills.* https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills

3. GitHub. *anthropics/skills - Public repository for Skills.* https://github.com/anthropics/skills

4. Anthropic Skills Spec. https://github.com/anthropics/skills/blob/main/agent_skills_spec.md

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
