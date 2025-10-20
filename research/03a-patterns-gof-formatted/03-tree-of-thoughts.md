# Tree-of-Thoughts Pattern

## Pattern Name and Classification

**Name:** Tree-of-Thoughts (ToT)
**Classification:** Reasoning Structure Pattern
**Category:** Behavioral Pattern

---

## Intent

Enable deliberate problem-solving by exploring multiple reasoning paths in a tree structure, allowing the language model to evaluate different approaches, backtrack from dead ends, and systematically search through the solution space for problems requiring strategic exploration.

---

## Also Known As

- Branching Reasoning Pattern
- Exploratory Thought Pattern
- Search-Based Reasoning
- Multi-Path Deliberation

---

## Motivation

### Problem Scenario

You're building a creative writing assistant that needs to solve this task:

> "Write a coherent 4-sentence passage where each sentence must start with the last word of the previous sentence."

Using Chain-of-Thought (linear reasoning):
```
Thought: I'll write sentence 1, then sentence 2, etc.
Sentence 1: "The cat sat on the mat."
Sentence 2: "Mat is a common floor covering."
Sentence 3: "Covering protects the floor from damage."
Sentence 4: "Damage can be expensive to repair."
```

This works, but what if sentence 2 leads to a dead end? Chain-of-Thought cannot backtrack—it's committed to a single linear path. The quality depends entirely on the first choices made.

### Solution

Tree-of-Thoughts explores multiple possibilities at each step:

```
Start: "The cat sat on the mat."
  ↓
Branch into 3 options for sentence 2:
├─ "Mat is where my cat loves to sleep." [Evaluate: Good continuity ✓]
├─ "Mat was made in ancient Persia." [Evaluate: Awkward shift ✗]
└─ "Mat provides comfort for tired feet." [Evaluate: Changes focus ⚠]
  ↓
Choose best path, continue branching...
```

By maintaining multiple reasoning paths, evaluating them, and pruning poor options, ToT finds better solutions for problems requiring search and exploration.

---

## Applicability

Use Tree-of-Thoughts when:

- **Multiple valid approaches exist:** Problem has various solution strategies
- **Exploration beneficial:** Early mistakes can be corrected by backtracking
- **Creative tasks:** Writing, design, planning where iteration improves quality
- **Strategic planning:** Game playing, puzzle solving, optimization
- **Quality matters more than speed:** Willing to trade computation for better results
- **Evaluation possible:** Can assess quality of intermediate steps

Do NOT use when:
- **Single clear path exists:** Straightforward problems don't need branching
- **Speed is critical:** ToT requires multiple LLM calls per step
- **Cannot evaluate intermediate steps:** No way to judge partial solutions
- **Limited compute budget:** Tree exploration is expensive
- **Simple queries:** Overkill for basic question-answering

---

## Structure

### Tree Architecture

```
                    Root (Problem)
                         |
        ┌────────────────┼────────────────┐
        │                │                │
    Thought 1.1      Thought 1.2      Thought 1.3
    [Evaluate]       [Evaluate]       [Evaluate]
        │                │                │
    [Prune?]         [Keep?]          [Prune?]
        │                │
        ├──────┬─────────┼─────┬──────
        │      │         │     │
    T-2.1  T-2.2    T-2.3  T-2.4
   [Eval] [Eval]   [Eval] [Eval]
        │                     │
     Solution            Solution
```

### Process Flow

```
┌─────────────────────────────────────┐
│  1. Generate multiple thoughts      │
│     (branching factor = k)          │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│  2. Evaluate each thought           │
│     (scoring/ranking)               │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│  3. Select best b thoughts          │
│     (beam width = b)                │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│  4. Expand selected thoughts        │
│     (depth + 1)                     │
└─────────────────────────────────────┘
              ↓
         [Repeat until solution]
```

---

## Participants

### 1. ToT Controller
**Responsibilities:**
- Manages the tree structure (nodes, branches)
- Implements search strategy (BFS, DFS, beam search)
- Tracks explored paths and depth
- Decides when to terminate search

### 2. Thought Generator (LLM)
**Responsibilities:**
- Generates multiple candidate thoughts at each step
- Proposes branching factor k options
- Creates diverse alternatives

### 3. Thought Evaluator (LLM or Heuristic)
**Responsibilities:**
- Scores/ranks candidate thoughts
- Determines which paths are promising
- May use LLM self-evaluation or external metrics

### 4. Tree Node
**Responsibilities:**
- Stores thought content
- Maintains parent/child relationships
- Holds evaluation score
- Tracks path from root

### 5. Search Strategy
**Responsibilities:**
- Determines exploration order (BFS, DFS, best-first)
- Implements beam width limiting
- Handles backtracking logic

---

## Collaborations

### Interaction Sequence

1. **ToT Controller** initializes tree with problem as root
2. **Loop** (until solution found or budget exhausted):
   - **Controller** selects node(s) to expand
   - **Thought Generator** creates k candidate thoughts
   - **Thought Evaluator** scores each candidate
   - **Controller** selects top b thoughts (beam search)
   - **Controller** adds selected thoughts as tree nodes
   - **Controller** checks for solution
3. **Controller** returns best solution path

### Sequence Diagram

```
Controller  ThoughtGen  Evaluator  Tree
    |           |          |        |
    |---init----|----------|------->|
    |           |          |        |
    |--select node---------|------->|
    |           |          |        |
    |--generate k thoughts->|       |
    |<--thoughts--|         |       |
    |           |          |        |
    |--------evaluate------>|       |
    |<--scores--|          |        |
    |           |          |        |
    |--select top b--------|------->|
    |           |          |        |
    |--expand nodes--------|------->|
    |           |          |        |
   [repeat until solution]
    |           |          |        |
    |--extract best path---|------->|
    |<--solution-----------|--------|
```

---

## Consequences

### Benefits

1. **Higher Quality Solutions:**
   - Explores multiple approaches
   - Can recover from poor initial choices
   - Finds globally better solutions vs greedy methods

2. **Systematic Exploration:**
   - Structured search through solution space
   - Avoids getting stuck in local optima
   - Backtracking enables course correction

3. **Transparency:**
   - Tree structure shows reasoning process
   - Can explain why certain paths were chosen
   - Evaluation scores provide interpretability

4. **Handles Complex Problems:**
   - Effective for creative, strategic, and planning tasks
   - Works well when problem requires look-ahead
   - Suitable for constraint satisfaction

5. **Flexible Search Strategies:**
   - Can use BFS, DFS, beam search, A*, etc.
   - Adaptable to problem characteristics
   - Trade-off exploration vs exploitation

### Drawbacks

1. **High Computational Cost:**
   - Multiple LLM calls per step (k generations + evaluations)
   - Tree grows exponentially without pruning
   - Much more expensive than Chain-of-Thought

2. **Increased Latency:**
   - Exploration takes time
   - Not suitable for real-time applications
   - Users must wait for tree search

3. **Requires Good Evaluation:**
   - Poor evaluation function → explores wrong paths
   - Self-evaluation can be unreliable
   - May need domain-specific heuristics

4. **Complexity:**
   - More components than simpler patterns
   - Requires tuning (branching factor, beam width, depth)
   - Implementation is non-trivial

5. **May Over-Explore:**
   - Can waste computation on unnecessary branches
   - Diminishing returns beyond certain depth
   - Needs good stopping criteria

---

## Implementation

### Core Tree-of-Thoughts Implementation

```python
from typing import List, Dict, Optional, Callable
import anthropic
from dataclasses import dataclass
from collections import deque

@dataclass
class ThoughtNode:
    """Represents a node in the thought tree."""
    content: str
    parent: Optional['ThoughtNode']
    children: List['ThoughtNode']
    depth: int
    score: float
    path: List[str]

    def __init__(self, content: str, parent: Optional['ThoughtNode'] = None):
        self.content = content
        self.parent = parent
        self.children = []
        self.depth = 0 if parent is None else parent.depth + 1
        self.score = 0.0
        self.path = [] if parent is None else parent.path + [content]


class TreeOfThoughts:
    """
    Implements Tree-of-Thoughts pattern with beam search.
    """

    def __init__(
        self,
        api_key: str,
        branching_factor: int = 3,
        beam_width: int = 2,
        max_depth: int = 5,
        model: str = "claude-sonnet-4-5"
    ):
        """
        Args:
            api_key: Anthropic API key
            branching_factor: Number of thoughts to generate per node
            beam_width: Number of best thoughts to keep per level
            max_depth: Maximum tree depth
            model: Model to use
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.k = branching_factor
        self.b = beam_width
        self.max_depth = max_depth
        self.model = model

    def solve(self, problem: str, task_description: str) -> Dict:
        """
        Solve problem using Tree-of-Thoughts.

        Args:
            problem: The problem to solve
            task_description: Description of the task for thought generation

        Returns:
            dict with 'solution', 'path', 'tree_size'
        """
        # Initialize tree with problem as root
        root = ThoughtNode(problem)
        tree_size = 1

        # Beam search
        current_beam = [root]

        for depth in range(self.max_depth):
            next_beam = []

            for node in current_beam:
                # Generate k candidate thoughts
                candidates = self._generate_thoughts(
                    node.content,
                    task_description,
                    depth
                )

                # Evaluate candidates
                evaluated = self._evaluate_thoughts(candidates, task_description)

                # Create child nodes
                for thought, score in evaluated:
                    child = ThoughtNode(thought, parent=node)
                    child.score = score
                    node.children.append(child)
                    next_beam.append(child)
                    tree_size += 1

            # Select top b thoughts for next level (beam width)
            next_beam.sort(key=lambda n: n.score, reverse=True)
            current_beam = next_beam[:self.b]

            # Check if any node is a solution
            for node in current_beam:
                if self._is_solution(node.content, problem):
                    return {
                        'solution': node.content,
                        'path': node.path,
                        'tree_size': tree_size,
                        'depth': node.depth
                    }

        # Return best node found
        best = max(current_beam, key=lambda n: n.score)
        return {
            'solution': best.content,
            'path': best.path,
            'tree_size': tree_size,
            'depth': best.depth
        }

    def _generate_thoughts(
        self,
        current_state: str,
        task_description: str,
        depth: int
    ) -> List[str]:
        """Generate k candidate thoughts from current state."""
        prompt = f"""{task_description}

Current state:
{current_state}

Generate {self.k} diverse next steps or thoughts to continue solving this problem.
Provide exactly {self.k} options, each on a new line starting with a number.

Options:"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        output = response.content[0].text
        thoughts = []

        for line in output.strip().split('\n'):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-')):
                # Remove numbering
                thought = line.lstrip('0123456789.-) ').strip()
                if thought:
                    thoughts.append(thought)

        return thoughts[:self.k]

    def _evaluate_thoughts(
        self,
        thoughts: List[str],
        task_description: str
    ) -> List[tuple]:
        """Evaluate and score thoughts."""
        prompt = f"""{task_description}

Evaluate the following thoughts/approaches on a scale of 1-10:
(1 = poor, 10 = excellent)

Consider: coherence, feasibility, progress toward solution.

Thoughts:
"""
        for i, thought in enumerate(thoughts, 1):
            prompt += f"{i}. {thought}\n"

        prompt += "\nProvide scores as: 1: [score], 2: [score], etc."

        response = self.client.messages.create(
            model=self.model,
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}]
        )

        output = response.content[0].text
        scores = []

        # Parse scores
        for line in output.strip().split('\n'):
            if ':' in line:
                try:
                    score_str = line.split(':')[-1].strip()
                    score = float(score_str.split()[0])
                    scores.append(score)
                except:
                    scores.append(5.0)  # default

        # Ensure we have a score for each thought
        while len(scores) < len(thoughts):
            scores.append(5.0)

        return list(zip(thoughts, scores[:len(thoughts)]))

    def _is_solution(self, state: str, problem: str) -> bool:
        """Check if current state is a valid solution."""
        # Simple heuristic: check if state addresses all parts of problem
        # In production, use more sophisticated validation
        return len(state) > len(problem) * 1.5


# Usage Example
def creative_writing_task():
    """Example: 4-sentence story with word-chaining constraint."""
    tot = TreeOfThoughts(
        api_key="your-api-key",
        branching_factor=3,
        beam_width=2,
        max_depth=4
    )

    problem = "Write a coherent passage."
    task = """Create a 4-sentence passage where each sentence starts with
the last word of the previous sentence. The passage should tell a coherent story.

Start with: "The cat sat on the mat."
"""

    result = tot.solve(problem, task)

    print("Solution Path:")
    for i, step in enumerate(result['path']):
        print(f"\nStep {i}: {step}")

    print(f"\n\nFinal Solution:\n{result['solution']}")
    print(f"\nTree Size: {result['tree_size']} nodes")
    print(f"Depth: {result['depth']}")
```

### Beam Search Variant

```python
class BeamSearchToT:
    """Simplified ToT using pure beam search."""

    def __init__(self, api_key: str, beam_width: int = 3):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.beam_width = beam_width

    def solve(self, problem: str, max_steps: int = 5) -> str:
        """Solve using beam search."""
        # Initialize beam with problem
        beam = [(problem, 0.0, [problem])]  # (state, score, path)

        for step in range(max_steps):
            candidates = []

            for state, score, path in beam:
                # Generate next steps
                next_states = self._generate_next(state, step)

                for next_state in next_states:
                    # Evaluate
                    new_score = self._evaluate(next_state)
                    new_path = path + [next_state]
                    candidates.append((next_state, new_score, new_path))

            # Keep top beam_width candidates
            beam = sorted(candidates, key=lambda x: x[1], reverse=True)
            beam = beam[:self.beam_width]

        # Return best solution
        best_state, best_score, best_path = beam[0]
        return best_state
```

---

## Sample Code

### Game of 24 Example

```python
"""
Game of 24: Given 4 numbers, use +, -, *, / to make 24.
Example: [4, 7, 8, 8] → (8 / 8) * (4 + 7) * 2? NO
         → 8 * (7 - 4 + 8 / 8)? NO
         → (8 - 4) * (7 - 8/8)? NO
         ... search continues
"""

class GameOf24ToT:
    """Solve Game of 24 using Tree-of-Thoughts."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def solve(self, numbers: List[int]) -> Dict:
        """Find expression that equals 24."""
        root = ThoughtNode(f"Numbers: {numbers}")
        queue = deque([root])
        explored = 0
        max_nodes = 100

        while queue and explored < max_nodes:
            node = queue.popleft()
            explored += 1

            # Generate possible next operations
            operations = self._generate_operations(node.path[-1])

            for op in operations:
                # Evaluate if this operation is promising
                score = self._evaluate_operation(op)

                if score > 0.5:  # Threshold
                    child = ThoughtNode(op, parent=node)
                    child.score = score
                    node.children.append(child)

                    # Check if solution
                    if self._check_solution(op):
                        return {
                            'solution': op,
                            'path': child.path,
                            'nodes_explored': explored
                        }

                    queue.append(child)

        return {'solution': None, 'nodes_explored': explored}

    def _generate_operations(self, state: str) -> List[str]:
        """Generate next possible operations."""
        prompt = f"""Given state: {state}

Generate 3 different ways to combine numbers using +, -, *, /.
List only the expressions, one per line."""

        response = self.client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}]
        )

        return [line.strip() for line in response.content[0].text.strip().split('\n') if line.strip()]

    def _evaluate_operation(self, operation: str) -> float:
        """Evaluate if operation is promising."""
        try:
            result = eval(operation.split('=')[0] if '=' in operation else operation)
            # Score based on proximity to 24
            distance = abs(result - 24)
            return max(0, 1 - distance / 24)
        except:
            return 0.0

    def _check_solution(self, operation: str) -> bool:
        """Check if operation equals 24."""
        try:
            result = eval(operation.split('=')[0] if '=' in operation else operation)
            return abs(result - 24) < 0.001
        except:
            return False


# Usage
solver = GameOf24ToT(api_key="your-key")
result = solver.solve([4, 7, 8, 8])
print(f"Solution: {result['solution']}")
print(f"Nodes explored: {result['nodes_explored']}")
```

---

## Known Uses

### Academic Research
- **Yao et al. (2023):** "Tree of Thoughts: Deliberate Problem Solving with Large Language Models"
  - Applied to Game of 24, Creative Writing, Crosswords
  - Demonstrated significant improvements over CoT on strategic tasks

### Applications

1. **Creative Writing:**
   - Story generation with coherence constraints
   - Poetry with rhyme/meter requirements
   - Constrained writing tasks

2. **Planning:**
   - Travel itineraries with multiple constraints
   - Project planning with dependencies
   - Resource allocation optimization

3. **Puzzle Solving:**
   - Game of 24, Sudoku, logic puzzles
   - Strategic board games
   - Constraint satisfaction problems

4. **Code Generation:**
   - Exploring different implementation approaches
   - Refactoring with multiple options
   - Algorithm design

---

## Related Patterns

### Extends
- **Chain-of-Thought:** ToT adds branching and backtracking to linear reasoning

### Compared To
- **Graph-of-Thoughts:** More general; ToT is tree-constrained graph

### Composed With
- **Self-Consistency:** Can run ToT multiple times and vote
- **Evaluation Patterns:** Needs good evaluation function

### Alternatives
- **Chain-of-Thought:** Simpler, faster, but no backtracking
- **ReAct:** Uses actions instead of pure reasoning
- **Graph-of-Thoughts:** More flexible structure

### Leads To
- **Monte Carlo Tree Search:** Game-playing with ToT structure
- **Beam Search Decoding:** Text generation variant

---

## References

1. Yao, S., Yu, D., Zhao, J., Shafran, I., Griffiths, T. L., Cao, Y., & Narasimhan, K. (2023). *Tree of thoughts: Deliberate problem solving with large language models.* arXiv:2305.10601. https://arxiv.org/abs/2305.10601

2. Yao, S., et al. (2024). *Demystifying chains, trees, and graphs of thoughts.* arXiv:2401.14295. https://arxiv.org/abs/2401.14295

3. PromptingGuide.ai. *Tree of Thoughts.* https://www.promptingguide.ai/techniques/tot

4. Cameron R. Wolfe. *Tree of Thoughts Prompting.* https://cameronrwolfe.substack.com/p/tree-of-thoughts-prompting

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
