#!/usr/bin/env python3
"""
Script to replace all 7 placeholder sections in the master guide with actual content.
"""

def read_file(path):
    """Read file and return contents."""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def write_file(path, content):
    """Write content to file."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def main():
    # Read master guide
    master_path = '/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md'
    master_content = read_file(master_path)

    # Define all replacements (placeholder to section content)
    replacements = [
        # 1. Section 1: Introduction (lines 72-81)
        {
            'old': """*[Full section content from 01-introduction.md]*

[Content includes: What are prompt-driven systems, Why workflows vs single-prompt, Relation to human workflows, Literature grounding, Guide structure, Design philosophy]

**Key Takeaways:**
- Workflows decompose complex tasks into manageable steps
- Mirrors human work organization (planning, execution, review)
- Grounded in academic research (CoT, ReAct, ToT) and industry practice

**Next:** Section 2 builds three workflows from scratch to introduce core concepts.""",
            'new_file': '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts/01-introduction.md'
        },
        # 2. Section 2: Core Concepts (lines 584-594)
        {
            'old': """*[Full section content from 02-core-concepts-by-example.md]*

[Content includes: Minimal single-prompt task, Prompt loop with state, Multi-agent PEC system]

**Key Takeaways:**
- Start simple, add complexity gradually
- Explicit state management aids debugging
- Multi-agent systems enable specialization
- Patterns introduced: CoT, Reflexion, PEC

**Next:** Section 3 formalizes concepts into reusable building blocks.""",
            'new_file': '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts/02-core-concepts-by-example.md'
        },
        # 3. Section 4: Patterns (lines 2750-2763)
        {
            'old': """*[Full section content from 04-patterns-and-architectures.md]*

[Content includes: Pattern classification, 15 pattern overviews, Selection guide, Composition strategies]

**Patterns Covered:**

**Reasoning (5):** Chain-of-Thought, Tree-of-Thoughts, Self-Consistency, ReAct, Reflexion

**Orchestration (6):** Planner-Executor-Critic, Sequential Workflow, Prompt Chaining, Orchestrator-Worker, Hierarchical Workflow, Routing

**Capability (4):** Memory Patterns, Vector Store RAG, Clarifier-Loop, Modular Prompt Packs (Skills)

**Next:** Section 5 covers advanced composition, error handling, and observability.""",
            'new_file': '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts/04-patterns-and-architectures.md'
        },
        # 4. Section 5: Advanced Concepts (lines 2773-2782)
        {
            'old': """*[Full section content from 05-advanced-concepts.md]*

[Content includes: Pattern composition, Error handling, Human-in-the-loop, Observability, Performance optimization]

**Key Takeaways:**
- Compose patterns via nesting, sequencing, parallelization
- Implement retries, circuit breakers, validation fallbacks
- Integrate HITL at decision points
- Log execution, track metrics, enable debugging
- Optimize via parallelization, caching, smart model routing

**Next:** Section 6 demonstrates patterns in real-world case studies.""",
            'new_file': '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts/05-advanced-concepts.md'
        },
        # 5. Section 6: Case Studies (lines 2790-2803)
        {
            'old': """*[Full section content from 06-case-studies.md]*

[Content includes: 3 complete case studies with implementations]

**Case Studies:**
1. **Documentation Q&A:** RAG + Memory + Routing
2. **Code Review Assistant:** PEC + Orchestrator-Worker + Skills
3. **Research Report Generator:** ReAct + Hierarchical + Reflexion

**Key Takeaways:**
- Real applications compose multiple patterns
- Pattern selection depends on requirements
- Successful systems balance complexity and maintainability

**Next:** Section 7 covers evaluation and benchmarking strategies.""",
            'new_file': '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts/06-case-studies.md'
        },
        # 6. Section 7: Evaluation (lines 2810-2824)
        {
            'old': """*[Full section content from 07-evaluation-benchmarking.md]*

[Content includes: Metrics, Benchmarking strategies, A/B testing, QA practices]

**Key Metrics:**
- Success rate, Quality scores, Latency, Cost

**Key Takeaways:**
- Measure multiple dimensions (not just accuracy)
- Benchmark components AND end-to-end
- Use A/B tests for production validation
- Balance automated metrics with human evaluation
- Continuous evaluation prevents regressions

**Next:** Section 8 explores future trends and emerging research.""",
            'new_file': '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts/07-evaluation-benchmarking.md'
        },
        # 7. Section 9: Appendices (lines 3815-3829)
        {
            'old': """*[Full section content from 09-appendices.md]*

[Content includes: Pattern quick reference, Glossary, Framework comparison, Pitfalls, Setup, Resources, Contribution guide]

**Includes:**
- **Appendix A:** Pattern Quick Reference Table
- **Appendix B:** Glossary of Terms
- **Appendix C:** Framework Comparison (LangChain/LangGraph/AutoGen/CrewAI)
- **Appendix D:** Common Pitfalls and Solutions
- **Appendix E:** Setup and Installation
- **Appendix F:** Additional Resources

**Status:** Complete and ready for reference.""",
            'new_file': '/Users/igor/code/prompt-workflow-systems/research/03-section-drafts/09-appendices.md'
        }
    ]

    # Perform replacements
    modified_content = master_content
    replacements_made = 0

    for i, replacement in enumerate(replacements, 1):
        print(f"Processing replacement {i}/7...")

        # Read the section content
        section_content = read_file(replacement['new_file'])

        # Remove the section header from section content since it's already in master
        # The section content files start with "# Section N: Title"
        # We want to keep everything EXCEPT the first line (the header)
        lines = section_content.split('\n')
        # Find the first line that starts with '# Section'
        content_without_header = '\n'.join(lines[1:]) if lines[0].startswith('# Section') else section_content

        # Replace placeholder with actual content
        if replacement['old'] in modified_content:
            modified_content = modified_content.replace(replacement['old'], content_without_header.strip())
            replacements_made += 1
            print(f"  ✓ Replaced placeholder {i}")
        else:
            print(f"  ✗ Warning: Could not find placeholder {i}")
            print(f"    Looking for: {replacement['old'][:100]}...")

    # Write back to file
    if replacements_made > 0:
        write_file(master_path, modified_content)
        print(f"\n✓ Successfully replaced {replacements_made}/7 placeholders")

        # Count new lines
        new_line_count = len(modified_content.split('\n'))
        print(f"✓ New line count: {new_line_count}")

        # Verify no placeholders remain
        if '[Full section content' in modified_content:
            remaining = modified_content.count('[Full section content')
            print(f"⚠ Warning: {remaining} placeholders still remain!")
        else:
            print(f"✓ All placeholders successfully replaced!")
    else:
        print("\n✗ No replacements made. Check placeholder format.")

if __name__ == '__main__':
    main()
