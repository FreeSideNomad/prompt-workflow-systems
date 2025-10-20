#!/bin/bash
# Validation script for self-contained guide

echo "==================================================================="
echo "Self-Contained Guide Validation"
echo "==================================================================="
echo ""

MASTER="research/04-assembled-guide-MASTER.md"

# Check file exists and size
echo "1. File Check:"
if [ -f "$MASTER" ]; then
    lines=$(wc -l < "$MASTER")
    echo "   ✓ Master Guide exists: $lines lines"
else
    echo "   ✗ Master Guide not found!"
    exit 1
fi

# Check for external pattern references
echo ""
echo "2. External References Check:"
ext_refs=$(grep -c "03a-patterns-gof-formatted" "$MASTER" 2>/dev/null || echo "0")
if [ "$ext_refs" -eq 0 ]; then
    echo "   ✓ No external pattern references found"
else
    echo "   ✗ Found $ext_refs external pattern references:"
    grep -n "03a-patterns-gof-formatted" "$MASTER"
fi

# Check all 15 patterns are present
echo ""
echo "3. Pattern Presence Check:"
patterns=(
    "4.1.1 Chain-of-Thought"
    "4.1.2 ReAct"
    "4.1.3 Tree-of-Thoughts"
    "4.1.4 Self-Consistency"
    "4.1.5 Reflexion"
    "4.2.1 Planner-Executor-Critic"
    "4.2.2 Sequential Workflow"
    "4.2.3 Prompt Chaining"
    "4.2.4 Orchestrator-Worker"
    "4.2.5 Hierarchical Workflow"
    "4.2.6 Routing"
    "4.3.1 Clarifier-Loop"
    "4.3.2 Modular Prompt Packs"
    "4.3.3 Memory Patterns"
    "4.3.4 Vector Store RAG"
)

all_present=true
for pattern in "${patterns[@]}"; do
    if grep -q "### $pattern" "$MASTER"; then
        echo "   ✓ $pattern"
    else
        echo "   ✗ Missing: $pattern"
        all_present=false
    fi
done

# Check section headers
echo ""
echo "4. Section Structure Check:"
if grep -q "^## 4.1 Reasoning Patterns" "$MASTER"; then
    echo "   ✓ Reasoning Patterns section"
fi
if grep -q "^## 4.2 Orchestration Patterns" "$MASTER"; then
    echo "   ✓ Orchestration Patterns section"
fi
if grep -q "^## 4.3 Capability Patterns" "$MASTER"; then
    echo "   ✓ Capability Patterns section"
fi

# Summary
echo ""
echo "==================================================================="
if [ "$ext_refs" -eq 0 ] && [ "$all_present" = true ]; then
    echo "✓ VALIDATION PASSED: Guide is self-contained"
else
    echo "✗ VALIDATION FAILED: Issues found above"
    exit 1
fi
echo "==================================================================="
echo ""
echo "Guide Statistics:"
echo "  - Total lines: $lines"
echo "  - Patterns: 15/15 inline"
echo "  - Ready for epub/PDF conversion"
echo ""
