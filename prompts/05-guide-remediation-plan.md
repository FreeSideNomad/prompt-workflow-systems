# Master Guide Remediation Plan
## Fixing Quality Issues in 04-assembled-guide-MASTER.md

**Date:** 2025-10-20
**File:** `/Users/igor/code/prompt-workflow-systems/research/04-assembled-guide-MASTER.md`
**Current State:** 14,778 lines, 7 placeholder sections, severe code-to-prose imbalance
**Goal:** Publication-ready comprehensive guide with proper code/prose balance

---

## ROOT CAUSE ANALYSIS

### What Went Wrong

**Issue 1: Assembly Script Failed to Integrate Content**
- The reassembly agent was told to replace Section 3 and Section 8
- It successfully did that, BUT earlier Sections 1, 2, 4-7, 9 were NEVER assembled
- They remain as placeholders: `*[Full section content from XX.md]*`
- **Root cause:** Initial assembly was incomplete, only Section 3, 8, and 4a (pattern catalog) were integrated

**Issue 2: Code Extraction Plan Was Never Executed**
- Original plan (`prompts/02-rewrite-prompt.md` lines 70-76) specified:
  - "Code blocks are minimal, showing only essential logic"
  - "Full implementations in code repository"
  - "Placeholder format: `# Full: repo/path/to/file.py`"
- **What actually happened:** Full implementations were inlined in markdown
- **Root cause:** Phase 1B (code placeholders) was skipped

**Issue 3: Building Blocks Code Never Created**
- Section 3 examples (roles, skills, contracts) exist ONLY in markdown
- No corresponding files in `/code/examples/building-blocks/`
- **Root cause:** Task was never assigned to create these files

**Issue 4: Code References Never Added**
- Plan specified linking inline code to repository files
- 0 references added: `**Full implementation:** See code/examples/XX/file.py`
- **Root cause:** This task was deferred and forgotten

**Issue 5: Critic Agent Review Never Performed**
- Quality review was planned but never executed
- No systematic read-through checking code-to-prose ratio
- **Root cause:** Time pressure, task not tracked

---

## COMPREHENSIVE REMEDIATION PLAN

### Overview

**Total Phases:** 5
**Estimated Effort:** 20-28 hours
**Execution Mode:** Parallel agents + sequential quality checks

---

## PHASE 1: STRUCTURAL FIXES (CRITICAL - BLOCKS PUBLICATION)

**Priority:** P0
**Effort:** 4-6 hours
**Goal:** Make guide complete and structurally sound

### Task 1.1: Replace All Placeholder Sections ⚠️ CRITICAL

**Problem:** 7 sections are placeholders with no content

**Files with content:**
- `research/03-section-drafts/01-introduction.md` (509 lines) ✅
- `research/03-section-drafts/02-core-concepts-by-example.md` (1,285 lines) ✅
- `research/03-section-drafts/04-patterns-and-architectures.md` (569 lines) ✅
- `research/03-section-drafts/05-advanced-concepts.md` (3,466 lines) ✅
- `research/03-section-drafts/06-case-studies.md` (1,273 lines) ✅
- `research/03-section-drafts/07-evaluation-benchmarking.md` (745 lines) ✅
- `research/03-section-drafts/09-appendices.md` (549 lines) ✅

**Actions:**
1. Replace line 72-74 with full content from `01-introduction.md`
2. Replace line 87-89 with full content from `02-core-concepts-by-example.md`
3. Replace line 2750-2752 with content from `04-patterns-and-architectures.md`
4. Replace line 2773-2775 with content from `05-advanced-concepts.md`
5. Replace line 2790-2792 with content from `06-case-studies.md`
6. Replace line 2810-2812 with content from `07-evaluation-benchmarking.md`
7. Replace line 3815-3817 with content from `09-appendices.md`

**Implementation:** Use Edit tool to replace each placeholder section

**Verification:** `grep -c "\[Full section content" master.md` returns 0

**Estimated Time:** 1 hour

---

### Task 1.2: Remove Meta-Content

**Problem:** Production metadata visible in final document

**Lines to remove:**
- Line 13: Review if "Total Length" should be kept (verify word count first)
- Lines 2741-2743: `*Section draft: DATE*`, `*Word count*`, `*Status*`
- Lines 3798-3799: `*Section draft*`, `*Word count*`

**Actions:**
1. Run word count script: `python count_prose_words.py`
2. Update line 13 with accurate count OR remove if inappropriate
3. Delete draft metadata lines

**Verification:** `grep -E "\*(Section draft|Word count|Status):" master.md` returns nothing

**Estimated Time:** 15 minutes

---

### Task 1.3: Add Language Specifiers to Code Blocks

**Problem:** 20+ code blocks lack language specifiers (breaks syntax highlighting)

**Actions:**
1. Search for ` ``` ` (three backticks with no language)
2. Determine appropriate language (`python`, `json`, `yaml`, `bash`, `text`)
3. Add language specifier

**Pattern to find:** `grep -n "^\`\`\`$" master.md`

**Verification:** All code blocks have format ` ```language`

**Estimated Time:** 30 minutes

---

## PHASE 2: CODE-TO-PROSE BALANCE (HIGH PRIORITY)

**Priority:** P1
**Effort:** 10-14 hours
**Goal:** Achieve readable balance (30-60 second code reading rule)

### Task 2.1: Extract Building Blocks Code to Repository

**Problem:** Section 3 has 15 code examples that don't exist as standalone files

**Actions:**

1. **Create directory structure:**
```bash
mkdir -p code/examples/building-blocks/{roles,skills,contracts,ambiguity}
```

2. **Extract code from Section 3 (lines 117-2718):**

**Roles** (lines 137-846):
- `roles/planner.py` (lines 137-221)
- `roles/executor.py` (lines 229-310)
- `roles/critic.py` (lines 318-409)
- `roles/coder.py` (lines 417-510)
- `roles/summarizer.py` (lines 518-609)
- `roles/clarifier.py` (lines 617-721)
- `roles/multi_role_agent.py` (lines 727-846)

**Skills** (lines 847-1144):
- `skills/skills_registry.py` (lines 918-1133)
- `skills/sample-skills/code-reviewer/SKILL.md` (lines 856-914)

**Contracts** (lines 1145-1713):
- `contracts/schema_validation.py` (lines 1317-1490)
- `contracts/multi_agent_contracts.py` (lines 1494-1710)

**Ambiguity** (lines 1714-2340):
- `ambiguity/clarify_strategy.py` (lines 1727-1919)
- `ambiguity/defaults_strategy.py` (lines 1923-2101)
- `ambiguity/multiple_interpretations.py` (lines 2105-2323)

**Complete Example** (lines 2341-2718):
- `complete_example.py` (lines 2345-2715)

3. **For each file:**
   - Extract code from markdown
   - Add proper imports (use PromptClient abstraction)
   - Add if __name__ == "__main__": block
   - Test it runs successfully
   - Add README.md to each subdirectory

**Verification:**
```bash
ls code/examples/building-blocks/*/
python code/examples/building-blocks/roles/planner.py
# All examples run without errors
```

**Estimated Time:** 4 hours

---

### Task 2.2: Replace Long Code Blocks with Excerpts + References

**Problem:** 8 code blocks >200 lines violate "60-second reading" rule

**Target blocks:**

| Lines | Length | File |
|-------|--------|------|
| 11807-12102 | 295 lines | Clarifier-Loop (move to code/) |
| 8512-8789 | 277 lines | PEC (already in code/, add reference) |
| 7577-7835 | 258 lines | Reflexion (already in code/, add reference) |
| 5799-6028 | 229 lines | Tree-of-Thoughts (already in code/, add reference) |
| 12176-12401 | 225 lines | Clarifier Sample (move to code/) |
| 1494-1710 | 216 lines | Multi-Agent Contracts (Task 2.1) |
| 918-1133 | 215 lines | Skills Registry (Task 2.1) |
| 2345-2559 | 214 lines | Complete Example (Task 2.1) |

**Actions for each block:**

1. **If code already exists in repo:**
   - Replace with 20-30 line excerpt showing key concept
   - Add reference: `**Full implementation:** See code/examples/XX/file.py`

2. **If code doesn't exist:**
   - Extract to appropriate code/examples/ file
   - Then replace inline version

**Example transformation:**

**BEFORE (250 lines of code):**
```python
# [250 lines of implementation]
```

**AFTER (30 lines + reference):**
```python
# Key excerpt showing the pattern
class ReActAgent:
    def reason_act_loop(self, task: str, max_steps: int = 5):
        """Core ReAct loop: Thought → Action → Observation."""
        for step in range(max_steps):
            thought = self._generate_thought()
            action = self._decide_action(thought)
            observation = self._execute_action(action)

            if self._is_complete(observation):
                return observation
        # [... 20 more lines showing key logic ...]
```

**Full implementation:** See `code/examples/02-react/basic_react.py`

**Run it:**
```bash
cd code/examples/02-react
python basic_react.py
```

**Estimated Time:** 3 hours

---

### Task 2.3: Add Prose Context to Section 3

**Problem:** Section 3 subsections are 95-100% code with minimal explanation

**Target subsections:**
- Building Block 1: Roles (95% code → target 60% code)
- Building Block 2: Prompt Packs (96% code → target 60% code)
- Building Block 3: I/O Contracts (99% code → target 70% code)
- Building Block 4: Handling Ambiguity (98% code → target 70% code)

**Actions for each role/component:**

1. **Add "When to use" section (3-4 sentences)**
   - Describe use cases
   - Give concrete examples

2. **Add "Key design choices" section (3-4 bullet points)**
   - Explain why code is structured this way
   - Highlight important parameters (temperature, constraints, etc.)

3. **Reduce inline code to 15-20 lines**
   - Show essential structure only
   - Add reference to full implementation

4. **Add "Design notes" after code (2-3 sentences)**
   - Explain what the code accomplishes
   - Note important patterns or techniques

**Example template:**

```markdown
#### 1. Planner Role

**When to use:** Complex multi-step tasks requiring decomposition.
The Planner excels at breaking vague goals into concrete, sequenced
actions. Use when you need explicit task dependencies or resource
allocation planning.

**Key design choices:**
- Low temperature (0.3) ensures deterministic, focused planning
- Explicit constraint "Do NOT execute" prevents scope creep
- Numbered steps format provides clear sequencing
- Resource/dependency specification aids downstream execution

**Simple example:**

```python
PLANNER_ROLE = """You are a strategic planner..."""

def create_plan(goal: str) -> str:
    """Create a structured plan for achieving a goal."""
    # [15 lines showing core pattern]
```

**Design notes:** The planner's job is purely decomposition—it
doesn't implement. This separation enables swapping executors
(human vs agent) without changing the planning logic.

**Full implementation:** See `code/examples/building-blocks/roles/planner.py`
```

**Verification:** Measure prose percentage per subsection (target >30%)

**Estimated Time:** 3 hours

---

### Task 2.4: Add Prose Context to Pattern Implementations

**Problem:** 18 pattern implementation sections have 100% code, 0% prose

**Target sections:** All patterns in Section 4a (lines 3920-14778)

**Actions for each pattern:**

1. **Add "Design approach" (2-3 sentences) before code**
2. **Add "Key components" list (3-5 items, 1 sentence each)**
3. **Add "Design notes" (2-3 bullet points) after code**
4. **Add code reference + run instructions**

**Template:**

```markdown
### Implementation

**Design approach:** This implementation uses a three-phase loop
(plan-execute-critique) with explicit state management. Each phase
is a separate LLM call with specialized prompting.

**Key components:**
- Planner: Decomposes task using low-temperature reasoning
- Executor: Implements each step with access to tools/context
- Critic: Evaluates output quality and suggests improvements

```python
# [20-30 line excerpt showing core pattern]
```

**Design notes:**
- Explicit state tracking enables debugging and human-in-the-loop
- Separate temperature settings per role optimize output quality
- Iteration limit prevents infinite refinement loops

**Full implementation:** See `code/examples/04-planner-executor-critic/basic_pec.py`

**Run it:**
```bash
cd code/examples/04-planner-executor-critic
python basic_pec.py
```
```

**Verification:** No implementation section has 0 prose lines

**Estimated Time:** 4 hours

---

## PHASE 3: CODE REFERENCES & FILE CREATION

**Priority:** P1
**Effort:** 3-4 hours
**Goal:** All code is runnable, all references are accurate

### Task 3.1: Add Code References Throughout Guide

**Problem:** 0 references to code/ directory (should be ~40)

**Locations needing references:**

1. **Section 3 - Building Blocks:** 15 references
   - After each role example (7)
   - After each skills example (2)
   - After each contract example (2)
   - After each ambiguity example (3)
   - After complete example (1)

2. **Section 4a - Patterns:** 15 references
   - After each pattern implementation

3. **Section 6 - Case Studies:** 3 references
   - After each case study code block

**Format:**
```markdown
**Full implementation:** See `code/examples/XX-pattern/file.py`

**Run it:**
```bash
cd code/examples/XX-pattern
python file.py
```
```

**Verification:** `grep -c "Full implementation:" master.md` returns ~40

**Estimated Time:** 1 hour

---

### Task 3.2: Verify All Referenced Code Files Exist

**Problem:** Must ensure all references point to real files

**Actions:**

1. Extract all code references from guide
2. For each reference, verify file exists
3. Run each file to ensure it works
4. Fix broken imports or missing dependencies

**Script to verify:**
```bash
# Extract all referenced files
grep -o "code/examples/[^)]*\.py" master.md | sort -u > referenced_files.txt

# Check each exists
while read file; do
  if [ ! -f "$file" ]; then
    echo "MISSING: $file"
  fi
done < referenced_files.txt

# Test each runs
while read file; do
  echo "Testing: $file"
  python "$file" || echo "FAILED: $file"
done < referenced_files.txt
```

**Verification:** All referenced files exist and run successfully

**Estimated Time:** 2 hours

---

## PHASE 4: CRITIC AGENT REVIEW

**Priority:** P1
**Effort:** 2-3 hours
**Goal:** Systematic quality review by LLM critic

### Task 4.1: Create Critic Agent for Guide Review

**Purpose:** Automated quality checks beyond manual review

**Critic agent checks:**

1. **Code-to-prose ratio** (by section)
   - Flag any section >80% code
   - Flag any subsection >90% code

2. **Code block length**
   - Flag blocks >100 lines
   - Flag blocks >200 lines (critical)

3. **Prose quality**
   - Flag sections <50 words between code blocks
   - Flag missing transitions between concepts
   - Flag undefined technical terms

4. **Structure**
   - Verify all sections present (no placeholders)
   - Verify all code blocks have language specifiers
   - Verify all code references point to real files

5. **30-60 Second Rule**
   - Estimate reading time for each code block
   - Flag violations of "no >60 seconds of code reading"

**Implementation:**

```python
# code/scripts/guide_critic.py
def review_guide(guide_path: str) -> dict:
    """Run comprehensive quality checks on guide."""
    issues = {
        'placeholders': [],
        'long_code_blocks': [],
        'code_heavy_sections': [],
        'missing_references': [],
        'formatting_issues': []
    }

    # [Implement each check]

    return issues

def generate_report(issues: dict) -> str:
    """Generate markdown report of issues found."""
    # [Format as markdown]
```

**Verification:** Critic finds 0 critical issues

**Estimated Time:** 1.5 hours

---

### Task 4.2: Human Readthrough with Critic Report

**Purpose:** Final human validation with LLM-generated guidance

**Process:**

1. Run critic agent, generate issue report
2. Human reads guide start-to-finish with report in hand
3. Verify each critic-flagged issue is real or false positive
4. Note additional issues critic missed
5. Prioritize fixes

**Verification:** Human approves guide as publication-ready

**Estimated Time:** 1.5 hours

---

## PHASE 5: FINAL POLISH

**Priority:** P2
**Effort:** 3-4 hours
**Goal:** Professional finish

### Task 5.1: Break Down 100-150 Line Code Blocks

**Problem:** 18 code blocks between 100-150 lines

**Options for each block:**

1. **Preferred:** Move to external file, replace with excerpt
2. **Alternative:** Break into 2-3 smaller annotated sections with prose between

**Actions:**
1. Review each 100-150 line block
2. Decide: extract to file OR break into sections
3. Implement chosen approach

**Verification:** <5 blocks >100 lines remain

**Estimated Time:** 2 hours

---

### Task 5.2: Add Cross-References

**Purpose:** Help readers navigate related content

**Actions:**

1. **Pattern cross-references**
   - When Pattern A mentions Pattern B, add link
   - Format: `See [Pattern Name](#pattern-anchor)`

2. **"Related Patterns" sections**
   - At end of each pattern, list 3-5 related patterns with 1-sentence description

3. **Section cross-references**
   - Link forward: "We'll explore this in Section X"
   - Link backward: "As discussed in Section X"

**Verification:** Spot-check 10 patterns have "Related Patterns"

**Estimated Time:** 1 hour

---

### Task 5.3: Verify Word Count and Metadata

**Purpose:** Ensure frontmatter is accurate

**Actions:**

1. Run `python count_prose_words.py` on final guide
2. Count patterns (should be 15)
3. Count case studies (should be 3)
4. Count code examples (should be 40+)
5. Update line 13 with accurate stats

**Verification:** Frontmatter matches actual content

**Estimated Time:** 15 minutes

---

## EXECUTION STRATEGY

### Parallel Agent Approach

**Session 1: Structural Fixes (Phase 1)**
- Task 1.1: Replace placeholders (1 agent)
- Task 1.2: Remove meta-content (1 agent)
- Task 1.3: Add language specifiers (1 agent)
- **Parallel execution:** 3 agents, ~1 hour total

**Session 2: Code Extraction (Phase 2, Part 1)**
- Task 2.1: Extract building blocks code (1 agent)
- Task 2.2: Replace long code blocks with excerpts (1 agent)
- **Parallel execution:** 2 agents, ~4 hours total

**Session 3: Prose Addition (Phase 2, Part 2)**
- Task 2.3: Add prose to Section 3 (1 agent)
- Task 2.4: Add prose to pattern implementations (1 agent)
- **Parallel execution:** 2 agents, ~4 hours total

**Session 4: References & Validation (Phase 3)**
- Task 3.1: Add code references (1 agent)
- Task 3.2: Verify referenced files exist (1 agent)
- **Parallel execution:** 2 agents, ~2 hours total

**Session 5: Critic Review (Phase 4)**
- Task 4.1: Create & run critic agent (1 agent)
- Task 4.2: Human readthrough (human + critic report)
- **Sequential execution:** ~3 hours total

**Session 6: Final Polish (Phase 5)**
- Tasks 5.1-5.3: Final tweaks
- **Sequential execution:** ~2 hours total

**Total Estimated Time:** 16-20 hours (with parallelization)

---

## SUCCESS CRITERIA

### Quantitative Metrics

- ✅ 0 placeholder sections
- ✅ 0 production metadata lines
- ✅ 100% code blocks have language specifiers
- ✅ 0 code blocks >200 lines
- ✅ <5 code blocks >100 lines
- ✅ Section 3: 50-60% prose (currently 31%)
- ✅ Implementation sections: 30-40% prose (currently 0-5%)
- ✅ 40+ code references to repository
- ✅ All referenced code files exist and run

### Qualitative Metrics

- ✅ 30-60 second rule: No section requires >90 seconds of code reading
- ✅ Narrative flow: Prose reads engagingly, not as reference material
- ✅ Code clarity: Inline examples are illustrative, not comprehensive
- ✅ Professional presentation: No WIP artifacts, clean formatting
- ✅ Human approval: Guide passes readthrough test

---

## RISK MITIGATION

### Risk 1: Integration Breaks Existing Content

**Mitigation:**
- Create backup before each phase
- Test after each agent completes work
- Use git branching for major changes

### Risk 2: Code Examples Don't Run

**Mitigation:**
- Test each extracted file immediately after creation
- Use common PromptClient abstraction (already working)
- Add error handling and logging to all examples

### Risk 3: Time Overrun

**Mitigation:**
- Prioritize P0 and P1 tasks
- P2 tasks are optional enhancements
- Set time boxes per task

### Risk 4: Prose Quality Degrades

**Mitigation:**
- Human reviews all generated prose
- Use critic agent to flag generic/bland writing
- Edit for voice consistency

---

## APPENDIX: ORIGINAL REQUIREMENTS TRACEABILITY

### How Requirements Were Lost

**Requirement:** "Code blocks are minimal, showing only essential logic"
**Original Plan:** Phase 1B - Create code placeholders
**What Happened:** Phase 1B was skipped, code was inlined
**Fix:** Phase 2, Tasks 2.1-2.2

**Requirement:** "Full implementations in code repository"
**Original Plan:** Phase 1A - Extract code to repo
**What Happened:** Patterns were extracted (1-15), but Building Blocks (Section 3) were not
**Fix:** Phase 2, Task 2.1

**Requirement:** "Placeholder format: `# Full: repo/path/to/file.py`"
**Original Plan:** Phase 1B
**What Happened:** Never implemented
**Fix:** Phase 3, Task 3.1 (using better format with "Run it" instructions)

**Requirement:** "Code reading: 30-60 seconds max"
**Original Plan:** Implied in "minimal code blocks"
**What Happened:** 8 blocks >200 lines, 26 blocks >100 lines
**Fix:** Phase 2, Task 2.2; Phase 5, Task 5.1

**Requirement:** "Critic agent review"
**Original Plan:** Phase 4, Task 20 (Final polish)
**What Happened:** Never executed due to time pressure
**Fix:** Phase 4, Tasks 4.1-4.2

---

## NEXT STEPS

1. **Review this plan** with user
2. **Get approval** to proceed
3. **Execute Phase 1** (structural fixes) first
4. **Checkpoint:** Verify Phase 1 before continuing
5. **Execute remaining phases** in order
6. **Final human review** before declaring complete

**Estimated completion:** 16-20 hours from approval
