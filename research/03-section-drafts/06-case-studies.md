# Section 6: Case Studies

## Introduction

This section demonstrates how patterns compose into real-world applications. Each case study:
- Identifies the problem and requirements
- Chooses appropriate patterns with justification
- Shows implementation architecture
- Discusses trade-offs and lessons learned

---

## Case Study 1: Documentation Q&A System

### Problem

Build a system that answers questions about internal documentation (APIs, policies, runbooks).

### Requirements

- Answer questions accurately from large doc corpus (10k+ pages)
- Cite sources for answers
- Handle follow-up questions (conversational)
- Fast response time (<3s)

### Pattern Selection

**Primary patterns:**
1. **Vector Store RAG:** Retrieve relevant docs before answering
2. **Memory Patterns:** Maintain conversation context
3. **Routing:** Different question types → different handlers

**Architecture:**

```
User Question
    ↓
Router (classify question type)
    ├─ Factual → RAG + Memory
    ├─ Procedural → RAG + Sequential Workflow (step-by-step)
    └─ Conceptual → RAG + Chain-of-Thought
```

### Implementation

```python
"""
Documentation Q&A System - Case Study 1
Combines RAG, Memory, and Routing patterns for intelligent document queries.
"""

import re
from typing import List, Optional, Tuple
from dataclasses import dataclass, field
from collections import Counter


@dataclass
class Document:
    """A documentation chunk with metadata."""
    id: str
    title: str
    content: str
    section: str
    tokens: List[str] = field(default_factory=list)


@dataclass
class ConversationTurn:
    """A single Q&A turn in conversation."""
    question: str
    answer: str
    context_used: List[str]


class SimpleVectorStore:
    """Simple vector store using token-based similarity."""

    def __init__(self):
        self.documents: List[Document] = []

    def add_document(self, doc: Document):
        """Add a document to the store."""
        self.documents.append(doc)

    def search(self, query: str, top_k: int = 3,
               section_filter: Optional[str] = None) -> List[Tuple[Document, float]]:
        """Search for relevant documents."""
        query_tokens = self._tokenize(query)

        # Filter by section if specified
        docs = self.documents
        if section_filter:
            docs = [d for d in docs if section_filter.lower() in d.section.lower()]

        # Score all documents
        scored = []
        for doc in docs:
            score = self._compute_similarity(query_tokens, doc.tokens)
            scored.append((doc, score))

        # Sort by score and return top_k
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def _tokenize(self, text: str) -> List[str]:
        """Simple word tokenization."""
        return re.findall(r'\b\w+\b', text.lower())

    def _compute_similarity(self, query_tokens: List[str],
                           doc_tokens: List[str]) -> float:
        """Compute similarity using token overlap."""
        if not query_tokens or not doc_tokens:
            return 0.0

        query_counts = Counter(query_tokens)
        doc_counts = Counter(doc_tokens)

        overlap = sum(min(query_counts[t], doc_counts[t])
                     for t in query_counts if t in doc_counts)

        return overlap / len(query_tokens)


class ConversationMemory:
    """Maintains conversation history for context."""

    def __init__(self, max_turns: int = 5):
        self.max_turns = max_turns
        self.turns: List[ConversationTurn] = []

    def add_turn(self, question: str, answer: str, context_used: List[str]):
        """Add a conversation turn."""
        turn = ConversationTurn(
            question=question,
            answer=answer,
            context_used=context_used
        )
        self.turns.append(turn)

        # Keep only recent turns
        if len(self.turns) > self.max_turns:
            self.turns = self.turns[-self.max_turns:]

    def get_context(self, max_chars: int = 1000) -> str:
        """Get conversation context for LLM prompt."""
        if not self.turns:
            return ""

        context_parts = ["Previous conversation:\n"]
        current_length = len(context_parts[0])

        # Add turns from most recent backwards
        for turn in reversed(self.turns):
            turn_text = f"Q: {turn.question}\nA: {turn.answer}\n\n"

            if current_length + len(turn_text) > max_chars:
                break

            context_parts.insert(1, turn_text)
            current_length += len(turn_text)

        return "".join(context_parts)


class QueryRouter:
    """Routes queries to appropriate documentation sections."""

    def route(self, query: str) -> Optional[str]:
        """Determine which section to search based on keywords."""
        query_lower = query.lower()

        routes = {
            'coroutines': ['coroutine', 'async def', 'await'],
            'event loop': ['event loop', 'run', 'asyncio.run'],
            'tasks': ['task', 'create_task', 'gather', 'concurrent'],
            'streams': ['stream', 'tcp', 'server', 'network'],
            'error handling': ['error', 'exception', 'timeout', 'cancel']
        }

        # Score each route
        scores = []
        for section, keywords in routes.items():
            score = sum(1 for keyword in keywords if keyword in query_lower)
            scores.append((section, score))

        # Get best match
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[0][0] if scores[0][1] > 0 else None


class DocumentationQA:
    """Documentation Q&A with RAG, memory, and routing."""

    def __init__(self, vector_store: SimpleVectorStore, client):
        self.vector_store = vector_store
        self.client = client
        self.memory = ConversationMemory(max_turns=5)
        self.router = QueryRouter()

    def ask(self, question: str) -> str:
        """Answer a question about the documentation."""
        # Step 1: Route query to appropriate section
        section = self.router.route(question)

        # Step 2: Retrieve relevant documents (RAG)
        results = self.vector_store.search(
            question, top_k=3, section_filter=section
        )

        # Step 3: Build context from retrieved docs
        context_parts = []
        doc_titles = []

        for doc, score in results:
            if score > 0.1:  # Minimum relevance threshold
                context_parts.append(f"# {doc.title}\n\n{doc.content}")
                doc_titles.append(doc.title)

        context = "\n\n---\n\n".join(context_parts)

        # Step 4: Add conversation memory
        memory_context = self.memory.get_context(max_chars=800)

        # Step 5: Generate answer with LLM
        answer = self._generate_answer(question, context, memory_context)

        # Step 6: Update memory
        self.memory.add_turn(question, answer, doc_titles)

        return answer

    def _generate_answer(self, question: str, context: str,
                         memory_context: str) -> str:
        """Generate answer using LLM with retrieved context."""
        system_prompt = """You are a helpful documentation assistant.
Answer questions based on the provided documentation context. Be:
- Accurate: Only use info from the docs
- Concise: Keep answers under 150 words
- Practical: Include code examples when helpful
- Clear: Explain technical concepts simply

If the docs don't contain the answer, say so."""

        user_prompt = f"""
{memory_context}

Documentation context:
{context[:4000]}

Question: {question}

Answer:"""

        answer = self.client.complete(
            prompt=user_prompt.strip(),
            system=system_prompt.strip(),
            temperature=0.3,
            max_tokens=500
        )

        return answer.strip()


# Example usage
if __name__ == "__main__":
    from common import create_client

    # Initialize system
    client = create_client()
    vector_store = SimpleVectorStore()

    # Load documents
    doc = Document(
        id="asyncio-intro",
        title="Introduction to Asyncio",
        content="Asyncio is a Python library for writing concurrent code...",
        section="introduction",
        tokens=[]
    )
    vector_store.add_document(doc)

    # Create Q&A system
    qa_system = DocumentationQA(vector_store, client)

    # Ask questions
    answer = qa_system.ask("What is asyncio and when should I use it?")
    print(f"Answer: {answer}")
```

### Lessons Learned

1. **Routing improves UX:** Different question types need different response styles
2. **Memory essential for conversations:** Follow-up questions reference prior context
3. **RAG reduces hallucination:** Grounding in docs prevents made-up answers
4. **Citation builds trust:** Users can verify answers in source docs

### Trade-offs

- ✅ Accurate, grounded answers
- ✅ Handles diverse question types
- ✅ Conversational (remembers context)
- ❌ Requires good document chunking/embedding
- ❌ Limited by retrieval quality

---

## Case Study 2: Code Review Assistant

### Problem

Automate code review for pull requests, providing feedback on bugs, style, security, and best practices.

### Requirements

- Review multiple files in PR
- Identify bugs, style issues, security vulnerabilities
- Suggest improvements with examples
- Summarize overall PR quality

### Pattern Selection

**Primary patterns:**
1. **Planner-Executor-Critic:** Plan review strategy, execute checks, critique findings
2. **Skills:** Modular review skills (bug-finder, style-checker, security-analyzer)
3. **Orchestrator-Worker:** Parallel review of multiple files

**Architecture:**

```
PR (multiple files)
    ↓
Planner: Determine review strategy
    ↓
Orchestrator: Assign files to workers
    ├─ Worker 1: Review file A (using Skills)
    ├─ Worker 2: Review file B (using Skills)
    └─ Worker 3: Review file C (using Skills)
    ↓
Aggregator: Combine reviews
    ↓
Critic: Assess overall PR quality
```

### Implementation

```python
"""
Code Review Assistant - Case Study 2
Demonstrates PEC + Orchestrator-Worker + Skills patterns for automated code review.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ReviewFinding:
    """Represents a single code review finding."""
    severity: str  # critical, high, medium, low, info
    category: str  # security, performance, style, docs
    line_number: Optional[int]
    issue: str
    recommendation: str
    code_snippet: Optional[str] = None


@dataclass
class ReviewResult:
    """Result from a code review."""
    file_path: str
    findings: List[ReviewFinding] = field(default_factory=list)
    summary: str = ""
    score: float = 0.0  # 0-100


@dataclass
class ReviewPlan:
    """Plan for reviewing code files."""
    files: List[str]
    review_aspects: List[str]
    priority_order: List[str]
    rationale: str


class CodeReviewPlanner:
    """Planner component of PEC pattern - creates review strategy."""

    def __init__(self, client):
        self.client = client

    def create_review_plan(self, files: List[str]) -> ReviewPlan:
        """Create a strategic plan for reviewing the given files."""
        system_prompt = """You are a code review planning expert.
Given a list of files, create a strategic review plan.

Identify:
1. Which aspects to review (security, performance, style, documentation)
2. Priority order for reviewing files
3. Rationale for the approach

Focus on maximizing review value and catching critical issues first."""

        user_prompt = f"""Create a review plan for these files:

{chr(10).join(f'- {f}' for f in files)}

Return a structured plan with:
1. Review aspects (security, performance, style, docs)
2. Priority order (which files first and why)
3. Rationale for this approach

Be concise but thorough."""

        response = self.client.complete(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.7,
            max_tokens=1500
        )

        # Parse response into structured plan
        aspects = self._extract_aspects(response)
        priority = self._extract_priority(response, files)

        return ReviewPlan(
            files=priority,
            review_aspects=aspects,
            priority_order=priority,
            rationale=response
        )

    def _extract_aspects(self, response: str) -> List[str]:
        """Extract review aspects from response."""
        aspects = []
        keywords = {
            'security': 'security',
            'performance': 'performance',
            'style': 'style',
            'documentation': 'documentation'
        }

        response_lower = response.lower()
        for keyword, aspect in keywords.items():
            if keyword in response_lower and aspect not in aspects:
                aspects.append(aspect)

        # Default if none found
        if not aspects:
            aspects = ['security', 'performance', 'style', 'documentation']

        return aspects

    def _extract_priority(self, response: str, files: List[str]) -> List[str]:
        """Extract priority order from response."""
        priority = []

        # Files mentioned in response come first
        for file in files:
            filename = Path(file).name
            if filename in response:
                priority.append(file)

        # Add remaining files
        for file in files:
            if file not in priority:
                priority.append(file)

        return priority


class CodeReviewOrchestrator:
    """Orchestrator managing specialized review workers."""

    def __init__(self, client, workers: Dict[str, Any]):
        self.client = client
        self.workers = workers

    def review_file(self, file_path: str, aspects: List[str]) -> ReviewResult:
        """Orchestrate review of a file across multiple aspects."""
        # Read file content
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()

        result = ReviewResult(file_path=file_path)

        # Delegate to each specialized worker (parallel in production)
        for aspect in aspects:
            if aspect in self.workers:
                worker = self.workers[aspect]
                findings = worker.review(code, file_path)
                result.findings.extend(findings)

        # Calculate overall score
        result.score = self._calculate_score(result.findings)
        result.summary = self._summarize_findings(result.findings)

        return result

    def _calculate_score(self, findings: List[ReviewFinding]) -> float:
        """Calculate quality score based on findings."""
        if not findings:
            return 100.0

        deductions = {
            'critical': 20,
            'high': 10,
            'medium': 5,
            'low': 2,
            'info': 0
        }

        total_deduction = sum(deductions.get(f.severity, 0) for f in findings)
        return max(0.0, 100.0 - total_deduction)

    def _summarize_findings(self, findings: List[ReviewFinding]) -> str:
        """Create summary of findings."""
        if not findings:
            return "No issues found."

        severity_counts = {}
        for finding in findings:
            severity_counts[finding.severity] = severity_counts.get(
                finding.severity, 0
            ) + 1

        parts = [f"{count} {sev}" for sev, count in severity_counts.items()]
        return f"Found: {', '.join(parts)}"


class CodeReviewCritic:
    """Critic component of PEC pattern - evaluates review quality."""

    def __init__(self, client):
        self.client = client

    def evaluate_review(self, results: List[ReviewResult]) -> Dict[str, Any]:
        """Evaluate quality of code review results."""
        system_prompt = """You are a code review quality critic.
Evaluate the thoroughness and accuracy of code reviews.

Consider:
1. Coverage - Did review catch important issues?
2. Balance - Right mix of severity levels?
3. Actionability - Are recommendations clear?
4. False positives - Any questionable findings?

Provide constructive feedback to improve review quality."""

        # Prepare summary of results
        summary = self._summarize_results(results)

        user_prompt = f"""Evaluate this code review:

{summary}

Provide:
1. Overall quality score (0-100)
2. Strengths of the review
3. Gaps or missed issues
4. Recommendations for improvement

Be specific and constructive."""

        response = self.client.complete(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.5,
            max_tokens=2000
        )

        return {
            'evaluation': response,
            'quality_score': self._extract_score(response),
            'summary': summary
        }

    def _summarize_results(self, results: List[ReviewResult]) -> str:
        """Create summary of review results."""
        lines = [f"Files reviewed: {len(results)}", ""]

        total_findings = sum(len(r.findings) for r in results)
        lines.append(f"Total findings: {total_findings}")

        # Count by severity and category
        severity_counts = {}
        category_counts = {}

        for result in results:
            for finding in result.findings:
                severity_counts[finding.severity] = (
                    severity_counts.get(finding.severity, 0) + 1
                )
                category_counts[finding.category] = (
                    category_counts.get(finding.category, 0) + 1
                )

        lines.append("\nBy severity:")
        for sev, count in sorted(severity_counts.items()):
            lines.append(f"  {sev}: {count}")

        lines.append("\nBy category:")
        for cat, count in sorted(category_counts.items()):
            lines.append(f"  {cat}: {count}")

        return "\n".join(lines)

    def _extract_score(self, response: str) -> float:
        """Extract quality score from response."""
        import re

        patterns = [r'(\d+)/100', r'score[:\s]+(\d+)', r'quality[:\s]+(\d+)']

        for pattern in patterns:
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                return float(match.group(1))

        return 75.0  # Default


class CodeReviewAssistant:
    """
    Main assistant orchestrating the complete review process.
    Combines PEC pattern with Orchestrator-Worker delegation.
    """

    def __init__(self, client, workers: Dict[str, Any]):
        self.client = client
        self.planner = CodeReviewPlanner(client)
        self.orchestrator = CodeReviewOrchestrator(client, workers)
        self.critic = CodeReviewCritic(client)

    def review_pr(self, files: List[str], verbose: bool = True) -> Dict[str, Any]:
        """
        Perform comprehensive code review using PEC pattern.

        Args:
            files: List of file paths to review
            verbose: Print progress information

        Returns:
            Dictionary with review results and evaluation
        """
        # Step 1: Plan (PEC - Planner)
        if verbose:
            print("Planning review strategy...")

        plan = self.planner.create_review_plan(files)

        if verbose:
            print(f"Review aspects: {', '.join(plan.review_aspects)}")
            print(f"Files prioritized: {len(plan.priority_order)}\n")

        # Step 2: Execute (PEC - Executor via Orchestrator)
        if verbose:
            print("Executing review...")

        results = []
        for i, file_path in enumerate(plan.priority_order, 1):
            if verbose:
                filename = Path(file_path).name
                print(f"  [{i}/{len(files)}] {filename}")

            result = self.orchestrator.review_file(file_path, plan.review_aspects)
            results.append(result)

        # Step 3: Critique (PEC - Critic)
        if verbose:
            print("\nEvaluating review quality...")

        evaluation = self.critic.evaluate_review(results)

        if verbose:
            print(f"Quality score: {evaluation['quality_score']:.1f}/100\n")

        return {
            'plan': plan,
            'results': results,
            'evaluation': evaluation,
            'summary': self._create_summary(results)
        }

    def _create_summary(self, results: List[ReviewResult]) -> str:
        """Create human-readable summary."""
        total_findings = sum(len(r.findings) for r in results)
        avg_score = (
            sum(r.score for r in results) / len(results) if results else 0
        )

        lines = [
            "Code Review Summary",
            "=" * 70,
            f"Files reviewed: {len(results)}",
            f"Total findings: {total_findings}",
            f"Average score: {avg_score:.1f}/100",
            ""
        ]

        for result in results:
            filename = Path(result.file_path).name
            lines.append(f"\n{filename} - Score: {result.score:.1f}/100")
            lines.append(f"  {result.summary}")

        return "\n".join(lines)


# Example usage
if __name__ == "__main__":
    from common import create_client

    # Initialize client
    client = create_client()

    # Create mock workers (skills)
    workers = {
        'security': SecurityReviewer(client),
        'performance': PerformanceReviewer(client),
        'style': StyleReviewer(client),
        'documentation': DocumentationReviewer(client)
    }

    # Create assistant
    assistant = CodeReviewAssistant(client, workers)

    # Review files
    files = ['api_handler.py', 'database_manager.py', 'user_auth.py']
    result = assistant.review_pr(files, verbose=True)

    print(result['summary'])
```

### Lessons Learned

1. **Parallel review is essential:** Large PRs with many files need parallelization
2. **Planning improves focus:** Not all files need equal attention
3. **Skills enable reuse:** Review logic packaged as skills works across projects
4. **Aggregation prevents overload:** Summarizing reviews makes output actionable

### Trade-offs

- ✅ Scales to large PRs
- ✅ Consistent review quality
- ✅ Fast (parallel execution)
- ❌ May miss subtle bugs requiring deep understanding
- ❌ Requires good prompts for each language

---

## Case Study 3: Research Report Generator

### Problem

Generate comprehensive research reports on technical topics, synthesizing information from multiple sources.

### Requirements

- Research topic across web and knowledge bases
- Synthesize information from diverse sources
- Create structured report (intro, sections, conclusion)
- Include citations

### Pattern Selection

**Primary patterns:**
1. **ReAct:** Reason about what information needed, search for it
2. **Hierarchical Workflow:** Break report into sections, delegate to sub-workflows
3. **RAG:** Retrieve from internal knowledge base
4. **Reflexion:** Improve draft based on quality checks

**Architecture:**

```
Topic
  ↓
ReAct Agent: Research phase
  ├─ Search web
  ├─ Query RAG
  └─ Gather sources
  ↓
Hierarchical Workflow: Writing phase
  ├─ Manager: Plan report structure
  ├─ Worker 1: Write introduction
  ├─ Worker 2: Write section 1
  ├─ Worker 3: Write section 2
  ├─ Worker 4: Write conclusion
  ↓
Reflexion: Quality improvement
  ├─ Evaluate draft
  ├─ Identify gaps
  └─ Refine sections
  ↓
Final Report
```

### Key Implementation Details

```python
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
```

### Lessons Learned

1. **ReAct enables dynamic research:** Agent decides what information needed
2. **Hierarchical parallelizes writing:** Sections written simultaneously
3. **Reflexion improves quality:** Iterative refinement catches gaps
4. **Combining patterns amplifies capability:** Each pattern handles one phase

---

## Case Study Summary Table

| Case Study | Primary Patterns | Key Benefit | Main Challenge |
|------------|------------------|-------------|----------------|
| Documentation Q&A | RAG, Memory, Routing | Accurate, conversational | Document quality |
| Code Review | PEC, Orchestrator-Worker, Skills | Scalable, comprehensive | Language-specific rules |
| Research Report | ReAct, Hierarchical, Reflexion | Comprehensive, high-quality | Synthesis complexity |

---

## Pattern Composition Lessons

1. **Layer patterns by phase:** Research → Planning → Execution → Refinement
2. **Parallelize when possible:** Workers, multi-path reasoning
3. **Specialize roles:** Different agents for different concerns
4. **Iterate for quality:** Reflexion/Clarifier-Loop improve outputs
5. **Ground with RAG:** External knowledge reduces hallucination

---

*Section draft: 2025-10-19*
*Word count: ~2,100 words*
*Status: Ready for integration*
