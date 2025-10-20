#!/usr/bin/env python3
"""
Basic Modular Prompt Packs (Skills) example.

Demonstrates loading and using modular skills
to enhance agent capabilities.
"""

import sys
import os
from typing import List, Optional
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../..", ".env")
)

from common import create_client


class Skill:
    """Represents a loaded skill."""

    def __init__(
        self, name: str, description: str, content: str
    ):
        """
        Initialize skill.

        Args:
            name: Skill identifier
            description: Brief description
            content: Full instructions
        """
        self.name = name
        self.description = description
        self.content = content

    @classmethod
    def from_file(cls, skill_path: Path) -> 'Skill':
        """Load skill from SKILL.md file."""
        skill_md = skill_path / "SKILL.md"

        if not skill_md.exists():
            raise FileNotFoundError(
                f"No SKILL.md in {skill_path}"
            )

        with open(skill_md, 'r') as f:
            content = f.read()

        # Parse frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            # Simple YAML parsing for demo
            frontmatter = {}
            for line in parts[1].strip().split('\n'):
                if ':' in line:
                    key, val = line.split(':', 1)
                    frontmatter[key.strip()] = (
                        val.strip()
                    )

            markdown_body = parts[2].strip()
        else:
            raise ValueError(
                "SKILL.md must start with YAML frontmatter"
            )

        return cls(
            name=frontmatter.get('name', 'unknown'),
            description=frontmatter.get(
                'description', ''
            ),
            content=markdown_body
        )

    def get_summary(self) -> str:
        """Get brief summary for discovery."""
        return f"{self.name}: {self.description}"

    def get_instructions(self) -> str:
        """Get full skill instructions."""
        return f"# {self.name}\n\n{self.content}"


class SkillsRegistry:
    """Manages available skills."""

    def __init__(self, skills_dir: Path):
        """
        Initialize skills registry.

        Args:
            skills_dir: Path to skills directory
        """
        self.skills_dir = Path(skills_dir)
        self.skills = {}
        self._load_all_skills()

    def _load_all_skills(self):
        """Load all skills from directory."""
        if not self.skills_dir.exists():
            print(f"Warning: Skills directory "
                  f"{self.skills_dir} not found")
            return

        for skill_path in self.skills_dir.iterdir():
            if skill_path.is_dir():
                skill_md = skill_path / "SKILL.md"
                if skill_md.exists():
                    try:
                        skill = Skill.from_file(
                            skill_path
                        )
                        self.skills[skill.name] = skill
                    except Exception as e:
                        print(
                            f"Warning: Failed to load "
                            f"{skill_path}: {e}"
                        )

    def get_skill(self, name: str) -> Optional[Skill]:
        """Get specific skill by name."""
        return self.skills.get(name)

    def list_skills(self) -> List[str]:
        """List all available skill names."""
        return list(self.skills.keys())

    def find_relevant_skills(
        self, task: str, max_skills: int = 2
    ) -> List[Skill]:
        """Find skills relevant to task."""
        task_lower = task.lower()
        relevant = []

        for skill in self.skills.values():
            # Simple keyword matching
            if any(
                word in task_lower
                for word in skill.name.split('-')
            ):
                relevant.append(skill)
            elif any(
                word in task_lower
                for word in (
                    skill.description.lower().split()
                )
            ):
                relevant.append(skill)

        return relevant[:max_skills]


class SkillsAgent:
    """Agent with dynamic skill loading."""

    def __init__(self, skills_dir: Path):
        """
        Initialize agent with skills.

        Args:
            skills_dir: Path to skills directory
        """
        self.client = create_client()
        self.registry = SkillsRegistry(skills_dir)

    def execute_with_skills(
        self,
        task: str,
        skill_names: List[str] = None
    ) -> str:
        """
        Execute task with specified skills.

        Args:
            task: The task to complete
            skill_names: Skills to load (or auto-detect)

        Returns:
            Agent response
        """
        # Auto-detect skills if not specified
        if skill_names is None:
            relevant = self.registry.find_relevant_skills(
                task
            )
            print(
                f"Auto-detected skills: "
                f"{[s.name for s in relevant]}"
            )
        else:
            relevant = [
                self.registry.get_skill(name)
                for name in skill_names
                if self.registry.get_skill(name)
            ]

        # Build prompt with skill instructions
        prompt = self._build_prompt(task, relevant)

        # Execute
        response = self.client.complete(
            prompt=prompt,
            temperature=0.5,
            max_tokens=1024
        )

        return response

    def _build_prompt(
        self, task: str, skills: List[Skill]
    ) -> str:
        """Build prompt with loaded skills."""
        parts = []

        if skills:
            parts.append(
                "You have access to these specialized "
                "skills:\n"
            )
            for skill in skills:
                parts.append("\n" + "=" * 70)
                parts.append(skill.get_instructions())
                parts.append("=" * 70 + "\n")

            parts.append(
                "Use the relevant skills above to "
                "complete this task.\n"
            )

        parts.append(f"Task: {task}")

        return "\n".join(parts)


def main():
    """Run Skills example."""

    # Get path to sample skills
    skills_path = Path(__file__).parent / "sample-skills"

    print("=" * 70)
    print("MODULAR SKILLS EXAMPLE")
    print("=" * 70)

    agent = SkillsAgent(skills_dir=skills_path)

    # Show available skills
    print("\nAvailable skills:")
    for skill_name in agent.registry.list_skills():
        skill = agent.registry.get_skill(skill_name)
        print(f"  - {skill.get_summary()}")

    # Example 1: Math task
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Math Task")
    print("=" * 70)

    task1 = """Calculate: If a store offers 25%
off a $80 item, and then an additional 10% off
the discounted price, what's the final price?"""

    print(f"\nTask: {task1}\n")
    result1 = agent.execute_with_skills(task1)
    print("\nResponse:")
    print(result1)

    # Example 2: Writing task
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Writing Task")
    print("=" * 70)

    task2 = """Write a brief professional email
asking a colleague to review a document by
Friday."""

    print(f"\nTask: {task2}\n")
    result2 = agent.execute_with_skills(task2)
    print("\nResponse:")
    print(result2)

    # Example 3: Explicit skill selection
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Explicit Skill Selection")
    print("=" * 70)

    task3 = """Explain compound interest in
simple terms."""

    print(f"\nTask: {task3}\n")
    print("Using both math-helper and "
          "writing-assistant skills...")
    result3 = agent.execute_with_skills(
        task3,
        skill_names=['math-helper', 'writing-assistant']
    )
    print("\nResponse:")
    print(result3)


if __name__ == "__main__":
    main()
