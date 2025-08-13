"""
Dynamic Training Data Generator
Generates training data automatically from the actual database schema
"""

import re
import sys
import os
from typing import List, Dict, Any

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.training_data import GENERIC_PATTERNS

class DynamicTrainingGenerator:
    def __init__(self, database_manager):
        """Initialize with database manager to access schema"""
        self.db_manager = database_manager
        self.generic_patterns = GENERIC_PATTERNS
        
    def generate_training_data(self) -> List[Dict[str, Any]]:
        """Generate training data from actual database schema"""
        try:
            # Get database schema
            schema_info = self.db_manager.get_database_info()
            tables = schema_info.get("tables", [])
            schemas = schema_info.get("schemas", {})
            
            training_data = []
            
            # Generate training examples for each table
            for table in tables:
                table_schema = schemas.get(table, [])
                columns = [col[0] for col in table_schema]
                
                # Generate basic SELECT queries
                training_data.extend(self._generate_basic_select_queries(table, columns))
                
                # Generate WHERE condition queries
                training_data.extend(self._generate_where_queries(table, columns))
                
                # Generate aggregation queries
                training_data.extend(self._generate_aggregation_queries(table, columns))
                
                # Generate column-specific queries
                training_data.extend(self._generate_column_queries(table, columns))
            
            # Generate JOIN queries for related tables
            training_data.extend(self._generate_join_queries(tables, schemas))
            
            # Generate pattern-based queries
            training_data.extend(self._generate_pattern_queries(tables, schemas))
            
            return training_data
            
        except Exception as e:
            print(f"Error generating training data: {e}")
            return []
    
    def _generate_basic_select_queries(self, table: str, columns: List[str]) -> List[Dict[str, Any]]:
        """Generate basic SELECT query training examples"""
        examples = []
        
        # All records
        examples.append({
            "nl_query": f"show me all records from {table}",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": []},
            "sql": f"SELECT * FROM {table}",
            "dynamic": True,
            "table": table
        })
        
        examples.append({
            "nl_query": f"list all {table}",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": []},
            "sql": f"SELECT * FROM {table}",
            "dynamic": True,
            "table": table
        })
        
        examples.append({
            "nl_query": f"get all data from {table} table",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": []},
            "sql": f"SELECT * FROM {table}",
            "dynamic": True,
            "table": table
        })
        
        # Specific columns
        if len(columns) > 1:
            # First few columns
            first_columns = columns[:3]
            examples.append({
                "nl_query": f"show {', '.join(first_columns)} from {table}",
                "intent": "select",
                "entities": {"table": table, "columns": first_columns, "conditions": []},
                "sql": f"SELECT {', '.join(first_columns)} FROM {table}",
                "dynamic": True,
                "table": table
            })
        
        return examples
    
    def _generate_where_queries(self, table: str, columns: List[str]) -> List[Dict[str, Any]]:
        """Generate WHERE condition training examples"""
        examples = []
        
        for column in columns:
            column_lower = column.lower()
            
            # String-based columns
            if any(keyword in column_lower for keyword in ['name', 'title', 'description', 'status', 'type', 'category']):
                examples.extend(self._generate_string_condition_queries(table, column))
            
            # Numeric-based columns
            if any(keyword in column_lower for keyword in ['id', 'price', 'amount', 'quantity', 'count', 'number', 'age', 'score']):
                examples.extend(self._generate_numeric_condition_queries(table, column))
            
            # Date-based columns
            if any(keyword in column_lower for keyword in ['date', 'time', 'created', 'updated', 'modified', 'timestamp']):
                examples.extend(self._generate_date_condition_queries(table, column))
            
            # Boolean/status columns
            if any(keyword in column_lower for keyword in ['active', 'enabled', 'status', 'is_', 'has_']):
                examples.extend(self._generate_boolean_condition_queries(table, column))
        
        return examples
    
    def _generate_string_condition_queries(self, table: str, column: str) -> List[Dict[str, Any]]:
        """Generate string condition queries"""
        examples = []
        
        # Equals conditions
        examples.append({
            "nl_query": f"find {table} where {column} equals test",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "=", "value": "test"}]},
            "sql": f"SELECT * FROM {table} WHERE {column} = 'test'",
            "dynamic": True,
            "table": table
        })
        
        # Contains/LIKE conditions
        examples.append({
            "nl_query": f"find {table} containing {column} with word test",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "LIKE", "value": "%test%"}]},
            "sql": f"SELECT * FROM {table} WHERE {column} LIKE '%test%'",
            "dynamic": True,
            "table": table
        })
        
        # Not equals
        examples.append({
            "nl_query": f"show {table} where {column} is not test",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "!=", "value": "test"}]},
            "sql": f"SELECT * FROM {table} WHERE {column} != 'test'",
            "dynamic": True,
            "table": table
        })
        
        return examples
    
    def _generate_numeric_condition_queries(self, table: str, column: str) -> List[Dict[str, Any]]:
        """Generate numeric condition queries"""
        examples = []
        
        # Greater than
        examples.append({
            "nl_query": f"find {table} where {column} is greater than 100",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": ">", "value": 100}]},
            "sql": f"SELECT * FROM {table} WHERE {column} > 100",
            "dynamic": True,
            "table": table
        })
        
        # Less than
        examples.append({
            "nl_query": f"find {table} where {column} is less than 100",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "<", "value": 100}]},
            "sql": f"SELECT * FROM {table} WHERE {column} < 100",
            "dynamic": True,
            "table": table
        })
        
        # Between
        examples.append({
            "nl_query": f"find {table} where {column} is between 50 and 150",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "BETWEEN", "value": [50, 150]}]},
            "sql": f"SELECT * FROM {table} WHERE {column} BETWEEN 50 AND 150",
            "dynamic": True,
            "table": table
        })
        
        # Equals
        examples.append({
            "nl_query": f"find {table} where {column} equals 100",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "=", "value": 100}]},
            "sql": f"SELECT * FROM {table} WHERE {column} = 100",
            "dynamic": True,
            "table": table
        })
        
        return examples
    
    def _generate_date_condition_queries(self, table: str, column: str) -> List[Dict[str, Any]]:
        """Generate date condition queries"""
        examples = []
        
        # Recent records
        examples.append({
            "nl_query": f"show {table} from last month",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": ">=", "value": "last_month"}]},
            "sql": f"SELECT * FROM {table} WHERE {column} >= date('now', '-1 month')",
            "dynamic": True,
            "table": table
        })
        
        # Today's records
        examples.append({
            "nl_query": f"show {table} from today",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "=", "value": "today"}]},
            "sql": f"SELECT * FROM {table} WHERE {column} >= date('now', 'start of day')",
            "dynamic": True,
            "table": table
        })
        
        # This week
        examples.append({
            "nl_query": f"show {table} from this week",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": ">=", "value": "this_week"}]},
            "sql": f"SELECT * FROM {table} WHERE {column} >= date('now', 'weekday 0', '-6 days')",
            "dynamic": True,
            "table": table
        })
        
        return examples
    
    def _generate_boolean_condition_queries(self, table: str, column: str) -> List[Dict[str, Any]]:
        """Generate boolean/status condition queries"""
        examples = []
        
        # Active/True
        examples.append({
            "nl_query": f"show active {table}",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "=", "value": True}]},
            "sql": f"SELECT * FROM {table} WHERE {column} = 1",
            "dynamic": True,
            "table": table
        })
        
        # Inactive/False
        examples.append({
            "nl_query": f"show inactive {table}",
            "intent": "select",
            "entities": {"table": table, "columns": ["*"], "conditions": [{"column": column, "operator": "=", "value": False}]},
            "sql": f"SELECT * FROM {table} WHERE {column} = 0",
            "dynamic": True,
            "table": table
        })
        
        return examples
    
    def _generate_aggregation_queries(self, table: str, columns: List[str]) -> List[Dict[str, Any]]:
        """Generate aggregation query training examples"""
        examples = []
        
        # Count all records
        examples.append({
            "nl_query": f"count total {table}",
            "intent": "select",
            "entities": {"table": table, "columns": ["COUNT(*)"], "conditions": []},
            "sql": f"SELECT COUNT(*) FROM {table}",
            "dynamic": True,
            "table": table
        })
        
        # Count specific column
        examples.append({
            "nl_query": f"count {table} records",
            "intent": "select",
            "entities": {"table": table, "columns": ["COUNT(*)"], "conditions": []},
            "sql": f"SELECT COUNT(*) FROM {table}",
            "dynamic": True,
            "table": table
        })
        
        # Numeric aggregations
        for column in columns:
            if any(keyword in column.lower() for keyword in ['price', 'amount', 'quantity', 'count', 'number', 'score']):
                # Sum
                examples.append({
                    "nl_query": f"sum total {column} from {table}",
                    "intent": "select",
                    "entities": {"table": table, "columns": [f"SUM({column})"], "conditions": []},
                    "sql": f"SELECT SUM({column}) FROM {table}",
                    "dynamic": True,
                    "table": table
                })
                
                # Average
                examples.append({
                    "nl_query": f"calculate average {column} from {table}",
                    "intent": "select",
                    "entities": {"table": table, "columns": [f"AVG({column})"], "conditions": []},
                    "sql": f"SELECT AVG({column}) FROM {table}",
                    "dynamic": True,
                    "table": table
                })
                
                # Min/Max
                examples.append({
                    "nl_query": f"find minimum {column} from {table}",
                    "intent": "select",
                    "entities": {"table": table, "columns": [f"MIN({column})"], "conditions": []},
                    "sql": f"SELECT MIN({column}) FROM {table}",
                    "dynamic": True,
                    "table": table
                })
                
                examples.append({
                    "nl_query": f"find maximum {column} from {table}",
                    "intent": "select",
                    "entities": {"table": table, "columns": [f"MAX({column})"], "conditions": []},
                    "sql": f"SELECT MAX({column}) FROM {table}",
                    "dynamic": True,
                    "table": table
                })
        
        return examples
    
    def _generate_column_queries(self, table: str, columns: List[str]) -> List[Dict[str, Any]]:
        """Generate column-specific query training examples"""
        examples = []
        
        for column in columns:
            column_lower = column.lower()
            
            # Name/title columns
            if 'name' in column_lower or 'title' in column_lower:
                examples.append({
                    "nl_query": f"show {column} from {table}",
                    "intent": "select",
                    "entities": {"table": table, "columns": [column], "conditions": []},
                    "sql": f"SELECT {column} FROM {table}",
                    "dynamic": True,
                    "table": table
                })
            
            # ID columns
            if column_lower == 'id':
                examples.append({
                    "nl_query": f"show {table} ids",
                    "intent": "select",
                    "entities": {"table": table, "columns": [column], "conditions": []},
                    "sql": f"SELECT {column} FROM {table}",
                    "dynamic": True,
                    "table": table
                })
        
        return examples
    
    def _generate_join_queries(self, tables: List[str], schemas: Dict) -> List[Dict[str, Any]]:
        """Generate JOIN query training examples"""
        examples = []
        
        # Look for potential foreign key relationships
        for table in tables:
            table_schema = schemas.get(table, [])
            
            for column in table_schema:
                column_name = column[0]
                
                # Check if this looks like a foreign key
                if column_name.endswith('_id') and len(tables) > 1:
                    # Find potential related table
                    related_table = column_name.replace('_id', 's')  # users_id -> users
                    if related_table in tables:
                        examples.append({
                            "nl_query": f"show {table} with {related_table} information",
                            "intent": "select",
                            "entities": {
                                "table": table, 
                                "columns": ["*"], 
                                "joins": [{"table": related_table, "on": f"{table}.{column_name} = {related_table}.id"}], 
                                "conditions": []
                            },
                            "sql": f"SELECT * FROM {table} JOIN {related_table} ON {table}.{column_name} = {related_table}.id",
                            "dynamic": True,
                            "table": table
                        })
        
        return examples
    
    def _generate_pattern_queries(self, tables: List[str], schemas: Dict) -> List[Dict[str, Any]]:
        """Generate pattern-based query training examples"""
        examples = []
        
        for table in tables:
            # Limit queries
            examples.append({
                "nl_query": f"show first 10 {table}",
                "intent": "select",
                "entities": {"table": table, "columns": ["*"], "conditions": [], "limit": 10},
                "sql": f"SELECT * FROM {table} LIMIT 10",
                "dynamic": True,
                "table": table
            })
            
            # Order by queries
            table_schema = schemas.get(table, [])
            for column in table_schema:
                column_name = column[0]
                if any(keyword in column_name.lower() for keyword in ['name', 'date', 'created', 'updated', 'price', 'score']):
                    examples.append({
                        "nl_query": f"show {table} ordered by {column_name}",
                        "intent": "select",
                        "entities": {"table": table, "columns": ["*"], "conditions": [], "order_by": column_name},
                        "sql": f"SELECT * FROM {table} ORDER BY {column_name}",
                        "dynamic": True,
                        "table": table
                    })
        
        return examples
    
    def get_training_summary(self) -> Dict[str, Any]:
        """Get summary of generated training data"""
        training_data = self.generate_training_data()
        
        # Group by table
        table_stats = {}
        for example in training_data:
            table = example.get("table", "unknown")
            if table not in table_stats:
                table_stats[table] = 0
            table_stats[table] += 1
        
        return {
            "total_examples": len(training_data),
            "tables_covered": list(table_stats.keys()),
            "examples_per_table": table_stats,
            "query_types": ["SELECT only"],
            "dynamic_generation": True
        } 