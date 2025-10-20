#!/usr/bin/env python3
"""
Script to replace placeholders one by one with exact matching.
"""

def read_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def write_file(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# File paths
MASTER = '/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md'
DRAFTS = '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts'

# Define all the exact placeholders
replacements = [
    {
        'name': 'Section 2: Core Concepts',
        'placeholder': """*[Full section content from 02-core-concepts-by-example.md]*

[Content includes: Minimal single-prompt task, Prompt loop with state, Multi-agent PEC system]

**Key Takeaways:**
- Start simple, add complexity gradually
- Explicit state management aids debugging
- Multi-agent systems enable specialization
- Patterns introduced: CoT, Reflexion, PEC

**Next:** Section 3 formalizes concepts into reusable building blocks.""",
        'file': f'{DRAFTS}/02-core-concepts-by-example.md'
    },
    {
        'name': 'Section 4: Patterns',
        'placeholder': """*[Full section content from 04-patterns-and-architectures.md]*

[Content includes: Pattern classification, 15 pattern overviews, Selection guide, Composition strategies]

**Patterns Covered:**

**Reasoning (5):** Chain-of-Thought, Tree-of-Thoughts, Self-Consistency, ReAct, Reflexion

**Orchestration (6):** Planner-Executor-Critic, Sequential Workflow, Prompt Chaining, Orchestrator-Worker, Hierarchical Workflow, Routing

**Capability (4):** Memory Patterns, Vector Store RAG, Clarifier-Loop, Skills

**Key Takeaways:**
- Choose patterns based on task requirements
- Compose patterns for complex workflows
- Start with simple patterns, escalate as needed

**Next:** Section 5 covers advanced composition and production readiness.""",
        'file': f'{DRAFTS}/04-patterns-and-architectures.md'
    },
    {
        'name': 'Section 5: Advanced Concepts',
        'placeholder': """*[Full section content from 05-advanced-concepts.md]*

[Content includes: Pattern composition, Error handling, Human-in-the-loop, Observability, Performance optimization]

**Key Takeaways:**
- Compose patterns via nesting, sequencing, parallelization
- Implement retries, circuit breakers, validation fallbacks
- Integrate HITL at decision points
- Log execution, track metrics, enable debugging
- Optimize via parallelization, caching, smart model routing

**Next:** Section 6 demonstrates patterns in real applications.""",
        'file': f'{DRAFTS}/05-advanced-concepts.md'
    },
    {
        'name': 'Section 6: Case Studies',
        'placeholder': """*[Full section content from 06-case-studies.md]*

[Content includes: 3 complete case studies with implementations]

**Case Studies:**
1. **Documentation Q&A:** RAG + Memory + Routing
2. **Code Review Assistant:** PEC + Orchestrator-Worker + Skills
3. **Research Report Generator:** ReAct + Hierarchical + Reflexion

**Key Takeaways:**
- Patterns compose to solve complex real-world problems
- Layer patterns by phase (research → planning → execution → refinement)
- Parallelize for performance, specialize roles for quality

**Next:** Section 7 covers evaluation and benchmarking.""",
        'file': f'{DRAFTS}/06-case-studies.md'
    },
    {
        'name': 'Section 7: Evaluation',
        'placeholder': """*[Full section content from 07-evaluation-benchmarking.md]*

[Content includes: Metrics, Benchmarking strategies, A/B testing, QA practices]

**Key Metrics:**
- Success rate, Quality scores, Latency, Cost

**Key Takeaways:**
- Measure multiple dimensions (not just accuracy)
- Benchmark components AND end-to-end
- A/B test workflow changes
- Automate regression testing
- Use evaluation frameworks (LangSmith)

**Next:** Section 8 explores future directions.""",
        'file': f'{DRAFTS}/07-evaluation-benchmarking.md'
    },
    {
        'name': 'Section 9: Appendices',
        'placeholder': """*[Full section content from 09-appendices.md]*

[Content includes: Pattern quick reference, Glossary, Framework comparison, Pitfalls, Setup, Resources, Contribution guide]

**Includes:**
- **Appendix A:** Pattern Quick Reference Table
- **Appendix B:** Glossary of Terms
- **Appendix C:** Framework Comparison (LangChain/LangGraph/AutoGen/CrewAI)
- **Appendix D:** Common Pitfalls and Solutions
- **Appendix E:** Setup and Installation
- **Appendix F:** Additional Resources
- **Appendix G:** Contributing to This Guide
- **Appendix H:** Pattern Composition Cheat Sheet
- **Appendix I:** Version History""",
        'file': f'{DRAFTS}/09-appendices.md'
    }
]

def main():
    # Read master
    print("Reading master guide...")
    content = read_file(MASTER)

    # Process each replacement
    count = 0
    for r in replacements:
        print(f"\nProcessing: {r['name']}")

        # Check if placeholder exists
        if r['placeholder'] not in content:
            print(f"  ✗ Placeholder not found!")
            continue

        # Read section content
        section_content = read_file(r['file'])

        # Remove first line (section header) since it's already in master
        lines = section_content.split('\n')
        if lines[0].startswith('# Section'):
            section_content = '\n'.join(lines[1:]).strip()

        # Replace
        content = content.replace(r['placeholder'], section_content)
        count += 1
        print(f"  ✓ Replaced!")

    # Write back
    print(f"\nWriting updated master guide...")
    write_file(MASTER, content)

    # Report
    print(f"\n{'='*60}")
    print(f"✓ Replaced {count}/6 placeholders")
    print(f"✓ New line count: {len(content.split(chr(10)))}")

    # Check for remaining placeholders
    remaining = content.count('[Full section content')
    if remaining > 0:
        print(f"⚠ Warning: {remaining} placeholders still remain")
    else:
        print(f"✓ All placeholders successfully replaced!")
    print(f"{'='*60}")

if __name__ == '__main__':
    main()
