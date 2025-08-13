import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.training_data import TRAINING_DATA

class QueryGenerator:
    def __init__(self):
        """Initialize the query generator (SELECT only)"""
        self.training_data = TRAINING_DATA
        
    def generate_sql(self, intent, entities):
        """Generate SQL query from intent and entities (SELECT only)"""
        # Since we only support SELECT operations, ignore intent parameter
        return self._generate_select_query(entities)
    
    def _generate_select_query(self, entities):
        """Generate SELECT query"""
        table = entities.get("table")
        if not table:
            raise ValueError("Table name is required for SELECT query")
        
        # Handle special case for database structure queries
        if table == "DATABASE_STRUCTURE":
            return "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        
        # Build SELECT clause
        columns = entities.get("columns", ["*"])
        if columns == ["*"]:
            select_clause = "*"
        else:
            select_clause = ", ".join(columns)
        
        # Build FROM clause
        from_clause = f"FROM {table}"
        
        # Build JOIN clause
        join_clause = ""
        if entities.get("joins"):
            for join in entities["joins"]:
                join_clause += f" JOIN {join['table']} ON {join['on']}"
        
        # Build WHERE clause
        where_clause = ""
        conditions = entities.get("conditions", [])
        if conditions:
            where_conditions = []
            for condition in conditions:
                if condition["value"] == "last_month":
                    where_conditions.append(f"{condition['column']} >= date('now', '-1 month')")
                elif condition["value"] == "this_month":
                    where_conditions.append(f"{condition['column']} >= date('now', 'start of month')")
                elif condition["value"] == "today":
                    where_conditions.append(f"{condition['column']} >= date('now', 'start of day')")
                elif condition["value"] == "yesterday":
                    where_conditions.append(f"{condition['column']} >= date('now', '-1 day')")
                elif condition["value"] == "this_week":
                    where_conditions.append(f"{condition['column']} >= date('now', 'weekday 0', '-6 days')")
                elif isinstance(condition["value"], str):
                    where_conditions.append(f"{condition['column']} {condition['operator']} '{condition['value']}'")
                elif isinstance(condition["value"], list) and condition["operator"] == "BETWEEN":
                    where_conditions.append(f"{condition['column']} BETWEEN {condition['value'][0]} AND {condition['value'][1]}")
                else:
                    where_conditions.append(f"{condition['column']} {condition['operator']} {condition['value']}")
            
            if where_conditions:
                where_clause = f"WHERE {' AND '.join(where_conditions)}"
        
        # Build ORDER BY clause
        order_clause = ""
        if entities.get("order_by"):
            order_by = entities["order_by"]
            if "ASC" in order_by or "DESC" in order_by:
                order_clause = f"ORDER BY {order_by}"
            else:
                order_clause = f"ORDER BY {order_by}"
        
        # Build LIMIT clause
        limit_clause = ""
        if entities.get("limit"):
            limit_clause = f"LIMIT {entities['limit']}"
        
        # Combine all clauses
        query_parts = [f"SELECT {select_clause}", from_clause]
        if join_clause:
            query_parts.append(join_clause.strip())
        if where_clause:
            query_parts.append(where_clause)
        if order_clause:
            query_parts.append(order_clause)
        if limit_clause:
            query_parts.append(limit_clause)
        
        return " ".join(query_parts)
    
    def validate_query(self, sql_query):
        """Basic validation of generated SQL query (SELECT only)"""
        # Check for basic SQL injection patterns
        dangerous_patterns = [
            "DROP TABLE",
            "DROP DATABASE", 
            "TRUNCATE",
            "ALTER TABLE",
            "CREATE TABLE",
            "INSERT INTO",
            "UPDATE",
            "DELETE FROM",
            "EXEC",
            "EXECUTE",
            "xp_",
            "sp_"
        ]
        
        query_upper = sql_query.upper()
        for pattern in dangerous_patterns:
            if pattern in query_upper:
                return False, f"Potentially dangerous SQL pattern detected: {pattern}"
        
        # Ensure it's a SELECT query
        if not query_upper.startswith("SELECT"):
            return False, "Only SELECT queries are allowed"
        
        return True, "Query appears safe (SELECT only)"
    
    def get_similar_training_example(self, intent, entities):
        """Find similar training example for guidance (SELECT only)"""
        best_match = None
        best_score = 0
        
        for example in self.training_data:
            if example["intent"] == "select":  # Only SELECT examples
                score = 0
                
                # Score based on table match
                if example["entities"].get("table") == entities.get("table"):
                    score += 2
                
                # Score based on column similarity
                example_cols = set(example["entities"].get("columns", []))
                entity_cols = set(entities.get("columns", []))
                if example_cols == entity_cols:
                    score += 1
                
                # Score based on condition similarity
                if len(example["entities"].get("conditions", [])) == len(entities.get("conditions", [])):
                    score += 1
                
                if score > best_score:
                    best_score = score
                    best_match = example
        
        return best_match
    
    def get_query_type(self, entities):
        """Get the type of SELECT query based on entities"""
        if entities.get("joins"):
            return "JOIN"
        elif entities.get("conditions"):
            return "WHERE"
        elif entities.get("order_by"):
            return "ORDERED"
        elif entities.get("limit"):
            return "LIMITED"
        elif any(col.startswith(("COUNT", "SUM", "AVG", "MIN", "MAX")) for col in entities.get("columns", [])):
            return "AGGREGATION"
        else:
            return "BASIC" 