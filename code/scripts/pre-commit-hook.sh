#!/bin/bash
# Git pre-commit hook
# Install: cp scripts/pre-commit-hook.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit

# Run full test suite
./scripts/test-all.sh

# Capture exit code
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    echo ""
    echo "❌ Pre-commit checks failed!"
    echo "   Fix the issues above before committing."
    echo "   Or use 'git commit --no-verify' to skip (not recommended)"
    exit 1
fi

echo "✅ Pre-commit checks passed - proceeding with commit"
exit 0
