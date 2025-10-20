# prompt-workflow-systems-research-plan.md
## Goal
Produce a comprehensive, educational guide titled **“Prompt-Driven Agent Workflows”** that teaches the design of LLM-based agent systems by *example*, moving from concrete to abstract ideas.  
The guide will combine **explanations**, **code or pseudo-code snippets**, **worked examples**, and **patterns** derived from verified research and engineering sources.

---

## 1. Research Context
### 1.1 Core Sources (must be read or summarized with direct links)
Use the following as starting anchors:

1. *Yu et al., 2025 — A Survey on Agent Workflow – Status and Future*  
   https://arxiv.org/pdf/2508.01186
2. *Anthropic (2024) – Building Effective Agents*  
   https://www.anthropic.com/research/building-effective-agents
3. *LangChain Blog (2025) – How to Think About Agent Frameworks*  
   https://blog.langchain.com/how-to-think-about-agent-frameworks
4. *PromptingGuide.ai – LLM Agents*  
   https://www.promptingguide.ai/research/llm-agents
5. *AutoGen (Microsoft Research, 2023–2024)*  
   https://github.com/microsoft/autogen
6. *LlamaIndex – Agentic Document Workflows*  
   https://docs.llamaindex.ai/en/stable/module_guides/agentic/index.html
7. *Haystack Agents Documentation*  
   https://docs.haystack.deepset.ai/docs/agents
8. *Prompt Engineering Guide*  
   https://www.promptingguide.ai
9. *Anthropic Skills Announcement (2025)*  
   https://www.anthropic.com/news/introducing-claude-skills
10. *Evaluation Survey on LLM Agents (2025)*  
    https://arxiv.org/pdf/2508.01186 (appendix on benchmarks)

Then expand by retrieving **5–7 additional academic or engineering sources** that deepen any missing areas:
- memory and persistence in agents
- orchestration frameworks (LangGraph, CrewAI, Semantic Kernel, etc.)
- design patterns (planner–executor–critic, reactive vs deliberative)
- educational examples or tutorials for workflow design.

**Additionally, research prompt patterns and document them using the Gang-of-Four (GoF) pattern format:**
- Each pattern should follow the GoF structure:
  - **Pattern Name and Classification**
  - **Intent:** what problem does the pattern solve?
  - **Also Known As:** alternate names
  - **Motivation:** scenario illustrating the problem
  - **Applicability:** when to use this pattern
  - **Structure:** diagram or pseudocode showing components
  - **Participants:** key roles/components and their responsibilities
  - **Collaborations:** how participants work together
  - **Consequences:** trade-offs, benefits, and drawbacks
  - **Implementation:** techniques, pitfalls, language-specific issues
  - **Sample Code:** concrete example in Markdown/YAML/Python
  - **Known Uses:** real-world examples
  - **Related Patterns:** connections to other patterns
- Sources to explore:
  - Academic papers on prompt engineering patterns
  - Industry blogs (OpenAI, Anthropic, Google DeepMind)
  - Prompt pattern catalogs and repositories
  - Practical pattern implementations in production systems

Each new source must be cited with a working link.

---

## 2. Deliverable Overview
Create a single Markdown document **“Prompt-Driven Agent Workflows: A Guide for Developers and Researchers”** that reads as a progressive tutorial.

### Structure Outline
1. **Introduction**
   - What are prompt-driven systems  
   - Why “workflow” instead of single-prompt automation  
   - Relation to human workflows and software pipelines  
   - Short literature grounding (1 paragraph per key source)

2. **Core Concepts by Example**
   - Minimal single-prompt task (temperature = 0.1, deterministic reasoning)  
   - From prompt → loop → state machine  
   - First “agent” built by chaining prompts (planner → executor → critic)

3. **Building Blocks**
   - Roles: Planner, Clarifier, Coder, Reviewer, Summarizer  
   - Example YAML/Markdown prompt packs (use the `md-agent-starter` style)  
   - Input/Output contracts and JSON enforcement  
   - Ambiguity policy (when to ask vs assume)

4. **Patterns and Architectures**
   - Linear, branching, and graph workflows  
   - Event-driven orchestration (LangGraph example)  
   - Prompt-first vs code-first trade-offs  
   - Multi-agent collaboration (AutoGen patterns)

5. **Advanced Concepts**
   - Memory: short-term vs long-term (vector stores / checkpoints)  
   - Tool use and retrieval integration (RAG)  
   - Evaluation and self-critique loops  
   - Human-in-the-loop and safety guardrails  
   - Scaling considerations (parallelism, cost, latency)

6. **Design Patterns Catalog (GoF-Format)**
   Each pattern documented with the full GoF structure:
   - Pattern Name and Classification
   - Intent
   - Motivation (scenario)
   - Applicability
   - Structure (diagram/pseudocode)
   - Participants and Collaborations
   - Consequences
   - Implementation notes
   - Sample Code
   - Known Uses
   - Related Patterns

   **Patterns to document:**
   - Planner-Executor-Critic
   - Clarifier-Loop
   - Reactive vs Deliberative Agents
   - Modular Prompt Packs (à la Anthropic Skills)
   - YAML/Markdown schema driven systems (document agents)
   - Chain-of-Thought prompting
   - ReAct (Reasoning + Acting)
   - Self-Consistency
   - Tree-of-Thoughts

7. **Case Studies**
   - Educational toy: building a Vision/Feature generator
   - Research pipeline orchestrator
   - Code-review agent example
   - Enterprise doc assistant with dependencies and validation
   - Each case study should reference applicable patterns from the catalog

8. **Evaluation and Benchmarking**
   - Accuracy, consistency, and throughput metrics  
   - Comparison of frameworks (LangGraph, LlamaIndex, Haystack, AutoGen)  
   - When to measure what (cite Evaluation Survey 2025)

9. **Future Directions**
   - Declarative agent DSLs  
   - Cross-model coordination  
   - Meta-prompt optimization  
   - Open challenges (safety, autonomy, cost)

10. **Appendices**
    - Prompt templates (system/role)
    - YAML schemas for examples
    - Pattern Quick Reference (table: pattern name → intent → when to use)
    - Recommended reading list with verified URLs

---

## 3. Writing Guidelines
- **Tone:** educational, tutorial-like, concise but precise.  
- **Citation policy:** every factual or comparative statement must end with a verifiable link.  
- **Example style:** prefer small self-contained examples in Markdown or pseudo-Python.  
- **Progression:** each section builds conceptually on the previous.  
- **Reproducibility:** ensure all code or YAML blocks can be run as-is or trivially adapted.

---

## 4. Workflow for Generation
1. **Gather Sources.**
   Retrieve, summarize, and cite all materials above.
   - **Output:** `/research/01-sources-gathered.md` (annotated list of all sources with summaries and URLs)
   - **Output:** `/research/01a-prompt-patterns-research.md` (identified prompt patterns from literature with preliminary categorization)

2. **Synthesize Outline.**
   Validate section order by difficulty progression.
   - **Output:** `/research/02-validated-outline.md` (section-by-section progression with rationale)

3. **Draft by Layer.**
   a. Create each section as a self-contained Markdown file.
   b. Include local examples and explanations.
   c. Verify factual claims with link references.
   - **Output:** `/research/03-section-drafts/` (individual .md files per section: intro.md, core-concepts.md, building-blocks.md, etc.)
   - **Output:** `/research/03a-patterns-gof-formatted/` (each pattern documented in full GoF format as separate .md file)

4. **Assemble Final Guide.**
   Merge all sections, add cross-links, generate table of contents.
   - **Output:** `/research/04-assembled-guide.md` (merged draft before quality pass)

5. **Quality Pass.**
   Check completeness, factuality, and link validity.
   - **Output:** `/research/05-quality-report.md` (verification log: broken links, missing citations, gaps)

6. **Deliverables.**
   - `/guide/prompt-driven-agent-workflows.md` (main text)
   - `/guide/examples/` (example YAML, prompts, CLI scripts)
   - `/guide/bibliography.md` (citations with URLs)

---

## 5. Output Requirements
When executed, produce:
- A polished, long-form Markdown guide (~15 000–25 words).  
- All citations inline with functioning hyperlinks.  
- Example snippets fully runnable or logically consistent.  
- Summary table comparing frameworks (LangGraph, AutoGen, LlamaIndex, Haystack).  
- Appendices containing prompt templates and YAML schemas.

---

## 6. Evaluation Criteria
| Criterion | Description |
|------------|--------------|
| **Accuracy** | Every claim linked to a reliable source. |
| **Pedagogical flow** | Concepts build from concrete → abstract. |
| **Practical value** | Contains runnable examples, not theory only. |
| **Coverage** | Includes patterns, orchestration, evaluation, and future trends. |
| **Readability** | Uses plain English and minimal jargon. |

---

## 7. Output Format for Claude Code
When this plan is executed inside Claude Code, instruct the model:

```
SYSTEM: You are a technical writer and AI engineer.
USER: Follow the plan in prompt-workflow-systems-research-plan.md.
Produce all deliverables in /guide/*.md with verified citations.
```

Do **not** hallucinate; if information is uncertain, mark it and flag “needs-verification”.

---

*End of plan.*
