"""
User authentication module with intentional security issues.
"""

import os
import hashlib
import pickle
from typing import Optional


class UserAuthenticator:
    def __init__(self):
        # SECURITY ISSUE: Hardcoded credentials
        self.admin_password = "admin123"
        self.api_key = "sk-1234567890abcdef"
        self.users = {}

    def authenticate(self, username, password):
        # SECURITY ISSUE: Weak hash algorithm
        password_hash = hashlib.md5(
            password.encode()
        ).hexdigest()

        # SECURITY ISSUE: SQL injection vulnerability
        query = (
            "SELECT * FROM users WHERE username='" +
            username +
            "' AND password='" +
            password_hash +
            "'"
        )

        # Simulated database call
        return self._execute_query(query)

    def _execute_query(self, query):
        # Placeholder for database execution
        return True

    def load_session(self, session_data):
        # SECURITY ISSUE: Unsafe deserialization
        return pickle.loads(session_data)

    def create_user(self, username, password, role):
        # PERFORMANCE ISSUE: Missing input validation
        # STYLE ISSUE: Too long line exceeding 79 characters limit
        user = {
            "username": username,
            "password": password,
            "role": role,
            "created_at": "2024-01-01"
        }

        self.users[username] = user
        return user

    def get_all_users(self):
        # PERFORMANCE ISSUE: Returns all users at once
        # Could be memory intensive
        return list(self.users.values())

    # DOCUMENTATION ISSUE: Missing docstring
    def check_permissions(self, user, resource):
        if user["role"] == "admin": return True  # STYLE: Multiple statements
        return False
