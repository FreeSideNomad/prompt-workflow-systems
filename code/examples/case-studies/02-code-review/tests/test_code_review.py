"""
Tests for code review assistant components.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
code_dir = Path(__file__).parent.parent.parent.parent.parent
env_path = code_dir / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    # Fallback to parent code directory
    env_path = Path(__file__).parent.parent.parent.parent / ".env"
    load_dotenv(env_path)

# Add parent directory to path
sys.path.insert(
    0,
    str(Path(__file__).parent.parent.parent.parent.parent)
)

from common import create_client


def test_security_reviewer():
    """Test security review skill."""
    # Import here to ensure path is set
    sys.path.insert(
        0,
        str(Path(__file__).parent.parent)
    )
    from skills.security_review import SecurityReviewer

    client = create_client()
    reviewer = SecurityReviewer(client)

    # Test code with security issues
    test_code = '''
import os

def authenticate(username, password):
    password_hash = hashlib.md5(password.encode()).hexdigest()
    query = "SELECT * FROM users WHERE name='" + username + "'"
    return execute(query)

api_key = "sk-1234567890abcdef"
'''

    findings = reviewer.review(test_code, "test.py")

    # Should detect SQL injection and hardcoded secret
    assert len(findings) > 0
    assert any('injection' in f.issue.lower() for f in findings)
    assert any('secret' in f.issue.lower() or 'key' in f.issue.lower() for f in findings)

    print(f"Security review found {len(findings)} issues")
    for finding in findings:
        print(
            f"  [{finding.severity}] Line {finding.line_number}: "
            f"{finding.issue}"
        )


def test_performance_reviewer():
    """Test performance review skill."""
    sys.path.insert(
        0,
        str(Path(__file__).parent.parent)
    )
    from skills.performance_review import PerformanceReviewer

    client = create_client()
    reviewer = PerformanceReviewer(client)

    # Test code with performance issues
    test_code = '''
def find_duplicates(items):
    duplicates = []
    for i in range(len(items)):
        for j in range(len(items)):
            if i != j and items[i] == items[j]:
                duplicates.append(items[i])
    return duplicates

def process_records(db, user_ids):
    for user_id in user_ids:
        db.execute(f"SELECT * FROM users WHERE id={user_id}")
'''

    findings = reviewer.review(test_code, "test.py")

    # Should detect nested loops and N+1 query
    assert len(findings) > 0
    print(f"Performance review found {len(findings)} issues")
    for finding in findings:
        print(
            f"  [{finding.severity}] Line {finding.line_number}: "
            f"{finding.issue}"
        )


def test_style_reviewer():
    """Test style review skill."""
    sys.path.insert(
        0,
        str(Path(__file__).parent.parent)
    )
    from skills.style_review import StyleReviewer

    client = create_client()
    reviewer = StyleReviewer(client)

    # Test code with style issues
    test_code = '''
class my_class:
    pass

def MyFunction():
    x=1;y=2
    if value==True:
        pass
'''

    findings = reviewer.review(test_code, "test.py")

    # Should detect naming and style issues
    assert len(findings) > 0
    print(f"Style review found {len(findings)} issues")
    for finding in findings:
        print(
            f"  [{finding.severity}] Line {finding.line_number}: "
            f"{finding.issue}"
        )


def test_documentation_reviewer():
    """Test documentation review skill."""
    sys.path.insert(
        0,
        str(Path(__file__).parent.parent)
    )
    from skills.documentation_review import (
        DocumentationReviewer
    )

    client = create_client()
    reviewer = DocumentationReviewer(client)

    # Test code with documentation issues
    test_code = '''
class Calculator:
    def add(self, a, b):
        return a + b

    def complex_calculation(self, x, y, z):
        result = (x * y) / (z + 1)
        return result
'''

    findings = reviewer.review(test_code, "test.py")

    # Should detect missing docstrings
    assert len(findings) > 0
    print(f"Documentation review found {len(findings)} issues")
    for finding in findings:
        print(
            f"  [{finding.severity}] Line {finding.line_number}: "
            f"{finding.issue}"
        )


def test_full_review():
    """Test complete review process."""
    sys.path.insert(
        0,
        str(Path(__file__).parent.parent)
    )
    from code_review_assistant import CodeReviewAssistant

    # Create sample file to review
    sample_dir = Path(__file__).parent.parent / "sample_code"

    assistant = CodeReviewAssistant()

    # Review sample files
    result = assistant.review(str(sample_dir), verbose=False)

    assert 'results' in result
    assert 'evaluation' in result
    assert len(result['results']) > 0

    print(f"\nFull review completed:")
    print(f"  Files reviewed: {len(result['results'])}")

    total_findings = sum(
        len(r.findings) for r in result['results']
    )
    print(f"  Total findings: {total_findings}")
    print(
        f"  Quality score: "
        f"{result['evaluation']['quality_score']:.1f}/100"
    )


if __name__ == "__main__":
    print("Running Code Review Assistant Tests")
    print("=" * 70)

    print("\n1. Testing Security Reviewer...")
    test_security_reviewer()

    print("\n2. Testing Performance Reviewer...")
    test_performance_reviewer()

    print("\n3. Testing Style Reviewer...")
    test_style_reviewer()

    print("\n4. Testing Documentation Reviewer...")
    test_documentation_reviewer()

    print("\n5. Testing Full Review Process...")
    test_full_review()

    print("\n" + "=" * 70)
    print("All tests passed!")
