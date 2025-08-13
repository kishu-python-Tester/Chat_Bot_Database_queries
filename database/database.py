from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.exc import SQLAlchemyError
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from database.models import Base

class DatabaseManager:
    def __init__(self, db_type=None):
        """Initialize database manager with specified database type"""
        self.db_type = db_type or Config.get_active_database_type()
        self.engine = None
        self.SessionLocal = None
        self.connection_string = None
        
        # Get database configuration
        self.db_config = Config.get_database_config(self.db_type)
        self.connection_string = Config.get_connection_string(self.db_type)
        
    def create_engine(self):
        """Create database engine based on configuration"""
        try:
            if self.db_type == "sqlite":
                self.engine = create_engine(
                    self.connection_string,
                    echo=self.db_config.get("echo", False)
                )
            else:
                # PostgreSQL or MySQL
                self.engine = create_engine(
                    self.connection_string,
                    echo=self.db_config.get("echo", False),
                    pool_size=self.db_config.get("pool_size", 10),
                    max_overflow=self.db_config.get("max_overflow", 20)
                )
            
            return self.engine
            
        except Exception as e:
            raise Exception(f"Failed to create database engine for {self.db_type}: {e}")
    
    def test_connection(self):
        """Test database connection"""
        try:
            if not self.engine:
                self.create_engine()
            
            with self.engine.connect() as connection:
                if self.db_type == "sqlite":
                    result = connection.execute(text("SELECT 1"))
                elif self.db_type == "postgresql":
                    result = connection.execute(text("SELECT 1"))
                elif self.db_type == "mysql":
                    result = connection.execute(text("SELECT 1"))
                
                return True, "Connection successful"
                
        except Exception as e:
            return False, f"Connection failed: {e}"
    
    def get_database_info(self):
        """Get database information and schema"""
        try:
            if not self.engine:
                self.create_engine()
            
            with self.engine.connect() as connection:
                if self.db_type == "sqlite":
                    # Get tables for SQLite
                    result = connection.execute(text("""
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name NOT LIKE 'sqlite_%'
                    """))
                    tables = [row[0] for row in result.fetchall()]
                    
                elif self.db_type == "postgresql":
                    # Get tables for PostgreSQL
                    result = connection.execute(text("""
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_schema = 'public'
                    """))
                    tables = [row[0] for row in result.fetchall()]
                    
                elif self.db_type == "mysql":
                    # Get tables for MySQL
                    result = connection.execute(text("""
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_schema = %s
                    """), (self.db_config["database"],))
                    tables = [row[0] for row in result.fetchall()]
                
                # Get table schemas
                schemas = {}
                for table in tables:
                    if self.db_type == "sqlite":
                        result = connection.execute(text(f"PRAGMA table_info({table})"))
                        columns = [(row[1], row[2]) for row in result.fetchall()]
                    elif self.db_type == "postgresql":
                        result = connection.execute(text("""
                            SELECT column_name, data_type 
                            FROM information_schema.columns 
                            WHERE table_name = %s
                        """), (table,))
                        columns = [(row[0], row[1]) for row in result.fetchall()]
                    elif self.db_type == "mysql":
                        result = connection.execute(text("""
                            SELECT column_name, data_type 
                            FROM information_schema.columns 
                            WHERE table_name = %s
                        """), (table,))
                        columns = [(row[0], row[1]) for row in result.fetchall()]
                    
                    schemas[table] = columns
                
                return {
                    "database_type": self.db_type,
                    "tables": tables,
                    "schemas": schemas,
                    "connection_string": self.connection_string
                }
                
        except Exception as e:
            raise Exception(f"Failed to get database info: {e}")
    
    def execute_query(self, sql_query, params=None):
        """Execute a SQL query and return results"""
        try:
            if not self.engine:
                self.create_engine()
            
            with self.engine.connect() as connection:
                if params:
                    result = connection.execute(text(sql_query), params)
                else:
                    result = connection.execute(text(sql_query))
                
                # Get column names
                columns = result.keys()
                
                # Fetch all rows
                rows = result.fetchall()
                
                return {
                    "columns": list(columns),
                    "rows": [list(row) for row in rows],
                    "row_count": len(rows)
                }
                
        except Exception as e:
            raise Exception(f"Query execution failed: {e}")
    
    def execute_modification(self, sql_query, params=None):
        """Execute INSERT, UPDATE, DELETE queries"""
        try:
            if not self.engine:
                self.create_engine()
            
            with self.engine.begin() as connection:
                if params:
                    result = connection.execute(text(sql_query), params)
                else:
                    result = connection.execute(text(sql_query))
                
                return {
                    "affected_rows": result.rowcount,
                    "lastrowid": getattr(result, 'lastrowid', None)
                }
                
        except Exception as e:
            raise Exception(f"Modification query failed: {e}")
    
    def create_tables(self):
        """Create tables if they don't exist (SQLite only)"""
        if self.db_type != "sqlite":
            raise Exception(f"Table creation is only supported for SQLite. Current database: {self.db_type}")
        
        if not self.engine:
            self.create_engine()
        
        Base.metadata.create_all(self.engine)
    
    def get_session(self):
        """Get database session (for ORM operations)"""
        if not self.SessionLocal:
            if not self.engine:
                self.create_engine()
            
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        return self.SessionLocal()
    
    def close_session(self, session):
        """Close database session"""
        if session:
            session.close()
    
    def reset_database(self):
        """Reset database (SQLite only)"""
        if self.db_type != "sqlite":
            raise Exception(f"Database reset is only supported for SQLite. Current database: {self.db_type}")
        
        if self.engine:
            Base.metadata.drop_all(self.engine)
            Base.metadata.create_all(self.engine)
    
    def get_table_count(self, table_name):
        """Get record count for a specific table"""
        try:
            result = self.execute_query(f"SELECT COUNT(*) FROM {table_name}")
            return result["rows"][0][0] if result["rows"] else 0
        except Exception:
            return 0 