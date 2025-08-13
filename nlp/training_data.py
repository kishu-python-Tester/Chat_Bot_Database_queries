# Generic training data for natural language to SQL conversion
# This training data works with any database schema

TRAINING_DATA = [
    # Generic SELECT queries
    {
        "nl_query": "show me all records from users",
        "intent": "select",
        "entities": {"table": "users", "columns": ["*"], "conditions": []},
        "sql": "SELECT * FROM users",
        "generic": True
    },
    {
        "nl_query": "list all records in products table",
        "intent": "select", 
        "entities": {"table": "products", "columns": ["*"], "conditions": []},
        "sql": "SELECT * FROM products",
        "generic": True
    },
    {
        "nl_query": "get all data from categories",
        "intent": "select",
        "entities": {"table": "categories", "columns": ["*"], "conditions": []},
        "sql": "SELECT * FROM categories",
        "generic": True
    },
    
    # SELECT with specific columns
    {
        "nl_query": "show only names and emails from users",
        "intent": "select",
        "entities": {"table": "users", "columns": ["name", "email"], "conditions": []},
        "sql": "SELECT name, email FROM users",
        "generic": True
    },
    {
        "nl_query": "get product names and prices only",
        "intent": "select",
        "entities": {"table": "products", "columns": ["name", "price"], "conditions": []},
        "sql": "SELECT name, price FROM products",
        "generic": True
    },
    
    # SELECT with WHERE conditions (generic)
    {
        "nl_query": "find records where department equals engineering",
        "intent": "select",
        "entities": {"table": "users", "columns": ["*"], "conditions": [{"column": "department", "operator": "=", "value": "engineering"}]},
        "sql": "SELECT * FROM users WHERE department = 'engineering'",
        "generic": True
    },
    {
        "nl_query": "show records with price less than 100",
        "intent": "select",
        "entities": {"table": "products", "columns": ["*"], "conditions": [{"column": "price", "operator": "<", "value": 100}]},
        "sql": "SELECT * FROM products WHERE price < 100",
        "generic": True
    },
    {
        "nl_query": "get records where role is manager",
        "intent": "select",
        "entities": {"table": "users", "columns": ["*"], "conditions": [{"column": "role", "operator": "=", "value": "manager"}]},
        "sql": "SELECT * FROM users WHERE role = 'manager'",
        "generic": True
    },
    
    # Generic JOIN queries
    {
        "nl_query": "show products with their category information",
        "intent": "select",
        "entities": {"table": "products", "columns": ["*"], "joins": [{"table": "categories", "on": "products.category_id = categories.id"}], "conditions": []},
        "sql": "SELECT * FROM products JOIN categories ON products.category_id = categories.id",
        "generic": True
    },
    {
        "nl_query": "get orders with user details",
        "intent": "select",
        "entities": {"table": "orders", "columns": ["*"], "joins": [{"table": "users", "on": "orders.user_id = users.id"}], "conditions": []},
        "sql": "SELECT * FROM orders JOIN users ON orders.user_id = users.id",
        "generic": True
    },
    
    # Generic aggregation queries
    {
        "nl_query": "count total records in users table",
        "intent": "select",
        "entities": {"table": "users", "columns": ["COUNT(*)"], "conditions": []},
        "sql": "SELECT COUNT(*) FROM users",
        "generic": True
    },
    {
        "nl_query": "calculate average price of products",
        "intent": "select",
        "entities": {"table": "products", "columns": ["AVG(price)"], "conditions": []},
        "sql": "SELECT AVG(price) FROM products",
        "generic": True
    },
    {
        "nl_query": "sum total amount from orders",
        "intent": "select",
        "entities": {"table": "orders", "columns": ["SUM(total_amount)"], "conditions": []},
        "sql": "SELECT SUM(total_amount) FROM orders",
        "generic": True
    },
    
    # Generic complex queries
    {
        "nl_query": "find records in users table where department is engineering and role is manager",
        "intent": "select",
        "entities": {"table": "users", "columns": ["*"], "conditions": [{"column": "department", "operator": "=", "value": "engineering"}, {"column": "role", "operator": "=", "value": "manager"}]},
        "sql": "SELECT * FROM users WHERE department = 'engineering' AND role = 'manager'",
        "generic": True
    },
    {
        "nl_query": "show products in electronics category with price under 500",
        "intent": "select",
        "entities": {"table": "products", "columns": ["*"], "joins": [{"table": "categories", "on": "products.category_id = categories.id"}], "conditions": [{"column": "categories.name", "operator": "=", "value": "electronics"}, {"column": "products.price", "operator": "<", "value": 500}]},
        "sql": "SELECT * FROM products JOIN categories ON products.category_id = categories.id WHERE categories.name = 'electronics' AND products.price < 500",
        "generic": True
    },
    
    # Generic time-based queries
    {
        "nl_query": "show records created in the last month",
        "intent": "select",
        "entities": {"table": "orders", "columns": ["*"], "conditions": [{"column": "created_at", "operator": ">=", "value": "last_month"}]},
        "sql": "SELECT * FROM orders WHERE created_at >= date('now', '-1 month')",
        "generic": True
    },
    
    # Generic INSERT queries
    {
        "nl_query": "add new record to users table",
        "intent": "insert",
        "entities": {"table": "users", "values": {"name": "John Doe", "email": "john.doe@company.com", "role": "developer", "department": "engineering"}},
        "sql": "INSERT INTO users (name, email, role, department) VALUES ('John Doe', 'john.doe@company.com', 'developer', 'engineering')",
        "generic": True
    },
    
    # Generic UPDATE queries
    {
        "nl_query": "update user record to change role to manager",
        "intent": "update",
        "entities": {"table": "users", "set": {"role": "manager"}, "conditions": [{"column": "name", "operator": "=", "value": "John Smith"}]},
        "sql": "UPDATE users SET role = 'manager' WHERE name = 'John Smith'",
        "generic": True
    },
    
    # Generic DELETE queries
    {
        "nl_query": "remove record from users table",
        "intent": "delete",
        "entities": {"table": "users", "conditions": [{"column": "email", "operator": "=", "value": "john.doe@company.com"}]},
        "sql": "DELETE FROM users WHERE email = 'john.doe@company.com'",
        "generic": True
    },
    
    # Generic pattern-based queries
    {
        "nl_query": "find records containing the word 'test'",
        "intent": "select",
        "entities": {"table": "products", "columns": ["*"], "conditions": [{"column": "name", "operator": "LIKE", "value": "%test%"}]},
        "sql": "SELECT * FROM products WHERE name LIKE '%test%'",
        "generic": True
    },
    {
        "nl_query": "show records where status is not active",
        "intent": "select",
        "entities": {"table": "orders", "columns": ["*"], "conditions": [{"column": "status", "operator": "!=", "value": "active"}]},
        "sql": "SELECT * FROM orders WHERE status != 'active'",
        "generic": True
    },
    {
        "nl_query": "get records ordered by name",
        "intent": "select",
        "entities": {"table": "users", "columns": ["*"], "conditions": [], "order_by": "name"},
        "sql": "SELECT * FROM users ORDER BY name",
        "generic": True
    },
    {
        "nl_query": "limit results to 10 records",
        "intent": "select",
        "entities": {"table": "products", "columns": ["*"], "conditions": [], "limit": 10},
        "sql": "SELECT * FROM products LIMIT 10",
        "generic": True
    }
]

# Generic intent patterns for classification
INTENT_PATTERNS = {
    "select": ["show", "get", "find", "list", "display", "retrieve", "count", "calculate", "sum", "average", "select", "view", "see"],
    "insert": ["add", "create", "insert", "new", "add new", "create new", "insert new"],
    "update": ["update", "change", "modify", "edit", "alter", "set"],
    "delete": ["delete", "remove", "drop", "erase", "clear"]
}

# Generic entity patterns for extraction
ENTITY_PATTERNS = {
    "table": ["table", "table_name", "from_table"],
    "column": ["column", "field", "attribute", "property"],
    "operator": ["=", "!=", ">", "<", ">=", "<=", "LIKE", "IN", "BETWEEN", "IS NULL", "IS NOT NULL"],
    "value": ["value", "data", "content", "text", "number", "date"]
}

# Generic table and column mapping patterns
GENERIC_PATTERNS = {
    # Common table name patterns
    "table_patterns": {
        "users": ["user", "users", "person", "people", "employee", "employees", "customer", "customers"],
        "products": ["product", "products", "item", "items", "goods", "merchandise"],
        "categories": ["category", "categories", "type", "types", "group", "groups"],
        "orders": ["order", "orders", "purchase", "purchases", "transaction", "transactions"],
        "inventory": ["inventory", "stock", "stocks", "warehouse", "warehouses"]
    },
    
    # Common column name patterns
    "column_patterns": {
        "id": ["id", "ID", "Id", "primary_key", "key"],
        "name": ["name", "Name", "NAME", "title", "Title", "TITLE"],
        "email": ["email", "Email", "EMAIL", "e-mail", "mail"],
        "role": ["role", "Role", "ROLE", "position", "Position", "POSITION"],
        "department": ["department", "Department", "DEPT", "dept", "division", "Division"],
        "price": ["price", "Price", "PRICE", "cost", "Cost", "COST", "amount", "Amount"],
        "status": ["status", "Status", "STATUS", "state", "State", "STATE"],
        "created_at": ["created_at", "created", "Created", "date_created", "created_date", "timestamp"],
        "updated_at": ["updated_at", "updated", "Updated", "date_updated", "updated_date", "modified"]
    },
    
    # Common condition patterns
    "condition_patterns": {
        "equals": ["equals", "equal to", "is", "are", "="],
        "not_equals": ["not equals", "not equal to", "is not", "are not", "!="],
        "greater_than": ["greater than", "more than", "above", "over", ">"],
        "less_than": ["less than", "fewer than", "below", "under", "<"],
        "contains": ["contains", "has", "includes", "like", "LIKE"],
        "starts_with": ["starts with", "begins with", "starts", "begins"],
        "ends_with": ["ends with", "finishes with", "ends", "finishes"]
    }
} 