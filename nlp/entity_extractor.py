import spacy
import re
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.training_data import ENTITY_PATTERNS, TRAINING_DATA, GENERIC_PATTERNS

class EntityExtractor:
    def __init__(self, database_manager=None):
        """Initialize the entity extractor with spaCy and optional database manager"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Downloading English language model...")
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        self.entity_patterns = ENTITY_PATTERNS
        self.training_data = TRAINING_DATA
        self.generic_patterns = GENERIC_PATTERNS
        self.database_manager = database_manager
        
        # Cache for database schema
        self._schema_cache = None
        self._tables_cache = None
        
    def get_database_schema(self):
        """Get database schema information"""
        if self._schema_cache is None and self.database_manager:
            try:
                self._schema_cache = self.database_manager.get_database_info()
                self._tables_cache = self._schema_cache.get("tables", [])
            except Exception:
                self._schema_cache = {"tables": [], "schemas": {}}
                self._tables_cache = []
        
        return self._schema_cache, self._tables_cache
    
    def extract_entities(self, text: str) -> dict:
        """Extract entities from natural language text - now only for SELECT operations"""
        # Since we only support SELECT operations, always set intent to select
        intent = "select"
        
        entities = {
            "table": None,
            "columns": ["*"],
            "conditions": [],
            "joins": [],
            "limit": None,
            "order_by": None
        }
        
        # Extract table name
        entities["table"] = self._extract_table(text)
        
        # Extract columns
        entities["columns"] = self._extract_columns(text, entities["table"])
        
        # Extract conditions
        entities["conditions"] = self._extract_conditions(text, entities["table"])
        
        # Extract joins
        entities["joins"] = self._extract_joins(text, entities["table"])
        
        # Extract limit
        entities["limit"] = self._extract_limit(text)
        
        # Extract order by
        entities["order_by"] = self._extract_order_by(text)
        
        return entities
    
    def _extract_table(self, text: str) -> str:
        """Extract table name from text"""
        text_lower = text.lower()
        
        # Handle special cases for database structure queries
        if any(word in text_lower for word in ['tables', 'table names', 'available tables', 'all tables', 'list tables']):
            # This is a meta-query about database structure, not a specific table query
            # Return a special marker that the query generator can handle
            return "DATABASE_STRUCTURE"
        
        # Look for specific table mentions first
        if "user" in text_lower and ("total" in text_lower or "amount" in text_lower or "order" in text_lower):
            return "orders"  # If asking about users with total amounts, we need orders table
        
        if "user" in text_lower:
            return "users"
        elif "product" in text_lower:
            return "products"
        elif "category" in text_lower:
            return "categories"
        elif "order" in text_lower:
            return "orders"
        elif "order_item" in text_lower or "orderitem" in text_lower:
            return "order_items"
        
        # Use generic patterns to map natural language to table names
        for table_name, patterns in self.generic_patterns["table_patterns"].items():
            for pattern in patterns:
                if pattern in text_lower:
                    return table_name
        
        # If no specific table found, try to infer from context
        if "name" in text and "user" in text:
            return "users"
        elif "price" in text or "product" in text:
            return "products"
        elif "category" in text:
            return "categories"
        elif "order" in text:
            return "orders"
        
        return None
    
    def _extract_columns(self, text: str, table: str) -> list:
        """Extract column names from text"""
        text_lower = text.lower()
        columns = []
        
        # Special handling for complex queries
        if "highest" in text_lower or "maximum" in text_lower or "lowest" in text_lower or "minimum" in text_lower:
            if "total" in text_lower or "amount" in text_lower:
                if table == "orders":
                    columns.append("total_amount")
                elif table == "products":
                    columns.append("price")
                elif table == "users":
                    # For users with highest total, we need to join with orders
                    columns.append("name")
                    return columns
            
            if "name" in text_lower:
                columns.append("name")
            if "price" in text_lower and table == "products":
                columns.append("price")
            if "total" in text_lower and table == "orders":
                columns.append("total_amount")
        
        # Check for specific column mentions
        for column_name, patterns in self.generic_patterns["column_patterns"].items():
            for pattern in patterns:
                if pattern in text_lower:
                    # Only add columns that exist in the target table
                    if table == "users" and column_name == "price":
                        continue  # Skip price for users table
                    if table == "orders" and column_name == "price":
                        continue  # Skip price for orders table
                    columns.append(column_name)
        
        # If no specific columns found, return all columns
        if not columns:
            columns = ["*"]
        
        return columns
    
    def _extract_conditions(self, text: str, table: str) -> list:
        """Extract WHERE conditions from text"""
        text_lower = text.lower()
        conditions = []
        
        # Handle pattern-based conditions for names
        if "first letter" in text_lower or "starts with" in text_lower:
            # Extract the letter
            letter_match = re.search(r'[A-Za-z]', text)
            if letter_match:
                letter = letter_match.group(0).upper()
                if "name" in text:
                    conditions.append({"column": "name", "operator": "LIKE", "value": f"{letter}%"})
                elif table == "users":
                    conditions.append({"column": "name", "operator": "LIKE", "value": f"{letter}%"})
                elif table == "products":
                    conditions.append({"column": "name", "operator": "LIKE", "value": f"{letter}%"})
                elif table == "categories":
                    conditions.append({"column": "name", "operator": "LIKE", "value": f"{letter}%"})
        
        # Handle "contains" conditions
        if "contains" in text_lower or "has" in text_lower:
            # Look for words that might be values
            words = text_lower.split()
            for i, word in enumerate(words):
                if word in ["contains", "has"] and i + 1 < len(words):
                    value = words[i + 1]
                    if "name" in text:
                        conditions.append({"column": "name", "operator": "LIKE", "value": f"%{value}%"})
                    elif "email" in text:
                        conditions.append({"column": "email", "operator": "LIKE", "value": f"%{value}%"})
                    elif "description" in text:
                        conditions.append({"column": "description", "operator": "LIKE", "value": f"%{value}%"})
        
        # Extract department conditions (generic)
        if "engineering" in text:
            conditions.append({"column": "department", "operator": "=", "value": "engineering"})
        elif "marketing" in text:
            conditions.append({"column": "department", "operator": "=", "value": "marketing"})
        elif "sales" in text:
            conditions.append({"column": "department", "operator": "=", "value": "sales"})
        
        # Extract role conditions (generic)
        if "manager" in text:
            conditions.append({"column": "role", "operator": "=", "value": "manager"})
        elif "developer" in text:
            conditions.append({"column": "role", "operator": "=", "value": "developer"})
        elif "analyst" in text:
            conditions.append({"column": "role", "operator": "=", "value": "analyst"})
        
        # Extract price conditions (generic)
        price_match = re.search(r'price\s*(?:less than|under|below|more than|above|over)\s*(\d+)', text_lower)
        if price_match:
            price = int(price_match.group(1))
            if "less than" in text_lower or "under" in text_lower or "below" in text_lower:
                conditions.append({"column": "price", "operator": "<", "value": price})
            elif "more than" in text_lower or "above" in text_lower or "over" in text_lower:
                conditions.append({"column": "price", "operator": ">", "value": price})
        
        # Extract status conditions (generic)
        if "active" in text:
            conditions.append({"column": "status", "operator": "=", "value": "active"})
        elif "pending" in text:
            conditions.append({"column": "status", "operator": "=", "value": "pending"})
        elif "completed" in text:
            conditions.append({"column": "status", "operator": "=", "value": "completed"})
        elif "cancelled" in text:
            conditions.append({"column": "status", "operator": "=", "value": "cancelled"})
        
        return conditions
    
    def _extract_joins(self, text: str, table: str) -> list:
        """Extract JOIN information from text"""
        text_lower = text.lower()
        joins = []
        
        # Special handling for user queries with total amounts
        if table == "users" and ("total" in text_lower or "amount" in text_lower or "order" in text_lower):
            # Need to join users with orders to get total amounts
            joins.append({"table": "orders", "on": "users.id = orders.user_id"})
        
        # Look for join patterns
        if "with information" in text_lower or "with details" in text_lower:
            if table == "products":
                joins.append({"table": "categories", "on": "products.category_id = categories.id"})
            elif table == "orders":
                joins.append({"table": "users", "on": "orders.user_id = users.id"})
            elif table == "order_items":
                joins.append({"table": "products", "on": "order_items.product_id = products.id"})
                joins.append({"table": "orders", "on": "order_items.order_id = orders.id"})
        
        return joins
    
    def _extract_limit(self, text: str) -> int:
        """Extract LIMIT value from text"""
        text_lower = text.lower()
        
        # Look for limit patterns
        limit_match = re.search(r'(?:first|top|last)\s*(\d+)', text_lower)
        if limit_match:
            return int(limit_match.group(1))
        
        # Default limit
        return None
    
    def _extract_order_by(self, text: str) -> str:
        """Extract ORDER BY information from text"""
        text_lower = text.lower()
        
        # Look for ordering patterns
        if "order by" in text_lower or "sort by" in text_lower:
            if "name" in text:
                return "name"
            elif "price" in text:
                return "price"
            elif "date" in text or "created" in text:
                return "created_at"
            elif "total" in text:
                return "total_amount"
        
        # Look for highest/lowest patterns
        if "highest" in text_lower or "maximum" in text_lower:
            if "price" in text:
                return "price DESC"
            elif "total" in text or "amount" in text:
                return "total_amount DESC"
            elif "name" in text and "total" in text:
                # For users with highest total, order by total_amount DESC
                return "total_amount DESC"
        
        if "lowest" in text_lower or "minimum" in text_lower:
            if "price" in text:
                return "price ASC"
            elif "total" in text or "amount" in text:
                return "total_amount ASC"
            elif "name" in text and "total" in text:
                # For users with lowest total, order by total_amount ASC
                return "total_amount ASC"
        
        return None 