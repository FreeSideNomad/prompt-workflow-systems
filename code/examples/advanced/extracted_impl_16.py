"""
Extracted from: Key Implementation Details
Original length: 440 lines
Language: python

This is the complete implementation referenced in the guide.
"""

"""
Research Report Generator - Case Study 3
Demonstrates ReAct + Hierarchical + Reflexion patterns for report generation.
"""

import re
from typing import List, Dict, Any, Tuple, Optional


class ReActResearcher:
    """ReAct agent for gathering research information."""

    def __init__(self, client, tools: Dict[str, Any]):
        self.client = client
        self.tools = tools

    def research(self, query: str, max_steps: int = 6) -> Dict[str, Any]:
        """
        Research a query using ReAct pattern.

        Args:
            query: Research question
            max_steps: Maximum reasoning steps

        Returns:
            Research findings and sources
        """
        system_prompt = """You are a research assistant using tools to gather information.

Available tools:
- search[query]: Search for information
- fetch[url]: Fetch content from a source
- summarize[text]: Summarize text

Use this format:
Thought: [your reasoning about what to do next]
Action: tool_name[argument]

After each action, you'll receive:
Observation: [result]

When you have gathered sufficient information:
Answer: [summary of findings with key points]
Sources: [list of sources used]"""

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
                    r'Answer:\s*(.+?)(?=Sources:|$)',
                    response,
                    re.IGNORECASE | re.DOTALL
                )
                sources_match = re.search(
                    r'Sources:\s*(.+)',
                    response,
                    re.IGNORECASE | re.DOTALL
                )

                answer = (
                    answer_match.group(1).strip() if answer_match else response
                )
                sources_text = (
                    sources_match.group(1).strip() if sources_match else ""
                )

                return {
                    'findings': answer,
                    'sources': sources_text,
                    'steps': step + 1,
                    'conversation': conversation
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
                    conversation += f"Observation: Unknown tool '{tool_name}'\n\n"

        # Max steps reached
        return {
            'findings': 'Research incomplete - max steps reached',
            'sources': '',
            'steps': max_steps,
            'conversation': conversation
        }

    def _parse_action(self, text: str) -> Optional[Tuple[str, str]]:
        """Parse action from LLM response."""
        match = re.search(r'Action:\s*(\w+)\[(.*?)\]', text, re.IGNORECASE)
        if match:
            tool = match.group(1).lower()
            arg = match.group(2)
            return (tool, arg)
        return None


class ReflexionReporter:
    """Reflexion-enhanced report section writer."""

    def __init__(self, client, quality_threshold: float = 7.0,
                 max_attempts: int = 3):
        self.client = client
        self.quality_threshold = quality_threshold
        self.max_attempts = max_attempts

    def write_section(self, section_name: str, content: str,
                     requirements: str) -> Dict[str, Any]:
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
                section_name, content, requirements, reflections, attempt
            )

            # Evaluate quality
            score, feedback = self._evaluate_section(section_text, requirements)

            if score >= self.quality_threshold:
                return {
                    'text': section_text,
                    'score': score,
                    'attempts': attempt,
                    'reflections': reflections,
                    'status': 'success'
                }

            # Reflect on how to improve
            if attempt < self.max_attempts:
                reflection = self._reflect(
                    section_name, section_text, feedback, requirements
                )
                reflections.append(reflection)

        # Return best attempt
        return {
            'text': section_text,
            'score': score,
            'attempts': self.max_attempts,
            'reflections': reflections,
            'status': 'max_attempts_reached'
        }

    def _write_attempt(self, section_name: str, content: str,
                      requirements: str, reflections: List[str],
                      attempt_num: int) -> str:
        """Write one attempt at the section."""
        prompt_parts = [
            f"Section: {section_name}\n",
            f"Content to include:\n{content}\n",
            f"Requirements:\n{requirements}\n"
        ]

        if reflections:
            prompt_parts.append("\nPrevious attempts had these issues:\n")
            for i, refl in enumerate(reflections, 1):
                prompt_parts.append(f"{i}. {refl}\n")
            prompt_parts.append(
                f"\nNow write attempt {attempt_num}, addressing these issues.\n"
            )

        prompt_parts.append(
            "\nWrite the section now. Make it clear, well-structured, "
            "and engaging:"
        )

        prompt = "".join(prompt_parts)

        response = self.client.complete(
            prompt=prompt, temperature=0.7, max_tokens=1500
        )

        return response.strip()

    def _evaluate_section(self, section_text: str,
                         requirements: str) -> Tuple[float, str]:
        """Evaluate section quality (1-10 scale)."""
        prompt = f"""Evaluate this report section quality.

Section:
{section_text}

Requirements:
{requirements}

Rate from 1-10 and provide feedback.

Format:
Score: [number]
Feedback: [specific feedback on strengths/weaknesses]"""

        response = self.client.complete(
            prompt=prompt, temperature=0.3, max_tokens=500
        )

        # Parse score
        score_match = re.search(
            r'Score:\s*(\d+(?:\.\d+)?)', response, re.IGNORECASE
        )
        score = float(score_match.group(1)) if score_match else 5.0

        # Parse feedback
        feedback_match = re.search(
            r'Feedback:\s*(.+)', response, re.IGNORECASE | re.DOTALL
        )
        feedback = (
            feedback_match.group(1).strip() if feedback_match else response
        )

        return score, feedback

    def _reflect(self, section_name: str, section_text: str,
                feedback: str, requirements: str) -> str:
        """Generate reflection on how to improve."""
        prompt = f"""The {section_name} section needs improvement.

Current version:
{section_text[:300]}...

Feedback: {feedback}

Requirements: {requirements}

How should the next attempt be improved?
Provide 2-3 specific improvements:"""

        response = self.client.complete(
            prompt=prompt, temperature=0.5, max_tokens=400
        )

        return response.strip()


class ResearchReportGenerator:
    """
    Generate research reports using ReAct + Hierarchical + Reflexion.

    Architecture:
    - ReAct: Tool-based research information gathering
    - Hierarchical: Root -> SubOrchestrators -> Workers
    - Reflexion: Self-critique and iterative improvement
    """

    def __init__(self, client, tools: Dict[str, Any]):
        self.client = client
        self.tools = tools
        self.researcher = ReActResearcher(client, tools)
        self.reporter = ReflexionReporter(client)

    def generate(self, topic: str, report_type: str = "comprehensive") -> str:
        """
        Generate complete research report.

        Args:
            topic: Research topic
            report_type: Type of report to generate

        Returns:
            Complete report text
        """
        print(f"Generating {report_type} report on: {topic}\n")

        # Phase 1: Research using ReAct
        print("Phase 1: Research")
        research_result = self.research_phase(topic)
        print(f"  Completed in {research_result['steps']} steps\n")

        # Phase 2: Plan structure
        print("Phase 2: Planning structure")
        structure = self.plan_report_structure(topic, research_result)
        print(f"  Planned {len(structure['sections'])} sections\n")

        # Phase 3: Write sections (Hierarchical + Reflexion)
        print("Phase 3: Writing sections")
        sections = {}
        for i, section_info in enumerate(structure['sections'], 1):
            print(f"  [{i}/{len(structure['sections'])}] {section_info['name']}")

            section_result = self.reporter.write_section(
                section_name=section_info['name'],
                content=research_result['findings'],
                requirements=section_info['requirements']
            )

            sections[section_info['name']] = section_result
            print(f"      Score: {section_result['score']:.1f} "
                  f"(attempts: {section_result['attempts']})")

        # Phase 4: Assemble final report
        print("\nPhase 4: Assembling final report")
        final_report = self.assemble_report(topic, structure, sections)

        return final_report

    def research_phase(self, topic: str) -> Dict[str, Any]:
        """Research phase using ReAct agent."""
        query = f"Gather comprehensive information on: {topic}"
        return self.researcher.research(query, max_steps=8)

    def plan_report_structure(self, topic: str,
                             research_result: Dict) -> Dict[str, Any]:
        """Plan the report structure."""
        prompt = f"""For a research report on "{topic}", plan the structure.

Research findings:
{research_result['findings'][:1000]}

Create a structure with 4-6 sections. For each section, specify:
1. Section name
2. Key requirements (what it should cover)

Format:
Section: [name]
Requirements: [what this section should include]

---

Plan the sections now:"""

        response = self.client.complete(
            prompt=prompt, temperature=0.7, max_tokens=1000
        )

        # Parse sections from response
        sections = self._parse_sections(response)

        return {
            'sections': sections,
            'plan_text': response
        }

    def _parse_sections(self, text: str) -> List[Dict[str, str]]:
        """Parse section definitions from planning response."""
        sections = []
        current_section = None

        for line in text.split('\n'):
            line = line.strip()

            if line.startswith('Section:'):
                if current_section:
                    sections.append(current_section)
                name = line.replace('Section:', '').strip()
                current_section = {'name': name, 'requirements': ''}

            elif line.startswith('Requirements:') and current_section:
                reqs = line.replace('Requirements:', '').strip()
                current_section['requirements'] = reqs

        if current_section:
            sections.append(current_section)

        # Default sections if parsing failed
        if not sections:
            sections = [
                {'name': 'Introduction', 'requirements': 'Overview and context'},
                {'name': 'Main Findings', 'requirements': 'Key discoveries'},
                {'name': 'Analysis', 'requirements': 'Deep analysis'},
                {'name': 'Conclusion', 'requirements': 'Summary and implications'}
            ]

        return sections

    def assemble_report(self, topic: str, structure: Dict,
                       sections: Dict[str, Dict]) -> str:
        """Assemble final report from all sections."""
        report_lines = [
            f"Research Report: {topic}",
            "=" * 70,
            ""
        ]

        for section_info in structure['sections']:
            section_name = section_info['name']
            if section_name in sections:
                report_lines.append(f"\n{section_name}")
                report_lines.append("-" * 70)
                report_lines.append(sections[section_name]['text'])
                report_lines.append("")

        return "\n".join(report_lines)


# Example usage
if __name__ == "__main__":
    from common import create_client

    # Initialize client and tools
    client = create_client()
    tools = {
        'search': lambda q: f"Search results for: {q}",
        'fetch': lambda url: f"Content from: {url}",
        'summarize': lambda text: f"Summary of: {text[:50]}..."
    }

    # Create generator
    generator = ResearchReportGenerator(client, tools)

    # Generate report
    report = generator.generate(
        topic="AI Safety Research Overview 2024",
        report_type="comprehensive"
    )

    print("\n" + "=" * 70)
    print("GENERATED REPORT")
    print("=" * 70)
    print(report)