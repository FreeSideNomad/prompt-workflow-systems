# Chain-of-Thought Pattern

## Pattern Name and Classification

**Name:** Chain-of-Thought (CoT)
**Classification:** Reasoning Structure Pattern
**Category:** Behavioral Pattern

---

## Intent

Enable large language models to perform complex reasoning tasks by explicitly generating intermediate reasoning steps before producing a final answer, thereby improving accuracy on problems requiring multi-step logical deduction.

---

## Also Known As

- Step-by-Step Reasoning
- Intermediate Reasoning Pattern
- Explicit Reasoning Chain

---

## Motivation

### Problem Scenario

You're building an educational assistant that helps students solve mathematical word problems. When asked:

> "A store has 15 apples. They sell 7 apples in the morning and receive a delivery of 12 apples in the afternoon. How many apples does the store have at the end of the day?"

A standard LLM prompt might directly produce an answer (possibly incorrect), without showing the reasoning process. This makes it:
- Hard to verify correctness
- Difficult for students to learn the problem-solving approach
- More prone to errors in multi-step reasoning
- Opaque when mistakes occur

### Solution

The Chain-of-Thought pattern prompts the LLM to explicitly articulate each reasoning step:

```
Let's solve this step by step:
1. Starting apples: 15
2. After morning sales: 15 - 7 = 8 apples
3. After afternoon delivery: 8 + 12 = 20 apples
Therefore, the store has 20 apples at the end of the day.
```

By making reasoning explicit, the pattern improves accuracy, provides educational value, and enables debugging of the reasoning process.

---

## Applicability

Use Chain-of-Thought when:

- **Complex reasoning required:** Multi-step arithmetic, logical deduction, or commonsense reasoning
- **Accuracy is critical:** Healthcare, finance, education, or safety-critical domains
- **Transparency needed:** Users need to understand *how* the answer was derived
- **Debugging reasoning:** You need to identify where the LLM's logic breaks down
- **Educational contexts:** Teaching problem-solving approaches
- **Few-shot learning:** You can provide 2-4 example demonstrations

Do NOT use when:
- Simple, single-step queries (overhead not justified)
- Creative or open-ended generation (constrains creativity)
- Extremely high-latency requirements (CoT increases token generation)

---

## Structure

### Conceptual Flow

```
Input Problem
     ↓
Few-Shot Examples (with reasoning chains)
     ↓
Target Problem
     ↓
[LLM generates intermediate steps]
     ↓
Step 1: ...
Step 2: ...
Step 3: ...
     ↓
Final Answer
```

### Prompt Structure

```markdown
[System Instructions: Encourage step-by-step reasoning]

[Few-Shot Examples:]
Example 1:
Q: [Problem]
A: Let's think step by step.
   Step 1: [Reasoning]
   Step 2: [Reasoning]
   ...
   Therefore, [Answer]

Example 2:
Q: [Problem]
A: Let's think step by step.
   ...

[Target Question:]
Q: [Your actual problem]
A: Let's think step by step.
```

---

## Participants

### 1. Prompter (Developer/User)
**Responsibilities:**
- Craft few-shot examples demonstrating reasoning chains
- Select appropriate problems as demonstrations
- Formulate the target question clearly

### 2. LLM (Language Model)
**Responsibilities:**
- Generate intermediate reasoning steps
- Follow the demonstrated pattern
- Produce a final answer based on the reasoning chain

### 3. Reasoning Chain (Output)
**Responsibilities:**
- Make logical steps explicit
- Connect premises to conclusions
- Enable verification of correctness

---

## Collaborations

1. **Prompter** provides few-shot examples with explicit reasoning chains
2. **LLM** learns the pattern from examples
3. **LLM** applies pattern to target question, generating intermediate steps
4. **Reasoning Chain** emerges as structured output
5. **Prompter/User** validates reasoning and extracts final answer

### Sequence Diagram

```
Prompter          LLM                Output
   |               |                   |
   |--Examples---->|                   |
   |--Question---->|                   |
   |               |--Generate Step 1->|
   |               |--Generate Step 2->|
   |               |--Generate Step 3->|
   |               |--Final Answer---->|
   |<-Reasoning Chain----------------- |
```

---

## Consequences

### Benefits

1. **Improved Accuracy:**
   - Wei et al. (2022) demonstrated significant improvements on arithmetic and commonsense reasoning tasks
   - Reduces logical errors in multi-step problems

2. **Transparency:**
   - Users can verify each reasoning step
   - Easier to identify where reasoning fails

3. **Educational Value:**
   - Students learn problem-solving approaches
   - Demonstrates thinking process, not just answers

4. **Debuggability:**
   - Pinpoint exact step where logic breaks down
   - Iterate on specific reasoning flaws

5. **Generalization:**
   - Works across diverse reasoning tasks
   - Minimal task-specific engineering

### Drawbacks

1. **Increased Latency:**
   - Generates more tokens (reasoning steps + answer)
   - Higher computational cost

2. **Token Cost:**
   - Input: Few-shot examples consume context window
   - Output: Reasoning chain increases generation cost

3. **Not Always Necessary:**
   - Overkill for simple queries
   - May constrain creative tasks

4. **Dependent on Examples:**
   - Quality of reasoning depends on demonstration examples
   - Poorly chosen examples can mislead the model

5. **Potential for Hallucinated Reasoning:**
   - LLM may generate plausible-sounding but incorrect reasoning
   - Requires validation of steps, not just final answer

---

## Implementation

### Basic Implementation

```python
def chain_of_thought_prompt(question: str, examples: list[dict]) -> str:
    """
    Constructs a Chain-of-Thought prompt with few-shot examples.

    Args:
        question: The target question to answer
        examples: List of {"question": str, "reasoning": str} dicts

    Returns:
        Formatted prompt string
    """
    prompt = "Answer the following questions by thinking step by step.\n\n"

    # Add few-shot examples
    for ex in examples:
        prompt += f"Q: {ex['question']}\n"
        prompt += f"A: {ex['reasoning']}\n\n"

    # Add target question
    prompt += f"Q: {question}\n"
    prompt += "A: Let's think step by step.\n"

    return prompt


# Example usage
examples = [
    {
        "question": "If I have 3 apples and buy 2 more, how many do I have?",
        "reasoning": "Let's think step by step.\n1. Starting apples: 3\n2. Apples bought: 2\n3. Total: 3 + 2 = 5\nTherefore, I have 5 apples."
    },
    {
        "question": "A train travels 60 miles in 1 hour. How far in 3 hours?",
        "reasoning": "Let's think step by step.\n1. Speed: 60 miles per hour\n2. Time: 3 hours\n3. Distance = Speed × Time = 60 × 3 = 180 miles\nTherefore, 180 miles."
    }
]

question = "A store has 15 apples. They sell 7 and receive 12. How many total?"
prompt = chain_of_thought_prompt(question, examples)
```

### Advanced: Zero-Shot CoT

```python
def zero_shot_cot_prompt(question: str) -> str:
    """
    Zero-shot Chain-of-Thought using trigger phrase.
    (Kojima et al., 2022 - "Let's think step by step")
    """
    return f"{question}\n\nLet's think step by step."


# Usage
prompt = zero_shot_cot_prompt(
    "If 5 machines make 5 widgets in 5 minutes, how long for 100 machines to make 100 widgets?"
)
```

### Techniques and Pitfalls

**Best Practices:**

1. **Quality Examples:** Use clear, correct reasoning in demonstrations
2. **Consistent Format:** Maintain uniform structure across examples
3. **Appropriate Complexity:** Match example complexity to target task
4. **Trigger Phrases:** Use explicit prompts like "Let's think step by step"
5. **Validation:** Verify reasoning steps, not just final answers

**Common Pitfalls:**

1. **Too Few Examples:** 2-4 examples typically needed for few-shot
2. **Inconsistent Reasoning:** Examples with different formats confuse the model
3. **Overuse:** Applying to simple tasks wastes tokens
4. **Blind Trust:** Assuming plausible reasoning is correct reasoning
5. **Long Chains:** Very long reasoning chains may lose coherence

### Language-Specific Considerations

**Python/LangChain:**
```python
from langchain.prompts import FewShotPromptTemplate, PromptTemplate

example_prompt = PromptTemplate(
    input_variables=["question", "reasoning"],
    template="Q: {question}\nA: {reasoning}"
)

cot_prompt = FewShotPromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
    prefix="Answer questions by thinking step by step.\n\n",
    suffix="Q: {input}\nA: Let's think step by step.",
    input_variables=["input"]
)
```

**Markdown/YAML (Skills):**
```yaml
name: chain-of-thought-math
description: Solve mathematical problems using step-by-step reasoning

instructions: |
  When solving mathematical problems, always:
  1. Break down the problem into clear steps
  2. Show all intermediate calculations
  3. State the final answer explicitly

examples:
  - question: "12 × 15 = ?"
    answer: |
      Let's calculate step by step:
      1. 12 × 10 = 120
      2. 12 × 5 = 60
      3. Total: 120 + 60 = 180
      Therefore, 12 × 15 = 180
```

---

## Sample Code

### Complete Example: Math Word Problem Solver

```python
from typing import List, Dict
import anthropic

class ChainOfThoughtSolver:
    """Solves problems using Chain-of-Thought reasoning."""

    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

        # Few-shot examples for math word problems
        self.examples = [
            {
                "question": "A bakery made 24 cupcakes. They sold 9 in the morning and 7 in the afternoon. How many are left?",
                "reasoning": "Let's solve this step by step:\n1. Starting cupcakes: 24\n2. Sold in morning: 9\n3. After morning: 24 - 9 = 15\n4. Sold in afternoon: 7\n5. Remaining: 15 - 7 = 8\nTherefore, 8 cupcakes are left."
            },
            {
                "question": "If a car travels at 50 mph for 3 hours, how far does it go?",
                "reasoning": "Let's solve this step by step:\n1. Speed: 50 miles per hour\n2. Time: 3 hours\n3. Distance = Speed × Time\n4. Distance = 50 × 3 = 150 miles\nTherefore, the car travels 150 miles."
            }
        ]

    def solve(self, question: str, model: str = "claude-sonnet-4-5") -> Dict[str, str]:
        """
        Solve a problem using Chain-of-Thought reasoning.

        Returns:
            dict with 'reasoning' and 'answer' keys
        """
        prompt = self._build_prompt(question)

        response = self.client.messages.create(
            model=model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        output = response.content[0].text
        return self._parse_output(output)

    def _build_prompt(self, question: str) -> str:
        """Build CoT prompt with few-shot examples."""
        parts = ["Answer the following questions by thinking step by step.\n"]

        for ex in self.examples:
            parts.append(f"Q: {ex['question']}")
            parts.append(f"A: {ex['reasoning']}\n")

        parts.append(f"Q: {question}")
        parts.append("A: Let's think step by step.")

        return "\n".join(parts)

    def _parse_output(self, output: str) -> Dict[str, str]:
        """Extract reasoning chain and final answer."""
        lines = output.strip().split('\n')

        # Find "Therefore" line for answer
        answer = ""
        for line in reversed(lines):
            if "therefore" in line.lower():
                answer = line.split("therefore", 1)[-1].strip(" .,")
                break

        return {
            "reasoning": output.strip(),
            "answer": answer or lines[-1].strip()
        }


# Usage
solver = ChainOfThoughtSolver(api_key="your-api-key")
result = solver.solve(
    "A farmer has 18 chickens. He buys 6 more and then sells 10. How many chickens does he have?"
)

print("Reasoning:")
print(result["reasoning"])
print("\nFinal Answer:", result["answer"])
```

**Output:**
```
Reasoning:
Let's solve this step by step:
1. Starting chickens: 18
2. Chickens bought: 6
3. After buying: 18 + 6 = 24
4. Chickens sold: 10
5. Remaining: 24 - 10 = 14
Therefore, the farmer has 14 chickens.

Final Answer: the farmer has 14 chickens
```

---

## Known Uses

### Academic Research
- **Wei et al. (2022):** "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models"
  - Applied to GSM8K (math), SVAMP (arithmetic), CommonsenseQA
  - Demonstrated significant accuracy improvements on complex reasoning

### Industry Applications
1. **Educational Platforms:** Khan Academy, Duolingo for step-by-step problem solving
2. **Customer Support:** Troubleshooting guides with explicit diagnostic steps
3. **Healthcare:** Clinical decision support showing diagnostic reasoning
4. **Financial Analysis:** Investment recommendations with explicit rationale

### Framework Integration
- **LangChain:** Built-in few-shot templates for CoT
- **Anthropic:** Recommended pattern in "Building Effective Agents"
- **PromptingGuide.ai:** Featured as core prompting technique

---

## Related Patterns

### Extends/Enhances
- **Self-Consistency:** Combines CoT with multiple reasoning paths and majority voting
- **Tree-of-Thoughts:** Extends CoT to branching/exploratory reasoning

### Composed With
- **Few-Shot Learning:** CoT typically uses few-shot demonstrations
- **Template Pattern:** CoT examples follow consistent template structure

### Alternatives
- **Direct Prompting:** Simpler for basic queries, no reasoning chain
- **Zero-Shot CoT:** Uses trigger phrases instead of examples
- **ReAct:** Combines reasoning with external tool execution

### Builds Foundation For
- **Planner-Executor-Critic:** Planner often uses CoT for planning steps
- **Reflexion:** Adds learning/reflection on top of CoT reasoning

---

## References

1. Wei, J., Wang, X., Schuurmans, D., Bosma, M., Ichter, B., Xia, F., ... & Zhou, D. (2022). *Chain-of-thought prompting elicits reasoning in large language models.* arXiv:2201.11903. https://arxiv.org/abs/2201.11903

2. Kojima, T., Gu, S. S., Reid, M., Matsuo, Y., & Iwasawa, Y. (2022). *Large language models are zero-shot reasoners.* arXiv:2205.11916.

3. Anthropic. (2024). *Building Effective Agents.* https://www.anthropic.com/research/building-effective-agents

4. PromptingGuide.ai. *Chain-of-Thought Prompting.* https://www.promptingguide.ai/techniques/cot

---

*Pattern documented: 2025-10-19*
*Format: Gang-of-Four Design Pattern*
