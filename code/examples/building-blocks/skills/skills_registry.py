#!/usr/bin/env python3
"""
Skills Registry implementation based on Anthropic Skills
format.

Loads and manages modular prompt templates from SKILL.md
files.
"""

import sys
import os
import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(
    0, os.path.join(os.path.dirname(__file__), "../../..")
)

# Load environment variables
load_dotenv(
    os.path.join(os.path.dirname(__file__), "../../..", ".env")
)


class Skill:
    """Represents a single skill with metadata and
    template."""

    def __init__(
        self,
        name: str,
        description: str,
        content: str,
        metadata: Dict[str, Any],
    ):
        """
        Initialize skill.

        Args:
            name: Skill identifier
            description: Brief description
            content: Markdown template with
                    {{placeholders}}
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
            skill_path: Path to directory containing
                       SKILL.md

        Returns:
            Loaded Skill instance

        Raises:
            FileNotFoundError: If SKILL.md doesn't exist
            ValueError: If frontmatter is invalid
        """
        skill_md = skill_path / "SKILL.md"

        if not skill_md.exists():
            raise FileNotFoundError(
                f"No SKILL.md in {skill_path}"
            )

        with open(skill_md, "r") as f:
            content = f.read()

        # Parse YAML frontmatter
        if not content.startswith("---"):
            raise ValueError(
                "SKILL.md must start with YAML frontmatter"
            )

        parts = content.split("---", 2)
        if len(parts) < 3:
            raise ValueError("Invalid frontmatter format")

        # Parse metadata
        try:
            metadata = yaml.safe_load(parts[1])
        except yaml.YAMLError as e:
            raise ValueError(
                f"Invalid YAML frontmatter: {e}"
            )

        markdown_body = parts[2].strip()

        return cls(
            name=metadata.get("name", "unknown"),
            description=metadata.get("description", ""),
            content=markdown_body,
            metadata=metadata,
        )

    def render(self, **kwargs) -> str:
        """
        Render skill template with provided variables.

        Args:
            **kwargs: Variable name -> value mappings

        Returns:
            Rendered prompt with variables substituted

        Example:
            >>> skill = Skill.from_file(
            ...     Path("./skills/code-reviewer")
            ... )
            >>> prompt = skill.render(
            ...     code="def foo(): pass",
            ...     language="python"
            ... )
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
            skills_dir: Path to directory containing
                       skill folders
        """
        self.skills_dir = Path(skills_dir)
        self.skills: Dict[str, Skill] = {}
        self._load_all_skills()

    def _load_all_skills(self):
        """Scan directory and load all valid skills."""
        if not self.skills_dir.exists():
            print(
                f"Warning: Skills directory "
                f"{self.skills_dir} not found"
            )
            return

        for skill_path in self.skills_dir.iterdir():
            if skill_path.is_dir() and (
                skill_path / "SKILL.md"
            ).exists():
                try:
                    skill = Skill.from_file(skill_path)
                    self.skills[skill.name] = skill
                    print(f"Loaded skill: {skill.name}")
                except Exception as e:
                    print(
                        f"Warning: Failed to load "
                        f"{skill_path}: {e}"
                    )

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

    def find_relevant_skills(
        self, task: str, max_skills: int = 3
    ) -> List[Skill]:
        """
        Find skills relevant to a task using keyword
        matching.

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

        return [
            skill for _, skill in scored_skills[:max_skills]
        ]


def main():
    """Run example skills registry."""

    # Note: This is a demonstration. In a real setup,
    # you would have a directory with SKILL.md files
    print("=" * 60)
    print("SKILLS REGISTRY EXAMPLE")
    print("=" * 60)

    # Try to load skills from a sample directory
    skills_path = Path(__file__).parent / "sample-skills"

    if not skills_path.exists():
        print(
            f"\nNote: Sample skills directory not found at:"
        )
        print(f"  {skills_path}")
        print(
            "\nTo use this example, create SKILL.md files"
        )
        print("in the sample-skills directory.")
        print("\nSee sample-skills/code-reviewer/SKILL.md")
        print("for an example template.")
        return

    registry = SkillsRegistry(skills_path)

    print(f"\nLoaded {len(registry.list_skills())} skills:")
    for name in registry.list_skills():
        skill = registry.get_skill(name)
        print(f"  - {skill.get_summary()}")

    # Find relevant skills for a task
    task = "Review this Python code for security issues"
    relevant = registry.find_relevant_skills(task, max_skills=2)
    print(f"\nRelevant skills for: {task}")
    for skill in relevant:
        print(f"  - {skill.name}")

    # Render a skill with variables
    if relevant:
        skill = relevant[0]
        prompt = skill.render(
            code="def login(user, pwd): exec(user)",
            language="Python",
        )
        print(f"\nRendered prompt:\n{prompt[:200]}...")


if __name__ == "__main__":
    main()
