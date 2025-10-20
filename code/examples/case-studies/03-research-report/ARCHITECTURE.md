# Research Report Generator - Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      ROOT ORCHESTRATOR                          │
│                   (Hierarchical Pattern)                        │
│                                                                 │
│  Responsibilities:                                              │
│  - Overall report planning                                      │
│  - Part-level task decomposition                                │
│  - Final report assembly                                        │
│  - Statistics aggregation                                       │
└────────────┬───────────────┬─────────────────┬─────────────────┘
             │               │                 │
      ┌──────▼──────┐  ┌─────▼──────┐  ┌───────▼────────┐
      │Introduction │  │   Main     │  │  Conclusion    │
      │    Sub-     │  │  Content   │  │     Sub-       │
      │Orchestrator │  │   Sub-     │  │ Orchestrator   │
      │             │  │Orchestrator│  │                │
      └──────┬──────┘  └──────┬─────┘  └───────┬────────┘
             │                │                 │
    ┌────────┴─────┐   ┌──────┴────────┐  ┌────┴─────┐
    │              │   │      │   │    │  │          │
┌───▼────┐  ┌─────▼┐ ┌▼──┐ ┌─▼┐ ┌▼──┐ │ ┌▼────┐ ┌───▼────┐
│Executive│  │Back- │ │Key│ │An│ │Case│ │ │Sum- │ │Future  │
│Summary │  │ground│ │Fin│ │al│ │Stud│ │ │mary │ │Direct- │
│Worker  │  │Worker│ │din│ │ys│ │ies │ │ │Work-│ │ions    │
│        │  │      │ │gs │ │is│ │Work│ │ │er   │ │Worker  │
│        │  │      │ │Wrk│ │Wrk│ │er  │ │ │     │ │        │
└────┬───┘  └──┬───┘ └┬──┘ └─┬┘ └┬───┘ │ └─┬───┘ └───┬────┘
     │         │      │      │   │     │   │         │
     └─────────┴──────┴──────┴───┴─────┴───┴─────────┘
                              │
              ┌───────────────┴───────────────┐
              │                               │
     ┌────────▼────────┐           ┌─────────▼─────────┐
     │  ReAct Pattern  │           │ Reflexion Pattern │
     │    (Research)   │           │   (Improvement)   │
     │                 │           │                   │
     │ - Thought       │           │ - Write           │
     │ - Action        │           │ - Evaluate        │
     │ - Observation   │           │ - Reflect         │
     │ - Repeat        │           │ - Retry           │
     │                 │           │                   │
     │ Tools:          │           │ Quality Loop:     │
     │ • search        │           │ • Score 1-10      │
     │ • fetch         │           │ • Threshold: 7.0  │
     │ • summarize     │           │ • Max: 3 attempts │
     │ • fact_check    │           │                   │
     └─────────────────┘           └───────────────────┘
```

## Component Interaction Flow

```
1. User Request
   │
   ▼
2. Root Orchestrator
   │
   ├─▶ Decompose into Parts [LLM]
   │
   ▼
3. Sub-Orchestrators (for each part)
   │
   ├─▶ Decompose into Sections [LLM]
   │
   ▼
4. Section Workers (for each section)
   │
   ├─▶ PHASE 1: Research (ReAct)
   │   │
   │   ├─▶ Thought: What info needed? [LLM]
   │   ├─▶ Action: Execute tool
   │   ├─▶ Observation: Process result
   │   └─▶ Repeat until complete
   │
   ├─▶ PHASE 2: Write (Reflexion)
   │   │
   │   ├─▶ Attempt: Write section [LLM]
   │   ├─▶ Evaluate: Score quality [LLM]
   │   ├─▶ If score >= threshold: Done
   │   ├─▶ Else:
   │   │   ├─▶ Reflect: Analyze issues [LLM]
   │   │   └─▶ Retry with reflection
   │   └─▶ Repeat up to max attempts
   │
   └─▶ Return section result
   │
   ▼
5. Assemble Report
   │
   ├─▶ Combine all sections
   ├─▶ Calculate statistics
   │
   ▼
6. Final Report
```

## Data Flow

```
┌──────────────┐
│ Research     │
│ Query        │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ ReAct Researcher │
│ - Conversation   │──┐
│ - Tool Results   │  │
└──────┬───────────┘  │
       │              │
       ▼              │
┌──────────────────┐  │
│ Research         │  │
│ Findings +       │  │
│ Sources          │  │
└──────┬───────────┘  │
       │              │
       ▼              │
┌──────────────────┐  │
│ Reflexion        │  │
│ Reporter         │  │
│ - Attempts[]     │  │
│ - Reflections[]  │  │
└──────┬───────────┘  │
       │              │
       ▼              │
┌──────────────────┐  │
│ Final Section    │  │
│ - Text           │  │
│ - Quality Score  │  │
│ - Metadata       │  │
└──────┬───────────┘  │
       │              │
       ▼              ▼
┌──────────────────────┐
│ Complete Report      │
│ - All Sections       │
│ - Statistics         │
│ - Pattern Metrics    │
└──────────────────────┘
```

## Pattern Integration Points

### 1. Hierarchical ↔ ReAct
- **Interface**: Task instructions → Research queries
- **Data**: Section requirements → Research findings
- **Control**: Sequential execution per worker

### 2. ReAct → Reflexion
- **Interface**: Research findings → Writing content
- **Data**: Structured findings → Section text
- **Control**: Research completes before writing

### 3. Reflexion → Hierarchical
- **Interface**: Section results → Part assembly
- **Data**: Section text + metadata → Report sections
- **Control**: Quality threshold before acceptance

### 4. Multi-Pattern Synergy
- **ReAct** provides factual grounding
- **Hierarchical** provides organization
- **Reflexion** provides quality assurance
- Together: Professional research reports

## LLM Call Points

Each component makes strategic LLM calls:

1. **Root Orchestrator** (1-2 calls)
   - Part-level decomposition
   - Final assembly (optional)

2. **Sub-Orchestrators** (1 call × N parts)
   - Section-level decomposition

3. **ReAct Researchers** (3-6 calls × N sections)
   - Thought-action generation
   - Until research complete

4. **Reflexion Reporters** (2-6 calls × N sections)
   - Writing attempts (1-3)
   - Evaluations (1-3)
   - Reflections (0-2)

**Total**: ~50-100 LLM calls per comprehensive report
**Token Usage**: ~60,000-80,000 tokens per report

## Scalability Considerations

### Vertical Scaling (Deeper Hierarchy)
```
Root
 └─▶ Parts
      └─▶ Sections
           └─▶ Subsections (could add)
                └─▶ Paragraphs (could add)
```

### Horizontal Scaling (More Sections)
```
Introduction
 ├─▶ Executive Summary
 ├─▶ Background
 ├─▶ Objectives (could add)
 └─▶ Scope (could add)
```

### Pattern Variations
```
Worker Variations:
 - ReAct + Reflexion (current)
 - ReAct + Self-Consistency (alternative)
 - ReAct + Tree-of-Thoughts (alternative)
```

## Error Handling

```
┌─────────────────┐
│ LLM Call        │
└────────┬────────┘
         │
         ▼
    ┌────────┐
    │ Parse  │
    └───┬────┘
        │
        ├─▶ Success → Continue
        │
        └─▶ Failure ┐
                    │
         ┌──────────▼──────────┐
         │ Fallback Strategies │
         ├─────────────────────┤
         │ 1. Default values   │
         │ 2. Retry parsing    │
         │ 3. Skip optional    │
         │ 4. Log error        │
         └─────────────────────┘
```

## Configuration Points

Users can customize:

1. **Report Structure**
   - Number of parts
   - Sections per part
   - Section types

2. **Research Depth**
   - Max ReAct steps (default: 5-6)
   - Tools available
   - Query strategies

3. **Quality Standards**
   - Quality threshold (default: 7.0)
   - Max improvement attempts (default: 3)
   - Evaluation criteria

4. **LLM Parameters**
   - Model selection
   - Temperature settings
   - Token limits

## Performance Characteristics

| Metric | Typical Value | Notes |
|--------|---------------|-------|
| Generation Time | 2-4 minutes | 7-section report |
| Quality Score | 7.5-9.0/10 | After Reflexion |
| Research Steps | 3-6 per section | ReAct loops |
| Writing Attempts | 1-2 per section | Usually 1 |
| Token Usage | 60K-80K tokens | Full report |
| Cost | $0.30-$0.60 | At typical rates |

## Extension Points

The architecture supports extensions:

1. **Additional Tools**
   - Add to TOOLS registry
   - No ReAct code changes

2. **New Section Types**
   - Create new Worker
   - Add to Sub-Orchestrator

3. **Custom Evaluation**
   - Override _evaluate_section
   - Implement custom rubric

4. **Output Formats**
   - Use report_templates.py
   - Add Markdown/PDF exporters

## Design Principles

1. **Separation of Concerns**
   - Each pattern handles one aspect
   - Clean interfaces between layers

2. **Composability**
   - Patterns plug together naturally
   - Can swap implementations

3. **Observability**
   - Statistics at every level
   - Transparent decision-making

4. **Maintainability**
   - Modular components
   - Well-defined responsibilities

5. **Extensibility**
   - Easy to add sections
   - Easy to add tools
   - Easy to customize quality
