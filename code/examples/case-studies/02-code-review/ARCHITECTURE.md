# Code Review Assistant - Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    Code Review Assistant                        │
│                         (Main System)                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   PLANNER    │      │   EXECUTOR   │      │    CRITIC    │
│              │─────▶│              │─────▶│              │
│ - Analyze    │      │ - Coordinate │      │ - Evaluate   │
│   files      │      │   review     │      │   quality    │
│ - Create     │      │ - Execute    │      │ - Provide    │
│   strategy   │      │   plan       │      │   feedback   │
│ - Prioritize │      │              │      │              │
└──────────────┘      └──────┬───────┘      └──────────────┘
                             │
                             │ delegates to
                             ▼
                    ┌────────────────┐
                    │  ORCHESTRATOR  │
                    │                │
                    │ - Routes tasks │
                    │ - Aggregates   │
                    │   results      │
                    │ - Manages      │
                    │   workers      │
                    └────────┬───────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   WORKER 1   │     │   WORKER 2   │     │   WORKER 3   │
│  (Security)  │     │ (Performance)│     │   (Style)    │
└──────┬───────┘     └──────┬───────┘     └──────┬───────┘
       │                    │                    │
       │                    │                    │
       ▼                    ▼                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  SKILL:      │     │  SKILL:      │     │  SKILL:      │
│  Security    │     │  Performance │     │  Style       │
│  Review      │     │  Review      │     │  Review      │
│              │     │              │     │              │
│ - Pattern    │     │ - Pattern    │     │ - Pattern    │
│   detection  │     │   detection  │     │   detection  │
│ - LLM        │     │ - LLM        │     │ - LLM        │
│   analysis   │     │   analysis   │     │   analysis   │
└──────────────┘     └──────────────┘     └──────────────┘

        ┌──────────────┐
        │   WORKER 4   │
        │(Documentation)│
        └──────┬───────┘
               │
               ▼
        ┌──────────────┐
        │  SKILL:      │
        │Documentation │
        │  Review      │
        │              │
        │ - Pattern    │
        │   detection  │
        │ - LLM        │
        │   analysis   │
        └──────────────┘
```

## Pattern Composition Flow

### 1. PEC Pattern (Strategic Layer)

```
User Input (files/directory)
        │
        ▼
┌──────────────────────┐
│  Planner             │  Analyzes codebase structure
│  - List files        │  Identifies review priorities
│  - Analyze structure │  Creates strategic plan
│  - Prioritize        │
│  - Create plan       │
└──────────┬───────────┘
           │
           │ Review Plan
           ▼
┌──────────────────────┐
│  Executor            │  Executes review plan
│  - Collect files     │  Delegates to orchestrator
│  - Coordinate review │  Aggregates results
│  - Generate summary  │
└──────────┬───────────┘
           │
           │ Results
           ▼
┌──────────────────────┐
│  Critic              │  Evaluates review quality
│  - Analyze findings  │  Provides meta-feedback
│  - Score quality     │  Suggests improvements
│  - Generate feedback │
└──────────────────────┘
```

### 2. Orchestrator-Worker Pattern (Coordination Layer)

```
                    ┌──────────────┐
                    │ Orchestrator │
                    │              │
                    │ For each file│
                    │ & aspect:    │
                    │ - Route task │
                    │ - Collect    │
                    │   findings   │
                    └──────┬───────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
    ┌────────┐        ┌────────┐        ┌────────┐
    │Worker 1│        │Worker 2│        │Worker 3│
    │Security│        │  Perf  │        │ Style  │
    └────┬───┘        └────┬───┘        └────┬───┘
         │                 │                 │
         │ Findings        │ Findings        │ Findings
         └─────────────────┼─────────────────┘
                           │
                           ▼
                    Aggregated Results
```

### 3. Skills Pattern (Capability Layer)

```
Each Worker uses a Skill:

┌─────────────────────────────────┐
│  Skill (e.g., SecurityReviewer) │
│                                 │
│  Phase 1: Pattern Detection     │
│  ┌────────────────────────┐    │
│  │ Regex-based rules      │    │
│  │ - SQL injection        │    │
│  │ - Hardcoded secrets    │    │
│  │ - Command injection    │    │
│  └────────────────────────┘    │
│           │                     │
│           ▼                     │
│  Phase 2: LLM Analysis          │
│  ┌────────────────────────┐    │
│  │ Semantic understanding │    │
│  │ - Subtle vulnerabilities│   │
│  │ - Context-aware issues │    │
│  │ - Complex patterns     │    │
│  └────────────────────────┘    │
│           │                     │
│           ▼                     │
│  Structured Findings            │
│  [ReviewFinding, ...]           │
└─────────────────────────────────┘
```

## Data Flow

```
Input: file_paths
    │
    ▼
┌─────────────────┐
│ Planner         │──▶ ReviewPlan
│                 │    - files: [str]
└─────────────────┘    - aspects: [str]
    │                  - priority: [str]
    │                  - rationale: str
    ▼
┌─────────────────┐
│ Orchestrator    │
│                 │
│ for file in     │
│   plan.files:   │
│                 │
│   for aspect in │
│     aspects:    │
│                 │
│     worker.     │──▶ ReviewResult
│       review()  │    - file_path: str
│                 │    - findings: [Finding]
└─────────────────┘    - score: float
    │
    │ [ReviewResult]
    ▼
┌─────────────────┐
│ Critic          │──▶ Evaluation
│                 │    - quality_score: float
└─────────────────┘    - evaluation: str
                       - summary: str
```

## Component Responsibilities

### Planner
- **Input**: List of file paths
- **Output**: ReviewPlan (strategy)
- **Responsibilities**:
  - Analyze file types and structure
  - Identify high-priority files
  - Determine review aspects needed
  - Create rationale for approach

### Executor
- **Input**: ReviewPlan
- **Output**: Review results
- **Responsibilities**:
  - Coordinate orchestrator
  - Manage overall workflow
  - Generate summary reports

### Critic
- **Input**: ReviewResults
- **Output**: Quality evaluation
- **Responsibilities**:
  - Assess finding distribution
  - Evaluate severity balance
  - Identify gaps
  - Provide improvement suggestions

### Orchestrator
- **Input**: File path + aspects list
- **Output**: Aggregated findings
- **Responsibilities**:
  - Route to appropriate workers
  - Manage worker execution
  - Aggregate results
  - Calculate quality scores

### Workers (Skills)
- **Input**: Code content
- **Output**: List[ReviewFinding]
- **Responsibilities**:
  - Pattern-based detection
  - LLM-based deep analysis
  - Generate structured findings
  - Provide recommendations

## Key Design Decisions

1. **Hybrid Detection**: Combine fast pattern matching with deep
   LLM analysis for both speed and thoroughness

2. **Structured Output**: All findings use consistent ReviewFinding
   dataclass for easy aggregation

3. **Modular Skills**: Each skill is independent and can be tested/
   updated separately

4. **Quality Scoring**: Numerical scores enable objective comparison
   and trend tracking

5. **Graceful Degradation**: System continues with pattern detection
   if LLM analysis fails

6. **Prompt Specialization**: Each skill uses domain-specific prompts
   for better results

## Extension Points

1. **Add New Skill**: Create new skill class in skills/ directory
2. **Custom Scoring**: Modify `_calculate_score()` in Orchestrator
3. **Parallel Execution**: Workers can be run in parallel
4. **Caching**: Add result caching for unchanged files
5. **Cross-file Analysis**: Extend Orchestrator to analyze
   dependencies

## Performance Characteristics

- **Pattern Detection**: <100ms per file
- **LLM Analysis**: 2-5 seconds per skill per file
- **Total Review**: ~40-100 seconds for 5 files × 4 skills
- **Scalability**: Linear with file count
- **Memory**: Minimal (files processed sequentially)
