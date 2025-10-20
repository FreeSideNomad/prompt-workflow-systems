"""
Data processing module with performance issues.
"""

import subprocess


class DataProcessor:
    def __init__(self):
        self.data = []
        self.processed_count = 0

    def process_records(self, records):
        # PERFORMANCE ISSUE: Inefficient list concatenation
        result = []
        for record in records:
            result = result + [self.transform(record)]
        return result

    def transform(self, record):
        # PERFORMANCE ISSUE: String concatenation in loop
        output = ""
        for i in range(100):
            output += str(record.get(f"field_{i}", ""))
        return output

    def find_duplicates(self, items):
        # PERFORMANCE ISSUE: O(n^2) nested loops
        duplicates = []
        for i in range(len(items)):
            for j in range(len(items)):
                if i != j and items[i] == items[j]:
                    duplicates.append(items[i])
        return duplicates

    def load_and_process(self, filenames):
        # PERFORMANCE ISSUE: Loading all files into memory
        all_data = []
        for filename in filenames:
            with open(filename, 'r') as f:
                all_data += f.readlines()

        # PERFORMANCE ISSUE: Processing entire dataset
        return [self.process_line(line) for line in all_data]

    def process_line(self, line):
        # DOCUMENTATION ISSUE: Complex logic without comments
        parts = line.strip().split(',')
        if len(parts) > 5:
            x = float(parts[3])
            y = float(parts[4])
            z = (x * 2.5 + y / 3.7) ** 0.5
            return z
        return 0

    def execute_command(self, user_input):
        # SECURITY ISSUE: Command injection risk
        subprocess.run(
            f"process_data {user_input}",
            shell=True
        )

    def FilterByStatus(self, records, status):
        # STYLE ISSUE: Function name should be snake_case
        return [r for r in records if r.get('status') == status]

    def batch_update(self, db, updates):
        # PERFORMANCE ISSUE: Database queries in loop
        for update in updates:
            db.execute(
                f"UPDATE records SET value={update['value']} "
                f"WHERE id={update['id']}"
            )
