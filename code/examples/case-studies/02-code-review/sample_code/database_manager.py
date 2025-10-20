"""
Database manager with security and performance issues.
"""


class DatabaseManager:
    def __init__(self, connection_string):
        self.conn_string = connection_string
        self.connection = None

    def connect(self):
        # Simulated connection
        self.connection = True

    def search_users(self, search_term):
        # SECURITY ISSUE: SQL injection via concatenation
        query = (
            "SELECT * FROM users WHERE name LIKE '%"
            + search_term
            + "%'"
        )
        return self.execute(query)

    def execute(self, query):
        # Placeholder
        return []

    def get_user_orders(self, user_ids):
        # PERFORMANCE ISSUE: N+1 query problem
        orders = []
        for user_id in user_ids:
            user_orders = self.execute(
                f"SELECT * FROM orders WHERE user_id={user_id}"
            )
            orders.extend(user_orders)
        return orders

    def update_user_status(self, user_id, status):
        # SECURITY ISSUE: No parameterization
        query = (
            f"UPDATE users SET status='{status}' WHERE id={user_id}"
        )
        self.execute(query)

    def bulk_insert(self, records):
        # PERFORMANCE ISSUE: Individual inserts instead of bulk
        for record in records:
            query = (
                f"INSERT INTO records VALUES "
                f"({record['id']}, '{record['name']}')"
            )
            self.execute(query)

    def get_all_records(self):
        # PERFORMANCE ISSUE: Fetching entire table
        return self.execute("SELECT * FROM records")

    def cleanup(self):
        # DOCUMENTATION ISSUE: Missing docstring
        if self.connection:
            self.connection = None
