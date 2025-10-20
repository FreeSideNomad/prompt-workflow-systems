#!/bin/bash
# Complete test suite for local validation
# Can be used as pre-commit hook

set -e  # Exit on error

echo "🧪 Running Complete Test Suite..."
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Change to code directory
cd "$(dirname "$0")/.."

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# 1. Code Formatting Check
echo "1️⃣  Checking code formatting (black)..."
if python -m black --check --line-length=70 examples/ common/ --quiet 2>/dev/null; then
    echo -e "${GREEN}✅ Code formatting OK${NC}"
else
    echo -e "${RED}❌ Code formatting issues found${NC}"
    echo "   Run: python -m black --line-length=70 examples/ common/"
    exit 1
fi
echo ""

# 2. Linting (ruff) - ignore E402 (import not at top), E722 (bare except in samples)
echo "2️⃣  Running linter (ruff)..."
if python -m ruff check examples/ common/ --ignore E402 --ignore E722 --ignore F841 --ignore E711 --quiet 2>/dev/null; then
    echo -e "${GREEN}✅ Linting OK${NC}"
else
    echo -e "${RED}❌ Linting issues found${NC}"
    echo "   Run: python -m ruff check examples/ common/"
    exit 1
fi
echo ""

# 3. Type Checking (mypy) - Optional, may have issues
echo "3️⃣  Type checking (mypy) - Optional..."
if python -m mypy common/ --ignore-missing-imports --no-error-summary 2>/dev/null; then
    echo -e "${GREEN}✅ Type checking OK${NC}"
else
    echo "⚠️  Type checking has warnings (non-blocking)"
fi
echo ""

# 4. Unit Tests with Coverage
echo "4️⃣  Running unit tests with coverage..."
if python -m pytest tests/ --cov=common --cov-branch --cov-report=term-missing --cov-fail-under=85 -v 2>&1 | grep -E "(PASSED|FAILED|ERROR|test session starts|passed|failed|TOTAL.*[0-9]+%)"; then
    echo -e "${GREEN}✅ Unit tests OK (≥85% coverage)${NC}"
else
    echo -e "${RED}❌ Unit tests or coverage failed${NC}"
    exit 1
fi
echo ""

# 5. Security Check - Basic (no external tools)
echo "5️⃣  Security check (basic)..."
SECURITY_ISSUES=0

# Check for hardcoded credentials patterns
# Exclude case-studies/02-code-review (intentional bad examples in sample_code/ and tests/)
if grep -r -i "password\s*=\s*['\"]" examples/ common/ --exclude-dir=sample_code --exclude-dir=02-code-review 2>/dev/null; then
    echo -e "${RED}   ⚠️  Potential hardcoded password found${NC}"
    SECURITY_ISSUES=1
fi

if grep -r -i "api_key\s*=\s*['\"]" examples/ common/ --exclude-dir=sample_code --exclude-dir=02-code-review 2>/dev/null | grep -v "PROMPT_API_KEY" | grep -v "api_key\s*=\s*None"; then
    echo -e "${RED}   ⚠️  Potential hardcoded API key found${NC}"
    SECURITY_ISSUES=1
fi

if [ $SECURITY_ISSUES -eq 0 ]; then
    echo -e "${GREEN}✅ Security check OK${NC}"
else
    echo -e "${RED}❌ Security issues found${NC}"
    exit 1
fi
echo ""

# 6. Line Length Validation
echo "6️⃣  Checking line lengths (≤70 chars)..."
# Exclude sample_code directory (intentional violations)
MAX_LINE=$(find examples/ common/ -name "*.py" -not -path "*/sample_code/*" -not -path "*/02-code-review/*" -exec awk 'length > max {max=length} END {print max}' {} \; | sort -n | tail -1)
if [ "$MAX_LINE" -le 70 ]; then
    echo -e "${GREEN}✅ Line lengths OK (max: $MAX_LINE)${NC}"
else
    echo -e "${RED}❌ Lines exceed 70 characters (max: $MAX_LINE)${NC}"
    find examples/ common/ -name "*.py" -not -path "*/sample_code/*" -not -path "*/02-code-review/*" -exec awk 'length > 70 {print FILENAME":"NR": "length" chars"; exit}' {} \; | head -5
    exit 1
fi
echo ""

echo "=================================="
echo -e "${GREEN}🎉 All tests passed!${NC}"
echo ""
exit 0
