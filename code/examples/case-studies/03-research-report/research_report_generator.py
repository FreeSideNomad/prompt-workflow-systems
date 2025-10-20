#!/usr/bin/env python3
"""
Research Report Generator - Case Study 3

Demonstrates multi-pattern composition:
- ReAct: Tool-based research information gathering
- Hierarchical Workflow: Root -> SubOrchestrators -> Workers
- Reflexion: Self-critique and iterative improvement

Generates comprehensive research reports on complex topics.
"""

import sys
import os
import re
from typing import List, Dict, Any, Tuple, Callable, Optional

# Add parent directory to path for imports
sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "../../..")
)

# Load environment variables (optional)
try:
    from dotenv import load_dotenv
    load_dotenv(
        os.path.join(
            os.path.dirname(__file__),
            "../../..",
            ".env"
        )
    )
except ImportError:
    pass  # dotenv not installed, use system env vars

from common import create_client
from research_tools import (
    search_tool,
    fetch_content_tool,
    summarize_tool,
    fact_check_tool,
)


class ReActResearcher:
    """ReAct agent for gathering research information."""

    def __init__(self):
        self.client = create_client()
        self.tools = {
            "search": search_tool,
            "fetch": fetch_content_tool,
            "summarize": summarize_tool,
            "fact_check": fact_check_tool,
        }

    def research(self, query: str, max_steps: int = 6) -> Dict:
        """
        Research a query using ReAct pattern.

        Args:
            query: Research question
            max_steps: Maximum reasoning steps

        Returns:
            Research findings and sources
        """
        system_prompt = """You are a research assistant using
tools to gather information.

Available tools:
- search[query]: Search for information
- fetch[url]: Fetch content from a source
- summarize[text]: Summarize text
- fact_check[claim]: Verify factual claim

Use this format:
Thought: [your reasoning about what to do next]
Action: tool_name[argument]

After each action, you'll receive:
Observation: [result]

When you have gathered sufficient information:
Answer: [summary of findings with key points]
Sources: [list of sources used]
"""

        conversation = f"Research Query: {query}\n\n"
        findings = []
        sources = []

        for step in range(max_steps):
            # Get next thought/action from LLM
            response = self.client.complete(
                prompt=conversation,
                system=system_prompt,
                temperature=0.3,
                max_tokens=800
            )

            conversation += response + "\n\n"

            # Check if research is complete
            if "Answer:" in response:
                answer_match = re.search(
                    r"Answer:\s*(.+?)(?=Sources:|$)",
                    response,
                    re.IGNORECASE | re.DOTALL
                )
                sources_match = re.search(
                    r"Sources:\s*(.+)",
                    response,
                    re.IGNORECASE | re.DOTALL
                )

                answer = (
                    answer_match.group(1).strip()
                    if answer_match
                    else response
                )
                sources_text = (
                    sources_match.group(1).strip()
                    if sources_match
                    else ""
                )

                return {
                    "findings": answer,
                    "sources": sources_text,
                    "steps": step + 1,
                    "conversation": conversation,
                }

            # Parse and execute action
            action = self._parse_action(response)
            if action:
                tool_name, arg = action

                if tool_name in self.tools:
                    result = self.tools[tool_name](arg)
                    observation = f"Observation: {result}"
                    conversation += observation + "\n\n"
                else:
                    conversation += (
                        f"Observation: Unknown tool "
                        f"'{tool_name}'\n\n"
                    )

        # Max steps reached
        return {
            "findings": (
                "Research incomplete - "
                "max steps reached"
            ),
            "sources": "",
            "steps": max_steps,
            "conversation": conversation,
        }

    def _parse_action(
        self,
        text: str
    ) -> Optional[Tuple[str, str]]:
        """Parse action from LLM response."""
        match = re.search(
            r"Action:\s*(\w+)\[(.*?)\]",
            text,
            re.IGNORECASE
        )
        if match:
            tool = match.group(1).lower()
            arg = match.group(2)
            return (tool, arg)
        return None


class ReflexionReporter:
    """
    Reflexion-enhanced report section writer.

    Writes and iteratively improves report sections.
    """

    def __init__(
        self,
        quality_threshold: float = 7.0,
        max_attempts: int = 3
    ):
        self.client = create_client()
        self.quality_threshold = quality_threshold
        self.max_attempts = max_attempts

    def write_section(
        self,
        section_name: str,
        content: str,
        requirements: str
    ) -> Dict[str, Any]:
        """
        Write report section with iterative improvement.

        Args:
            section_name: Name of report section
            content: Research content for section
            requirements: Quality requirements

        Returns:
            Final section text and metadata
        """
        reflections = []

        for attempt in range(1, self.max_attempts + 1):
            # Write section
            section_text = self._write_attempt(
                section_name,
                content,
                requirements,
                reflections,
                attempt
            )

            # Evaluate quality
            score, feedback = self._evaluate_section(
                section_text,
                requirements
            )

            if score >= self.quality_threshold:
                return {
                    "text": section_text,
                    "score": score,
                    "attempts": attempt,
                    "reflections": reflections,
                    "status": "success",
                }

            # Reflect on how to improve
            if attempt < self.max_attempts:
                reflection = self._reflect(
                    section_name,
                    section_text,
                    feedback,
                    requirements
                )
                reflections.append(reflection)

        # Return best attempt
        return {
            "text": section_text,
            "score": score,
            "attempts": self.max_attempts,
            "reflections": reflections,
            "status": "max_attempts_reached",
        }

    def _write_attempt(
        self,
        section_name: str,
        content: str,
        requirements: str,
        reflections: List[str],
        attempt_num: int
    ) -> str:
        """Write one attempt at the section."""
        prompt_parts = [
            f"Section: {section_name}\n",
            f"Content to include:\n{content}\n",
            f"Requirements:\n{requirements}\n",
        ]

        if reflections:
            prompt_parts.append(
                "\nPrevious attempts had these issues:\n"
            )
            for i, refl in enumerate(reflections, 1):
                prompt_parts.append(f"{i}. {refl}\n")
            prompt_parts.append(
                f"\nNow write attempt {attempt_num}, "
                "addressing these issues.\n"
            )

        prompt_parts.append(
            "\nWrite the section now. "
            "Make it clear, well-structured, "
            "and engaging:"
        )

        prompt = "".join(prompt_parts)

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=1500
        )

        return response.strip()

    def _evaluate_section(
        self,
        section_text: str,
        requirements: str
    ) -> Tuple[float, str]:
        """Evaluate section quality (1-10 scale)."""
        prompt = f"""Evaluate this report section quality.

Section:
{section_text}

Requirements:
{requirements}

Rate from 1-10 and provide feedback.

Format:
Score: [number]
Feedback: [specific feedback on strengths/weaknesses]
"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=500
        )

        # Parse score
        score_match = re.search(
            r"Score:\s*(\d+(?:\.\d+)?)",
            response,
            re.IGNORECASE
        )
        score = (
            float(score_match.group(1))
            if score_match
            else 5.0
        )

        # Parse feedback
        feedback_match = re.search(
            r"Feedback:\s*(.+)",
            response,
            re.IGNORECASE | re.DOTALL
        )
        feedback = (
            feedback_match.group(1).strip()
            if feedback_match
            else response
        )

        return score, feedback

    def _reflect(
        self,
        section_name: str,
        section_text: str,
        feedback: str,
        requirements: str
    ) -> str:
        """Generate reflection on how to improve."""
        prompt = f"""The {section_name} section needs improvement.

Current version:
{section_text[:300]}...

Feedback: {feedback}

Requirements: {requirements}

How should the next attempt be improved?
Provide 2-3 specific improvements:"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.5,
            max_tokens=400
        )

        return response.strip()


class SectionWorker:
    """
    Worker that writes one report section.

    Combines ReAct research with Reflexion improvement.
    """

    def __init__(self, section_name: str, section_type: str):
        self.section_name = section_name
        self.section_type = section_type
        self.researcher = ReActResearcher()
        self.reporter = ReflexionReporter()

    def create_section(
        self,
        topic: str,
        instructions: str
    ) -> Dict[str, Any]:
        """Create one report section."""
        print(f"  [Worker: {self.section_name}] Starting...")

        # Phase 1: Research using ReAct
        research_query = (
            f"{self.section_name} for topic: {topic}. "
            f"{instructions}"
        )

        research_result = self.researcher.research(
            research_query,
            max_steps=5
        )

        print(
            f"  [Worker: {self.section_name}] "
            f"Research complete ({research_result['steps']} "
            "steps)"
        )

        # Phase 2: Write with Reflexion
        requirements = f"""
- Section type: {self.section_type}
- Clear and well-structured
- Based on research findings
- Professional academic tone
- {instructions}
"""

        section_result = self.reporter.write_section(
            self.section_name,
            research_result["findings"],
            requirements
        )

        print(
            f"  [Worker: {self.section_name}] "
            f"Writing complete (score: "
            f"{section_result['score']:.1f})"
        )

        return {
            "section_name": self.section_name,
            "text": section_result["text"],
            "research": research_result,
            "quality_score": section_result["score"],
            "attempts": section_result["attempts"],
            "reflections": section_result["reflections"],
        }


class SubOrchestrator:
    """
    Mid-level orchestrator managing section workers.

    Handles one major part of the report.
    """

    def __init__(self, name: str, part_type: str):
        self.name = name
        self.part_type = part_type
        self.client = create_client()
        self.workers: List[SectionWorker] = []

    def add_worker(self, worker: SectionWorker):
        """Add section worker to team."""
        self.workers.append(worker)

    def create_part(
        self,
        topic: str,
        part_instructions: str
    ) -> Dict[str, Any]:
        """Create one major part of report."""
        print(
            f"\n[Sub-Orchestrator: {self.name}] "
            f"Creating {self.part_type}..."
        )

        # Decompose into section-level instructions
        section_list = ", ".join(
            [w.section_name for w in self.workers]
        )

        prompt = f"""For a research report on "{topic}",
provide specific instructions for these sections
of the {self.part_type}:

Sections: {section_list}

Part instructions: {part_instructions}

For each section, provide ONE specific instruction.
Format:
- [section_name]: instruction"""

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=600
        )

        instructions = self._parse_instructions(response)

        # Assign to workers
        section_results = []
        for i, worker in enumerate(self.workers):
            instruction = (
                instructions[i]
                if i < len(instructions)
                else part_instructions
            )

            result = worker.create_section(topic, instruction)
            section_results.append(result)

        return {
            "part_name": self.name,
            "sections": section_results,
        }

    def _parse_instructions(
        self,
        text: str
    ) -> List[str]:
        """Parse section instructions."""
        lines = text.strip().split('\n')
        instructions = []
        for line in lines:
            line = line.strip()
            if (line.startswith('-') or
                    line.startswith('*')):
                inst = line.lstrip('-*').strip()
                if ':' in inst:
                    inst = inst.split(':', 1)[1].strip()
                if inst:
                    instructions.append(inst)
        return instructions


class RootOrchestrator:
    """
    Top-level hierarchical orchestrator.

    Manages the entire report generation process.
    """

    def __init__(self):
        self.client = create_client()
        self.sub_orchestrators: List[SubOrchestrator] = []

    def add_sub_orchestrator(
        self,
        orchestrator: SubOrchestrator
    ):
        """Add sub-orchestrator for a report part."""
        self.sub_orchestrators.append(orchestrator)

    def generate_report(
        self,
        topic: str,
        report_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """
        Generate complete research report.

        Args:
            topic: Research topic
            report_type: Type of report to generate

        Returns:
            Complete report with all sections
        """
        print("=" * 70)
        print("ROOT ORCHESTRATOR: Generating Research Report")
        print("=" * 70)
        print(f"Topic: {topic}")
        print(f"Type: {report_type}")

        # High-level decomposition
        parts = ", ".join(
            [so.part_type for so in self.sub_orchestrators]
        )

        prompt = f"""For a {report_type} research report on
"{topic}", provide high-level instructions for these parts:

Parts: {parts}

For each part, provide ONE main instruction.
Format:
- [part]: instruction"""

        print("\n[Root] Planning report structure...")

        response = self.client.complete(
            prompt=prompt,
            temperature=0.7,
            max_tokens=500
        )

        instructions = self._parse_instructions(response)

        print(
            f"[Root] Structure planned: "
            f"{len(instructions)} parts"
        )

        # Delegate to sub-orchestrators
        all_parts = []
        for i, sub_orch in enumerate(
            self.sub_orchestrators
        ):
            instruction = (
                instructions[i]
                if i < len(instructions)
                else (
                    f"Create {sub_orch.part_type} "
                    f"for the report"
                )
            )

            part_result = sub_orch.create_part(
                topic,
                instruction
            )
            all_parts.append(part_result)

        # Assemble final report
        return self._assemble_report(topic, all_parts)

    def _parse_instructions(
        self,
        text: str
    ) -> List[str]:
        """Parse part instructions."""
        lines = text.strip().split('\n')
        instructions = []
        for line in lines:
            line = line.strip()
            if (line.startswith('-') or
                    line.startswith('*')):
                inst = line.lstrip('-*').strip()
                if ':' in inst:
                    inst = inst.split(':', 1)[1].strip()
                if inst:
                    instructions.append(inst)
        return instructions

    def _assemble_report(
        self,
        topic: str,
        parts: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Assemble final report from all parts."""
        print("\n" + "=" * 70)
        print("[Root] Assembling final report...")
        print("=" * 70)

        # Build full report text
        report_lines = [
            f"Research Report: {topic}",
            "=" * 70,
            "",
        ]

        for part in parts:
            report_lines.append(
                f"\n{part['part_name'].upper()}"
            )
            report_lines.append("-" * 70)

            for section in part["sections"]:
                report_lines.append(
                    f"\n{section['section_name']}"
                )
                report_lines.append("")
                report_lines.append(section["text"])
                report_lines.append("")

        full_report = "\n".join(report_lines)

        # Calculate statistics
        total_sections = sum(
            len(part["sections"]) for part in parts
        )
        avg_quality = sum(
            section["quality_score"]
            for part in parts
            for section in part["sections"]
        ) / total_sections if total_sections > 0 else 0

        total_attempts = sum(
            section["attempts"]
            for part in parts
            for section in part["sections"]
        )

        return {
            "topic": topic,
            "report": full_report,
            "parts": parts,
            "statistics": {
                "total_parts": len(parts),
                "total_sections": total_sections,
                "average_quality": avg_quality,
                "total_writing_attempts": total_attempts,
            },
        }


def create_standard_report_generator() -> RootOrchestrator:
    """
    Factory function to create standard report structure.

    Returns:
        Configured RootOrchestrator
    """
    root = RootOrchestrator()

    # Introduction part
    intro = SubOrchestrator("Introduction", "introduction")
    intro.add_worker(
        SectionWorker("Executive Summary", "summary")
    )
    intro.add_worker(
        SectionWorker("Background", "background")
    )

    # Main Content part
    content = SubOrchestrator("Main Content", "main_content")
    content.add_worker(
        SectionWorker("Key Findings", "findings")
    )
    content.add_worker(
        SectionWorker("Analysis", "analysis")
    )
    content.add_worker(
        SectionWorker("Case Studies", "examples")
    )

    # Conclusion part
    conclusion = SubOrchestrator(
        "Conclusion",
        "conclusion"
    )
    conclusion.add_worker(
        SectionWorker("Summary", "summary")
    )
    conclusion.add_worker(
        SectionWorker("Future Directions", "forward_looking")
    )

    root.add_sub_orchestrator(intro)
    root.add_sub_orchestrator(content)
    root.add_sub_orchestrator(conclusion)

    return root


def main():
    """Run research report generator example."""

    print("\n" + "=" * 70)
    print("Research Report Generator - Multi-Pattern Demo")
    print("=" * 70)
    print("Patterns: ReAct + Hierarchical + Reflexion")
    print("=" * 70)

    # Create report generator
    generator = create_standard_report_generator()

    # Generate report on sample topic
    topic = "AI Safety Research Overview 2024"

    result = generator.generate_report(
        topic=topic,
        report_type="comprehensive"
    )

    # Display report
    print("\n" + "=" * 70)
    print("GENERATED REPORT")
    print("=" * 70)
    print(result["report"])

    # Display statistics
    print("\n" + "=" * 70)
    print("GENERATION STATISTICS")
    print("=" * 70)
    stats = result["statistics"]
    print(f"Total Parts: {stats['total_parts']}")
    print(f"Total Sections: {stats['total_sections']}")
    print(
        f"Average Quality Score: "
        f"{stats['average_quality']:.2f}/10"
    )
    print(
        f"Total Writing Attempts: "
        f"{stats['total_writing_attempts']}"
    )

    # Display pattern usage summary
    print("\n" + "=" * 70)
    print("PATTERN COMPOSITION SUMMARY")
    print("=" * 70)
    print("1. REACT: Each section used ReAct for research")
    print("   - Thought-Action-Observation loops")
    print("   - Tool-based information gathering")
    print("")
    print("2. HIERARCHICAL: 3-level orchestration")
    print("   - Root: Overall report coordination")
    print("   - Sub-Orchestrators: Part management")
    print("   - Workers: Section creation")
    print("")
    print("3. REFLEXION: Iterative improvement")
    print("   - Quality evaluation after each attempt")
    print("   - Self-reflection on failures")
    print("   - Multiple attempts until quality threshold")
    print("=" * 70)


if __name__ == "__main__":
    main()
