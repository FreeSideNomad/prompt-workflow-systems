"""
API handler with various code quality issues.
"""

import json
import yaml


class api_handler:
    # STYLE ISSUE: Class name should be CamelCase

    def __init__(self):
        self.cache = {}

    def parse_config(self, config_file):
        # SECURITY ISSUE: Unsafe YAML loading
        with open(config_file, "r") as f:
            return yaml.load(f)

    def get_user_data(self, user_id):
        # PERFORMANCE ISSUE: No caching for repeated calls
        # DOCUMENTATION ISSUE: Missing docstring
        response = self.fetch_from_api(f"/users/{user_id}")
        data = json.loads(response)
        return data

    def fetch_from_api(self, endpoint):
        # Simulated API call
        return '{"id": 1, "name": "User"}'

    def process_batch(self, items):
        # PERFORMANCE ISSUE: Could use list comprehension
        results = []
        for item in items:
            results.append(self.process_item(item))
        return results

    def process_item(self, item):
        if item == None:
            return None  # STYLE: comparison to None
        return item.upper()

    def validate_input(self, data):
        # STYLE ISSUE: Multiple issues in one function
        try:
            if data["type"] == "user":
                x = data["id"]
                return x > 0
            else:
                return False
        except:  # STYLE: Bare except
            return False

    def m(self, x):
        # STYLE ISSUE: Non-descriptive function name
        # DOCUMENTATION ISSUE: No docstring
        return x * 2

    def calculate_metrics(self, records):
        # PERFORMANCE ISSUE: Global variable access pattern
        global total_processed
        total_processed = 0

        for record in records:
            total_processed += 1
            self.process_metric(record)

        return total_processed

    def process_metric(self, record):
        pass

    def format_output(self, data):
        # STYLE ISSUE: Line length violation
        return f"User: {data['name']}, Email: {data['email']}, Address: {data['address']}, Phone: {data['phone']}, Status: {data['status']}"

    # TODO: Implement error handling
    # FIXME: This is broken
    def broken_method(self):
        # DOCUMENTATION ISSUE: TODO comment
        pass
