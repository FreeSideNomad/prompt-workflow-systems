"""
Utility functions with various issues.
"""

import os


def f(x, y):
    # STYLE ISSUE: Non-descriptive name
    # DOCUMENTATION ISSUE: No docstring
    return x + y


def ProcessUserInput(user_input):
    # STYLE ISSUE: Should be snake_case
    result = ""
    # PERFORMANCE ISSUE: String concatenation
    for char in user_input:
        result += char.upper()
    return result


class data_container:
    # STYLE ISSUE: Should be CamelCase

    def __init__(self):
        self.items = []

    def add(self, item):
        # DOCUMENTATION ISSUE: Missing docstring
        self.items.append(item)

    def remove_duplicates(self):
        # PERFORMANCE ISSUE: Inefficient approach
        unique = []
        for item in self.items:
            if item not in unique:
                unique.append(item)
        self.items = unique


def validate_email(email):
    # DOCUMENTATION ISSUE: No docstring for public function
    # STYLE ISSUE: Could use regex
    if email == None:
        return False  # STYLE: comparison, formatting
    return "@" in email and "." in email


def read_config(filename):
    # SECURITY ISSUE: No path validation
    # DOCUMENTATION ISSUE: Missing docstring
    with open(filename, "r") as f:
        return f.read()


def execute_system_command(cmd):
    # SECURITY ISSUE: Command injection risk
    os.system(cmd)


# STYLE ISSUE: Commented-out code
# def old_function():
#     pass


def long_calculation(numbers):
    # PERFORMANCE ISSUE: Nested loops
    results = []
    for i in numbers:
        for j in numbers:
            if i != j:
                results.append(i + j)
    return results


def CheckPassword(pwd):
    # STYLE ISSUE: CamelCase for function
    # SECURITY ISSUE: Weak password validation
    return len(pwd) > 5


# FIXME: This needs to be rewritten
def broken_parser(data):
    # DOCUMENTATION ISSUE: TODO comment
    try:
        return data.split(",")
    except:  # STYLE: Bare except
        return []


def format_long_text(
    text, author, date, category, tags, status, priority
):
    # STYLE ISSUE: Too many parameters, line too long
    return f"{text} by {author} on {date} in {category} with tags {tags} having status {status} and priority {priority}"
