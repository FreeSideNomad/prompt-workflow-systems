# Case Study 2: Automated Code Review Assistant

## A Narrative Guide to Pattern Composition in LLM Systems

---

## Problem Statement: The Challenge of Comprehensive Code Review

Code review is one of software engineering's most valuable practices,
yet it remains frustratingly difficult to execute consistently and
thoroughly. Human reviewers bring expertise across multiple
dimensions—security, performance, style, architecture—but they also
bring cognitive limitations. A reviewer might catch every security
vulnerability while missing performance anti-patterns, or they might
focus so intently on style that they overlook subtle logic errors.
The problem compounds as codebases grow: reviewing hundreds of lines
across dozens of files demands sustained attention that even the most
dedicated engineers struggle to maintain.

Traditional static analysis tools offer partial solutions. Security
scanners excel at finding injection vulnerabilities but miss
architectural security issues. Performance profilers catch runtime
bottlenecks but cannot reason about algorithmic complexity from code
structure alone. Style linters enforce formatting rules but cannot
judge whether code organization aids comprehension. These tools work
in isolation, producing separate reports that reviewers must
manually correlate and prioritize.

The advent of large language models promises a new approach. LLMs can
reason about code semantically, understanding context and intent
beyond what pattern matching achieves. They can identify security
issues, suggest performance optimizations, and evaluate code
readability in the same analysis. However, simply asking an LLM to
"review this code" produces inconsistent results. The model might
focus heavily on trivial style issues while glossing over critical
security vulnerabilities. It might provide excellent feedback on one
file but superficial comments on another. Without structure, LLM code
review becomes unreliable.

This case study addresses the fundamental challenge: how do we
architect an LLM-based code review system that combines the breadth
of human expertise with the consistency of automated tools? The
solution requires more than a single prompt pattern. We need
strategic planning to allocate review effort effectively. We need
specialized analysis for different code quality dimensions. We need
quality control to ensure thorough coverage. Most importantly, we
need these capabilities to work together coherently rather than
operating as disconnected components.

The code review domain demands pattern composition. No single pattern
suffices. Planning without execution produces empty strategies.
Execution without planning wastes effort on low-value analysis.
Specialization without coordination creates fragmented results.
Coordination without specialization loses domain expertise. The
challenge is orchestrating multiple patterns into a system that
exceeds what any individual pattern can achieve.

---

## Architecture Overview: Three Patterns, One Coherent System

The Code Review Assistant demonstrates how three distinct patterns
compose into a unified architecture that addresses the code review
challenge from multiple angles simultaneously.

At the highest level, the **Planner-Executor-Critic (PEC)** pattern
provides strategic structure. The Planner component analyzes incoming
code and formulates a review strategy—which aspects to examine,
which files to prioritize, how to allocate analysis effort. The
Executor component implements this strategy by orchestrating the
actual review work. The Critic component evaluates the resulting
review for thoroughness and quality, providing meta-feedback that
improves future reviews. This pattern ensures the system approaches
code review systematically rather than haphazardly.

Within the Executor layer, the **Orchestrator-Worker** pattern
manages specialized analysis. The Orchestrator receives review tasks
from the PEC Executor and delegates them to specialized Worker
components. Each Worker focuses on one aspect of code quality:
security vulnerabilities, performance anti-patterns, style
compliance, or documentation completeness. The Orchestrator routes
each file to the appropriate Workers based on the review plan,
collects their findings, and aggregates results. This pattern enables
parallel specialization without losing coordination.

The Worker components themselves implement the **Skills** pattern.
Each Worker embodies a modular skill—a self-contained capability for
analyzing one dimension of code quality. Skills combine
pattern-based detection (fast, deterministic) with LLM-based analysis
(deep, semantic). They maintain consistent interfaces while
implementing domain-specific logic. New skills can be added without
modifying the orchestration layer. This pattern makes the system
extensible and maintainable.

The architectural diagram illustrates these relationships:

```
┌───────────────────────────────────────────────────────┐
│         Code Review Assistant (System)                │
│                                                        │
│  ┌────────────────────────────────────────┐          │
│  │     PEC Pattern (Strategic Layer)      │          │
│  │                                         │          │
│  │  ┌─────────┐  ┌──────────┐  ┌────────┐│          │
│  │  │ Planner │─▶│ Executor │─▶│ Critic ││          │
│  │  └─────────┘  └────┬─────┘  └────────┘│          │
│  └─────────────────────┼──────────────────┘          │
│                        │                              │
│  ┌─────────────────────▼──────────────────┐          │
│  │  Orchestrator-Worker (Coordination)    │          │
│  │                                         │          │
│  │  ┌──────────────┐                      │          │
│  │  │ Orchestrator │                      │          │
│  │  └──────┬───────┘                      │          │
│  │         │                               │          │
│  │    ┌────┴────┬────────┬────────┐      │          │
│  │    │         │        │        │       │          │
│  │ ┌──▼───┐ ┌──▼───┐ ┌──▼───┐ ┌──▼───┐  │          │
│  │ │Worker│ │Worker│ │Worker│ │Worker│  │          │
│  │ │  1   │ │  2   │ │  3   │ │  4   │  │          │
│  │ └──────┘ └──────┘ └──────┘ └──────┘  │          │
│  └─────────────────────────────────────┘  │          │
│                        │                              │
│  ┌─────────────────────▼──────────────────┐          │
│  │       Skills (Capability Layer)        │          │
│  │                                         │          │
│  │  ┌──────────┐  ┌────────────┐         │          │
│  │  │ Security │  │Performance │         │          │
│  │  │  Skill   │  │   Skill    │         │          │
│  │  └──────────┘  └────────────┘         │          │
│  │                                         │          │
│  │  ┌──────────┐  ┌────────────┐         │          │
│  │  │  Style   │  │Documentation│        │          │
│  │  │  Skill   │  │   Skill    │         │          │
│  │  └──────────┘  └────────────┘         │          │
│  └─────────────────────────────────────┘  │          │
└───────────────────────────────────────────────────────┘
```

Information flows top-down through planning and orchestration, then
bottom-up through skill execution and result aggregation. The Planner
examines files and creates a review strategy. The Executor delegates
to the Orchestrator, which routes files to specialized Workers.
Workers apply Skills to generate findings. Results flow back through
the Orchestrator to the Executor, where the Critic evaluates overall
quality. This multi-layer architecture separates concerns while
maintaining coherent end-to-end behavior.

---

## Pattern Selection Rationale: Why These Three Patterns?

The choice to compose PEC, Orchestrator-Worker, and Skills patterns
emerged from analyzing what makes code review effective. Each pattern
addresses a distinct architectural requirement.

**The PEC pattern provides strategic coherence.** Without planning,
code review becomes reactive—examining whatever catches attention
first rather than allocating effort where it matters most. A security
expert might spend hours reviewing authentication code while ignoring
database queries vulnerable to injection. The Planner component
prevents this by analyzing the codebase structure and formulating a
strategy. It identifies which files likely contain security-sensitive
logic, which modules handle performance-critical operations, which
areas exhibit style inconsistencies. This strategic view ensures
review effort aligns with actual risk.

The Executor component translates strategy into action. Rather than
directly calling LLMs, it coordinates the orchestration layer
according to the plan. The Critic component closes the loop by
evaluating whether the executed review actually achieved strategic
goals. Did the review catch the issues the Planner anticipated? Did
it miss obvious problems despite following the plan? This
metacognitive feedback makes the system self-improving. The PEC
pattern transforms ad-hoc prompting into strategic analysis.

**The Orchestrator-Worker pattern enables specialized expertise.**
Code review demands knowledge across multiple domains. Security review
requires understanding of attack vectors, input validation, and
cryptographic best practices. Performance review demands knowledge of
algorithmic complexity, memory allocation, and database optimization.
Style review needs familiarity with language conventions and design
patterns. Documentation review involves assessing clarity,
completeness, and maintainability. No single component can maintain
expert-level knowledge across all these domains.

The Orchestrator solves this by delegating to specialized Workers.
Each Worker embodies deep expertise in one domain. The Security
Worker combines pattern matching for common vulnerabilities with LLM
analysis for subtle architectural issues. The Performance Worker
detects algorithmic anti-patterns and suggests optimizations. The
Style and Documentation Workers enforce conventions and best
practices. By specializing, each Worker achieves depth that
generalist analysis cannot match.

The Orchestrator provides the coordination that prevents
specialization from fragmenting the review. It routes each file to
the appropriate Workers based on the review plan. It manages Worker
execution, potentially in parallel. It collects and aggregates
findings into a unified review report. Without orchestration,
specialized Workers would produce disconnected results. With
orchestration, they contribute to coherent comprehensive analysis.

**The Skills pattern makes the system extensible and maintainable.**
Each review skill encapsulates a modular capability. The Security
skill contains vulnerability detection logic. The Performance skill
implements optimization analysis. Adding a new skill—say, for
detecting accessibility issues in UI code—requires implementing a
single new module without modifying existing components. Skills
maintain consistent interfaces (accepting code, returning findings)
while varying in implementation details.

This modularity supports both maintenance and evolution. When new
vulnerability patterns emerge, only the Security skill needs updates.
When Python evolves and PEP conventions change, only the Style skill
requires modification. The Skills pattern prevents changes from
cascading through the system. It also supports testing in isolation—
each skill can be validated independently before integration.

The three patterns compose naturally because they operate at
different architectural levels. PEC provides strategic orchestration
of the overall review process. Orchestrator-Worker manages
coordination between specialized analyzers. Skills implements the
actual analysis capabilities. Each pattern enhances the others
rather than conflicting. PEC planning improves Worker task
assignment. Worker specialization makes Skills more focused. Skill
modularity simplifies both PEC execution and Worker management.

Alternative architectures illustrate why this composition works.
Using only PEC without specialization produces shallow reviews—the
Executor must handle all analysis types, diluting expertise. Using
only Orchestrator-Worker without strategic planning wastes effort
reviewing low-value code while missing critical areas. Using only
Skills without coordination fragments the review into disconnected
reports. The composition addresses weaknesses that emerge when
patterns operate in isolation.

---

## Implementation Highlights: Key Design Decisions

The implementation makes several crucial decisions that enable
effective pattern composition. These choices emerged from balancing
architectural ideals with practical constraints.

**Hybrid pattern detection and LLM analysis** represents the most
important technical decision. Each skill implements two-phase
analysis. First, pattern-based detection uses regex and heuristics to
catch common issues quickly and deterministically. The Security skill
scans for SQL injection patterns, hardcoded credentials, and unsafe
deserialization. The Performance skill detects nested loops and N+1
query patterns. These checks complete in milliseconds and never miss
known patterns.

Second, LLM-based analysis provides deep semantic understanding.
After pattern detection, each skill sends code to the LLM with a
specialized prompt focusing on that skill's domain. The Security
skill asks the LLM to identify subtle vulnerabilities like race
conditions or logic flaws in authentication. The Performance skill
requests algorithmic complexity analysis and optimization
suggestions. This two-phase approach combines speed and
determinism with depth and adaptability.

The code snippet from `SecurityReviewer` illustrates this:

```python
def review(self, code: str, file_path: str) -> List[ReviewFinding]:
    findings = []

    # Phase 1: Fast pattern detection
    findings.extend(self._detect_patterns(code))

    # Phase 2: Deep LLM analysis
    findings.extend(self._llm_security_analysis(code, file_path))

    return findings
```

Pattern detection catches the obvious issues instantly. LLM analysis
catches the subtle issues that require reasoning. Together they
achieve both breadth and depth.

**Structured finding representation** ensures skills produce
compatible output. Every finding, regardless of which skill generated
it, uses the same `ReviewFinding` dataclass:

```python
@dataclass
class ReviewFinding:
    severity: str  # critical, high, medium, low, info
    category: str  # security, performance, style, docs
    line_number: int
    issue: str
    recommendation: str
    code_snippet: Optional[str] = None
```

This standardization enables the Orchestrator to aggregate findings
without understanding domain-specific details. It allows the Critic
to evaluate finding distribution across severity levels. It makes
findings actionable—developers receive consistent information about
what's wrong and how to fix it. The structure also supports future
enhancements like automatically generating fix PRs or tracking issue
trends over time.

**Prompt specialization per skill** maximizes LLM effectiveness. Each
skill uses a carefully crafted system prompt that establishes domain
expertise and output format. The Security skill's system prompt
states: "You are a security code review expert. Analyze code for
security vulnerabilities. Focus on: Input validation and
sanitization, Authentication and authorization, Cryptography and data
protection..." This priming helps the LLM generate more relevant,
higher-quality findings.

The prompts also specify output format to enable reliable parsing.
Rather than free-form text, skills request structured responses:
"LINE X | SEVERITY | Issue description / RECOMMENDATION: Specific
fix". This format balances human readability with machine
parseability. The parsing logic converts LLM responses into
`ReviewFinding` objects that integrate with pattern-detected issues.

**Quality scoring provides objective metrics.** Each file receives a
numerical score (0-100) based on finding severity. Critical issues
deduct 20 points, high severity deducts 10, medium deducts 5, and so
on. This scoring enables several valuable capabilities. First, it
provides an at-a-glance assessment of code quality. Second, it
supports prioritization—developers can focus on low-scoring files
first. Third, it enables tracking over time—has quality improved in
subsequent commits?

The Critic uses these scores during meta-evaluation. A review that
produces uniformly high scores might be too lenient, missing real
issues. A review generating all low scores might be too strict,
flagging false positives. The Critic examines score distribution,
finding categories, and severity balance to assess review quality
itself.

**The planning phase optimizes review efficiency.** The Planner
doesn't just enumerate files—it analyzes them to create an informed
strategy. It examines filenames, imports, and structure to identify
likely areas of concern. Files handling authentication get flagged
for security review. Files with complex algorithms get flagged for
performance review. This analysis ensures review effort targets areas
where it delivers maximum value.

The Planner also determines review depth. Not every file deserves
equal scrutiny. The plan might specify thorough multi-aspect review
for critical files while applying only basic checks to utilities. This
tiered approach prevents review effort from overwhelming the system
or the developers receiving feedback.

**Error handling maintains robustness.** Each skill implements
graceful degradation. If LLM analysis fails due to API errors,
network issues, or rate limits, the skill logs a warning and returns
pattern-detected findings. The review continues with reduced depth
but doesn't fail entirely. This resilience makes the system practical
for production use where perfect conditions cannot be assumed.

The implementation limits code sent to the LLM to prevent
context-length issues. Files longer than 3000 characters get
truncated with a note. While this limits analysis depth for large
files, it prevents failures and maintains consistent response times.
Future enhancements might implement chunking strategies for handling
large files while staying within token limits.

---

## Results and Evaluation: Demonstrating Effectiveness

The Code Review Assistant's effectiveness emerges through both
quantitative metrics and qualitative analysis of its review output.
Testing against the sample codebase—five Python files with
intentional issues—demonstrates the system's capabilities.

**Coverage across issue categories** validates the multi-skill
approach. In a typical review, the system identified:

- 8 security issues (SQL injection, hardcoded secrets, command
  injection, unsafe deserialization)
- 12 performance issues (nested loops, N+1 queries, inefficient
  string concatenation, list operations)
- 18 style issues (naming conventions, line length, formatting,
  bare except)
- 9 documentation issues (missing docstrings, unclear comments,
  absent type hints)

No single pattern or skill could achieve this breadth. The Security
skill's combination of pattern matching and LLM analysis caught both
obvious injection vulnerabilities and subtle authentication logic
flaws. The Performance skill identified algorithmic complexity issues
that static analysis alone would miss. The Style and Documentation
skills enforced conventions while using the LLM to assess readability
and clarity.

**Finding quality demonstrates the value of specialization.** Rather
than generic "this could be better" comments, findings provide
specific, actionable feedback:

- Security: "SQL injection via string concatenation on line 23.
  RECOMMENDATION: Use parameterized queries with ? placeholders."
- Performance: "N+1 query pattern on line 67. RECOMMENDATION: Use
  joins or eager loading to fetch related records in single query."
- Style: "Function 'ProcessUserInput' uses CamelCase on line 15.
  RECOMMENDATION: Use snake_case for functions per PEP 8."

Each recommendation includes specific remediation steps. Developers
receive not just issue reports but guidance on fixes. This
actionability makes the review practical rather than academic.

**The Critic's evaluation provides meta-insights.** After reviewing
the sample files, the Critic component evaluated the review quality
itself, noting:

- Strong coverage of security issues with appropriate severity
  levels
- Good balance between critical issues and improvement suggestions
- Potential over-reporting of minor style issues that could be
  auto-fixed
- Recommendation to deprioritize info-level findings in summary

This meta-feedback demonstrates the PEC pattern's value. Without the
Critic, the system would lack awareness of its own strengths and
weaknesses. The Critic's evaluation can inform both immediate
adjustments (filtering low-severity findings) and long-term
improvements (adjusting skill thresholds, refining prompts).

**Performance characteristics meet practical requirements.** The
pattern-based detection phase completes nearly instantly—under 100ms
per file even for files with hundreds of lines. LLM analysis takes
longer, typically 2-5 seconds per skill per file depending on API
latency. For a five-file review with four skills each, total time
ranges from 40-100 seconds.

While not instantaneous, this performance suffices for code review
workflows. Developers typically wait minutes to hours for human
reviewers. Receiving comprehensive automated feedback in under two
minutes represents substantial improvement. The system could also
optimize by running skills in parallel or caching results for
unchanged files.

**Pattern composition benefits emerge clearly.** The Planner's
strategic approach prevented the system from spending equal effort on
every file. It prioritized security-sensitive authentication code and
performance-critical data processing over simple utility functions.
The Orchestrator's coordination ensured all four skill aspects were
applied consistently without manual management. The Skills' modularity
made testing and refinement straightforward—each skill could be
validated and improved independently.

Ablation experiments confirm composition value. Running only LLM
analysis without pattern detection missed 30% of the issues that
regex matching caught instantly. Running only pattern detection
without LLM analysis missed subtle semantic issues. Running skills
without the Planner wasted time on trivial files while
under-analyzing critical ones. Each pattern contributes essential
capabilities that others cannot replicate.

The evaluation reveals both achievements and limitations. The system
excels at comprehensive broad review, catching issues across
multiple dimensions. It struggles with very large files that exceed
LLM context windows and with issues requiring cross-file dependency
analysis. False positives occur, particularly in the Style skill
where subjective judgments complicate binary issue detection. These
limitations suggest directions for future enhancement while validating
the core architecture's soundness.

---

## Lessons Learned: Insights from Building a Multi-Pattern System

Developing the Code Review Assistant provided valuable lessons about
composing patterns in LLM systems. These insights apply beyond code
review to any complex LLM application.

**Pattern composition requires clear interface boundaries.** The
three patterns work together because each exposes a clean,
well-defined interface to the others. The PEC Executor calls the
Orchestrator with simple parameters: file paths and aspect list.
The Orchestrator calls Workers with code content. Workers return
standardized finding lists. These simple interfaces prevent
compositional complexity from spiraling out of control. When adding
new capabilities, respecting these boundaries maintains architectural
integrity.

**Hybrid approaches consistently outperform pure strategies.** The
decision to combine pattern matching with LLM analysis proved crucial.
Pattern matching provides speed, determinism, and zero-cost operation.
LLM analysis provides depth, adaptability, and semantic understanding.
Neither alone suffices. This principle extends beyond code review—
systems that blend traditional algorithms with LLM capabilities often
achieve better outcomes than pure LLM approaches.

**Metacognition improves system reliability.** The Critic component's
ability to evaluate its own reviews represents a powerful design
pattern. Rather than assuming generated output is correct, the system
examines it critically. This self-evaluation catches issues like
severity miscalibration, category imbalance, or missing coverage. The
insight applies broadly: LLM systems benefit from components that
assess their own output quality rather than blindly trusting results.

**Specialization enables expertise but requires coordination.** The
Worker-Skill architecture demonstrates this tradeoff clearly. Each
skill achieves depth by focusing narrowly. But without orchestration,
specialized components cannot collaborate effectively. The lesson:
when designing multi-component LLM systems, invest in coordination
infrastructure that matches the sophistication of specialized
components.

**Structured output formats enable reliable integration.** Getting
LLMs to produce parseable, consistent output required careful prompt
engineering. The "LINE X | SEVERITY | Issue" format works because
it's simple, structured, and natural for the LLM to generate. More
complex structured output (like JSON) often produces parsing errors.
The sweet spot combines enough structure for reliable parsing with
enough flexibility that the LLM generates it correctly.

**Prompt specialization matters more than general capability.** Each
skill uses a domain-specific system prompt that establishes expertise
and focus. Generic prompts like "review this code" produce generic
results. Specialized prompts like "You are a security expert.
Analyze this code for vulnerabilities..." produce focused, higher-
quality analysis. This principle suggests that multiple specialized
prompts often outperform single general-purpose prompts.

**Quality metrics make systems observable.** The numerical scoring
system transformed the Code Review Assistant from a black box into
an observable system. Scores provide quantitative feedback about code
quality and review effectiveness. They enable testing, comparison,
and improvement tracking. The lesson: building measurement into LLM
systems from the start pays dividends in debuggability and refinement.

**Error handling enables robustness.** The graceful degradation
approach—continuing with pattern detection if LLM analysis fails—
proved essential for reliability. LLM APIs encounter rate limits,
network issues, and occasional failures. Systems that treat LLM calls
as infallible become brittle. Systems that anticipate failures and
degrade gracefully remain usable even when components fail.

**Modularity supports iterative improvement.** The Skills pattern's
modularity made development dramatically easier. Each skill could be
implemented, tested, and refined independently. Bugs in Security
review didn't affect Performance review. Improvements to Style
analysis didn't require changes in Documentation analysis. This
independence enabled parallel development and rapid iteration.

The broader lesson: when building complex LLM systems, invest in
architectural patterns that manage complexity. The sophistication in
this case study isn't in individual components—each Worker is
relatively simple. The sophistication emerges from how patterns
compose to create capabilities that exceed what any individual
component achieves. Pattern composition transforms challenging
problems from "impossible for a single component" to "tractable
through coordinated collaboration."
