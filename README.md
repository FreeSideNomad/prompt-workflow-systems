# Prompt-Driven Agent Workflows: A Comprehensive Guide

**Version 1.0** | **October 2025** | **65,000+ words** | **15 Patterns** | **3 Case Studies**

A comprehensive educational guide to designing, implementing, and optimizing prompt-driven agent workflows using Large Language Models.

**Self-Contained Edition:** All 15 patterns are now fully documented inline in the Master Guide, making it ready for epub/PDF distribution without external dependencies.

---

## 🚀 Quick Start

**New to agent workflows?** Start here:

1. Read the [**Master Guide**](./research/04-assembled-guide-MASTER.md) - completely self-contained with all patterns inline
2. Build your first workflow in **Section 2: Core Concepts** (within the Master Guide)
3. Explore **Complete Pattern Catalog** (Section 4a in Master Guide) - all 15 patterns fully documented

**Looking for specific patterns?** All documented inline in the Master Guide (Section 4a):
- **Chain-of-Thought** - Step-by-step reasoning
- **ReAct** - Reasoning + Tool use
- **Planner-Executor-Critic** - Multi-role workflows
- **Vector Store RAG** - Knowledge retrieval
- Plus 11 more patterns with full GoF documentation

---

## 📚 What's Inside

### **Foundation**
- **Introduction:** What are prompt-driven workflows and why they matter
- **Core Concepts:** Build 3 workflows from scratch (single prompt → loop → multi-agent)
- **Building Blocks:** Roles, Skills, Contracts, Ambiguity handling

### **Patterns** (15 Total)
**Reasoning (5):** Chain-of-Thought • ReAct • Tree-of-Thoughts • Self-Consistency • Reflexion

**Orchestration (6):** Planner-Executor-Critic • Sequential Workflow • Prompt Chaining • Orchestrator-Worker • Hierarchical Workflow • Routing

**Capability (4):** Memory Patterns • Vector Store RAG • Clarifier-Loop • Modular Prompt Packs

### **Practice**
- **Advanced Concepts:** Pattern composition, error handling, human-in-the-loop, observability
- **Case Studies:** Documentation Q&A, Code Review Assistant, Research Report Generator
- **Evaluation:** Metrics, benchmarking, A/B testing, QA practices

### **Future**
- **Emerging Trends:** Multi-modal agents, learned optimization, formal verification
- **Open Challenges:** Long-horizon planning, robustness, evaluation
- **What to Watch:** Research frontiers and promising capabilities

---

## 📖 Documentation Structure

```
/research/
├── 04-assembled-guide-MASTER.md    # 📘 Complete self-contained guide (11,000+ lines)
│                                   # Includes ALL patterns inline (Section 4a)
├── 04a-pattern-catalog-complete.md # 📦 Pattern catalog source (also in MASTER)
├── 05-quality-report.md             # ✅ Quality assessment
├── 01-sources-gathered.md           # 📚 19 source summaries
├── 01a-prompt-patterns-research.md  # 🔍 41 patterns cataloged
├── 02-validated-outline.md          # ✓ Validated structure
│
├── 03a-patterns-gof-formatted/      # 📁 15 Pattern source files
│   ├── 01-chain-of-thought.md
│   ├── 02-react.md
│   ├── ... (13 more patterns)
│   └── 15-hierarchical-workflow.md
│   Note: All patterns are now in MASTER guide (Section 4a)
│
└── 03-section-drafts/               # 📁 9 Guide section sources
    ├── 01-introduction.md
    ├── 02-core-concepts-by-example.md
    ├── ... (7 more sections)
    └── 09-appendices.md

/sources/                            # 📁 Academic papers (PDFs + markdown)
/scripts/                            # 🛠️ Utility scripts
```

---

## 🎯 Who This Is For

**Primary Audience:**
- Software engineers building LLM applications
- AI researchers exploring agent architectures
- Technical leaders evaluating agentic systems

**Prerequisites:**
- Basic understanding of LLMs and prompting
- Familiarity with Python (for code examples)
- Software engineering fundamentals helpful

**You'll Learn:**
- How to design reliable, maintainable agent workflows
- 15 battle-tested patterns with working implementations
- When to use which pattern (and when not to)
- How to compose patterns into sophisticated systems
- Best practices from research and industry

---

## 🏗️ Pattern Highlights

### Chain-of-Thought (CoT)
```
Question → "Think step-by-step" → Reasoning Steps → Answer
```
**Best for:** Math, logic, multi-step reasoning
**Benefit:** 10-50% accuracy improvement on complex problems

### ReAct (Reasoning + Acting)
```
Task → Thought → Action → Observation → Thought → Action → ...
```
**Best for:** Tasks requiring tools (search, APIs, calculators)
**Benefit:** Adaptive tool use based on reasoning

### Planner-Executor-Critic (PEC)
```
Goal → Plan → Execute → Critique → Refine → Output
```
**Best for:** Complex tasks requiring strategic planning
**Benefit:** Separation of concerns, iterative improvement

### Vector Store RAG
```
Query → Embed → Search → Retrieve Docs → LLM(Query + Docs) → Answer
```
**Best for:** Knowledge-intensive tasks
**Benefit:** Grounded answers, reduced hallucination

[**See all 15 patterns in the Master Guide →**](./research/04-assembled-guide-MASTER.md#complete-pattern-catalog-section-4a)

---

## 💻 Code Examples

All patterns include working Python implementations using:
- **Anthropic Claude** (claude-sonnet-4-5)
- **LangChain** (composable components)
- **LangGraph** (stateful workflows)

Example: Simple PEC workflow

```python
class PECWorkflow:
    def execute(self, goal: str) -> str:
        # Plan
        plan = self.planner.plan(goal)

        # Execute
        output = self.executor.execute(plan)

        # Critique and refine
        for _ in range(3):
            critique = self.critic.evaluate(output)
            if critique["score"] >= 8:
                break
            output = self.executor.refine(output, critique)

        return output
```

---

## 📊 Project Metrics

- **Total Words:** ~64,000
- **Patterns Documented:** 15/15 (100%)
- **Guide Sections:** 9/9 (100%)
- **Case Studies:** 3 detailed implementations
- **Academic Sources:** 19 papers and frameworks
- **Code Examples:** 100+ working implementations

---

## 🗺️ Reading Paths

### Path 1: Sequential (Beginners)
1. Read [Master Guide](./research/04-assembled-guide-MASTER.md) sections 1-9 in order
2. Work through code examples hands-on
3. Implement one case study

### Path 2: Pattern-First (Experienced)
1. Browse [Pattern Index](./research/04-assembled-guide-MASTER.md#pattern-documentation-index)
2. Deep-dive into 3-5 relevant patterns
3. Review [Case Studies](./research/03-section-drafts/06-case-studies.md) for composition examples

### Path 3: Problem-Driven
1. Start with [Case Studies](./research/03-section-drafts/06-case-studies.md)
2. Find application similar to your use case
3. Explore referenced patterns and implementations

### Path 4: Reference Mode
1. Use [Pattern Quick Reference](./research/03-section-drafts/09-appendices.md#appendix-a-pattern-quick-reference)
2. Check [Glossary](./research/03-section-drafts/09-appendices.md#appendix-b-glossary)
3. Review [Framework Comparison](./research/03-section-drafts/09-appendices.md#appendix-c-framework-comparison)

---

## 🔬 Research Foundation

This guide synthesizes research from:

**Academic Papers:**
- Wei et al. (2022) - Chain-of-Thought Prompting
- Yao et al. (2022) - ReAct
- Yao et al. (2023) - Tree of Thoughts
- Lewis et al. (2020) - Retrieval-Augmented Generation
- White et al. (2023) - Prompt Pattern Catalog
- Yu et al. (2025) - Agent Workflow Memory

**Industry Frameworks:**
- Anthropic (Claude, Skills, Building Effective Agents)
- LangChain & LangGraph
- AutoGen (Microsoft Research)
- CrewAI

[**See full references →**](./research/04-assembled-guide-MASTER.md#key-references)

---

## 🛠️ Setup

```bash
# Clone or download
git clone <repo-url>
cd prompt-workflow-systems

# Install dependencies (optional - for running examples)
python3 -m venv venv
source venv/bin/activate
pip install anthropic langchain langchain-anthropic langgraph

# Set API key
export ANTHROPIC_API_KEY=your_key_here

# Run example
python examples/pec_workflow.py
```

---

## 🤝 Contributing

This guide is designed for community growth. Ways to contribute:

1. **Report Issues:** Unclear sections, errors, outdated info
2. **Suggest Patterns:** New patterns emerging from research
3. **Share Case Studies:** Real-world applications
4. **Improve Examples:** Better code, more frameworks
5. **Translate:** Multi-language support

[**Contribution Guidelines →**](./research/03-section-drafts/09-appendices.md#appendix-g-contributing-to-this-guide)

---

## 📜 License

Educational resource synthesizing community knowledge. Code examples provided for learning purposes.

**Citation:**
```
Prompt-Driven Agent Workflows: A Comprehensive Guide (v1.0)
October 2025
https://github.com/your-repo/prompt-workflow-systems
```

---

## 🎓 Acknowledgments

Built on foundational work by researchers at:
- Stanford NLP, Princeton, Microsoft Research, DeepMind, Anthropic, OpenAI

Thanks to open-source community contributors to:
- LangChain, LangGraph, AutoGen, CrewAI

Special thanks to all researchers and practitioners advancing the field of LLM-based agent systems.

---

## 🚀 Get Started Now

Ready to build your first agent workflow?

1. **[Read the Introduction](./research/04-assembled-guide-MASTER.md#section-1-introduction)**
2. **[Build a Workflow](./research/03-section-drafts/02-core-concepts-by-example.md)**
3. **[Explore Patterns](./research/03a-patterns-gof-formatted/)**

Questions? Check the [**Appendices**](./research/03-section-drafts/09-appendices.md) for glossary, FAQs, and troubleshooting.

---

**Last Updated:** 2025-10-19
**Version:** 1.0
**Status:** ✅ Complete and ready for use

*Happy building! 🎉*
