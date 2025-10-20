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
class DocumentationQA:
    """Documentation Q&A with RAG, memory, and routing."""

    def __init__(self, vector_store, client):
        self.vector_store = vector_store
        self.client = client
        self.memory = ConversationBufferMemory(max_messages=10)
        self.router = SemanticRouter(client)

        # Register routes
        self.router.add_route("factual", ["what is", "define", "explain"],
                               self.handle_factual)
        self.router.add_route("procedural", ["how to", "steps", "guide"],
                               self.handle_procedural)
        self.router.add_route("conceptual", ["why", "when should", "best practice"],
                               self.handle_conceptual)

    def handle_factual(self, question: str) -> str:
        """Handle factual questions with direct RAG."""
        # Retrieve relevant docs
        docs = self.vector_store.similarity_search(question, k=3)
        context = "\n\n".join(docs)

        # Add conversation history
        history = self.memory.get_context()

        prompt = f"""Answer this question using the provided documentation.
If the answer isn't in the docs, say so.

Conversation history:
{history}

Documentation:
{context}

Question: {question}

Answer (cite sources):"""

        return self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        ).content[0].text

    def handle_procedural(self, question: str) -> str:
        """Handle how-to questions with step-by-step workflow."""
        docs = self.vector_store.similarity_search(question, k=5)
        context = "\n\n".join(docs)

        prompt = f"""Create a step-by-step guide to answer this question.

Documentation:
{context}

Question: {question}

Step-by-step guide:
1."""

        return self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        ).content[0].text

    def handle_conceptual(self, question: str) -> str:
        """Handle conceptual questions with Chain-of-Thought."""
        docs = self.vector_store.similarity_search(question, k=4)
        context = "\n\n".join(docs)

        prompt = f"""Think through this conceptual question step-by-step.

Documentation:
{context}

Question: {question}

Think step-by-step:"""

        return self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}]
        ).content[0].text

    def ask(self, question: str) -> str:
        """Answer question with routing."""
        # Add to memory
        self.memory.add_message("user", question)

        # Route to handler
        answer = self.router.route(question)

        # Add answer to memory
        self.memory.add_message("assistant", answer)

        return answer


# Usage
qa = DocumentationQA(vector_store, client)

print(qa.ask("What is the rate limit for the API?"))
# Routes to: factual handler

print(qa.ask("How do I implement OAuth authentication?"))
# Routes to: procedural handler (step-by-step)

print(qa.ask("When should I use caching vs. batching?"))
# Routes to: conceptual handler (reasoning)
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
class CodeReviewAssistant:
    """Automated code review using PEC + Orchestrator-Worker."""

    def __init__(self, skills_registry, client):
        self.skills = skills_registry
        self.client = client

    def review_pr(self, files: List[Dict[str, str]]) -> Dict:
        """Review entire PR."""

        # Step 1: Plan review strategy (Planner)
        plan = self.plan_review(files)

        # Step 2: Execute reviews in parallel (Orchestrator-Worker)
        file_reviews = self.review_files_parallel(files)

        # Step 3: Aggregate results
        aggregate = self.aggregate_reviews(file_reviews)

        # Step 4: Critique overall quality (Critic)
        critique = self.critique_pr(aggregate)

        return {
            "plan": plan,
            "file_reviews": file_reviews,
            "summary": aggregate,
            "critique": critique
        }

    def plan_review(self, files: List[Dict]) -> str:
        """Plan review strategy based on file types."""
        file_summary = "\n".join([
            f"- {f['name']} ({f['language']}, {f['lines_changed']} lines)"
            for f in files
        ])

        prompt = f"""Plan a code review strategy for this PR:

Files:
{file_summary}

Create a review plan covering:
1. Priority files (based on risk/complexity)
2. Key areas to check (bugs, security, style, performance)
3. Language-specific concerns

Plan:"""

        return self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        ).content[0].text

    def review_files_parallel(self, files: List[Dict]) -> List[Dict]:
        """Review multiple files in parallel using workers."""
        import asyncio

        async def review_file(file_data):
            skill = self.skills.get("code_reviewer")
            prompt = skill.render(
                code=file_data["content"],
                language=file_data["language"]
            )

            response = await async_llm_call(prompt)
            return {
                "file": file_data["name"],
                "review": response
            }

        # Run reviews in parallel
        reviews = asyncio.run(asyncio.gather(*[
            review_file(f) for f in files
        ]))

        return reviews

    def aggregate_reviews(self, file_reviews: List[Dict]) -> str:
        """Combine individual file reviews into summary."""
        all_reviews = "\n\n".join([
            f"File: {r['file']}\n{r['review']}"
            for r in file_reviews
        ])

        prompt = f"""Summarize these code reviews:

{all_reviews}

Create a summary covering:
- Critical issues (must fix)
- Important issues (should fix)
- Suggestions (nice to have)
- Positive observations

Summary:"""

        return self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        ).content[0].text

    def critique_pr(self, summary: str) -> Dict:
        """Critique overall PR quality."""
        prompt = f"""Evaluate this PR based on the review summary:

{summary}

Provide:
1. Overall quality score (1-10)
2. Merge recommendation (approve/request changes/reject)
3. Key action items

Format as JSON."""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}]
        ).content[0].text

        return json.loads(response)


# Usage
assistant = CodeReviewAssistant(skills_registry, client)

pr_files = [
    {"name": "api.py", "language": "Python", "content": "...", "lines_changed": 150},
    {"name": "utils.py", "language": "Python", "content": "...", "lines_changed": 50},
    {"name": "test_api.py", "language": "Python", "content": "...", "lines_changed": 80}
]

review = assistant.review_pr(pr_files)
print(f"Score: {review['critique']['score']}/10")
print(f"Recommendation: {review['critique']['merge_recommendation']}")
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
class ResearchReportGenerator:
    """Generate research reports using ReAct + Hierarchical + Reflexion."""

    def generate(self, topic: str) -> str:
        # Phase 1: Research (ReAct)
        sources = self.research_phase(topic)

        # Phase 2: Plan structure (Hierarchical - Manager)
        structure = self.plan_report_structure(topic, sources)

        # Phase 3: Write sections (Hierarchical - Workers in parallel)
        sections = self.write_sections_parallel(structure, sources)

        # Phase 4: Assemble draft
        draft = self.assemble_report(sections)

        # Phase 5: Improve (Reflexion)
        final = self.improve_with_reflexion(draft, max_iterations=2)

        return final

    def research_phase(self, topic: str) -> List[str]:
        """Use ReAct to gather information."""
        agent = ReActAgent(tools=[SearchTool(), RAGTool(vector_store)])
        return agent.research(f"Gather comprehensive information on: {topic}")

    def plan_report_structure(self, topic: str, sources: List) -> Dict:
        """Plan report sections."""
        prompt = f"""Create an outline for a research report on: {topic}

Available sources: {len(sources)}

Outline with sections and key points:"""

        return llm(prompt)

    def write_sections_parallel(self, structure: Dict, sources: List) -> Dict:
        """Write sections in parallel (Hierarchical - Workers)."""
        # Each section written by a specialized worker
        tasks = [
            {"section": sec, "sources": sources}
            for sec in structure["sections"]
        ]

        return parallel_execute(self.write_section, tasks)

    def improve_with_reflexion(self, draft: str, max_iterations: int) -> str:
        """Improve draft through reflection."""
        current = draft

        for i in range(max_iterations):
            # Evaluate
            issues = llm(f"Identify gaps or issues in this report:\n{current}")

            if "no major issues" in issues.lower():
                break

            # Refine
            current = llm(f"Improve this report:\n{current}\n\nIssues: {issues}")

        return current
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
