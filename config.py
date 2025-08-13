"""
Configuration file for Database LLM Chatbot System
Configure your database connection details and system settings here
"""

import os
from typing import Dict, Any

class Config:
    """Configuration class for the chatbot system"""
    
    # Database Configuration
    DATABASE_CONFIG = {
        # SQLite Configuration (default)
        "sqlite": {
            "type": "sqlite",
            "database": "chatbot.db",
            "echo": False,
            "pool_size": 10,
            "max_overflow": 20
        },
        
        # PostgreSQL Configuration
        "postgresql": {
            "type": "postgresql",
            "host": os.getenv("DB_HOST", "localhost"),
            "port": int(os.getenv("DB_PORT", "5432")),
            "database": os.getenv("DB_NAME", "chatbot_db"),
            "username": os.getenv("DB_USER", "postgres"),
            "password": os.getenv("DB_PASSWORD", ""),
            "echo": False,
            "pool_size": 10,
            "max_overflow": 20
        },
        
        # MySQL Configuration
        "mysql": {
            "type": "mysql",
            "host": os.getenv("DB_HOST", "localhost"),
            "port": int(os.getenv("DB_PORT", "3306")),
            "database": os.getenv("DB_NAME", "chatbot_db"),
            "username": os.getenv("DB_USER", "root"),
            "password": os.getenv("DB_PASSWORD", ""),
            "echo": False,
            "pool_size": 10,
            "max_overflow": 20,
            "charset": "utf8mb4"
        }
    }
    
    # Active database configuration
    ACTIVE_DB = os.getenv("ACTIVE_DB", "sqlite")
    
    # NLP Configuration
    NLP_CONFIG = {
        "spacy_model": "en_core_web_sm",
        "similarity_threshold": 0.3,
        "confidence_threshold": 0.5
    }
    
    # System Configuration
    SYSTEM_CONFIG = {
        "max_query_results": 1000,
        "query_timeout": 30,
        "enable_logging": True,
        "log_level": "INFO"
    }
    
    @classmethod
    def get_database_config(cls, db_type: str = None) -> Dict[str, Any]:
        """Get database configuration for specified type"""
        if db_type is None:
            db_type = cls.ACTIVE_DB
        
        if db_type not in cls.DATABASE_CONFIG:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        return cls.DATABASE_CONFIG[db_type].copy()
    
    @classmethod
    def get_connection_string(cls, db_type: str = None) -> str:
        """Get database connection string"""
        config = cls.get_database_config(db_type)
        
        if config["type"] == "sqlite":
            return f"sqlite:///{config['database']}"
        elif config["type"] == "postgresql":
            return f"postgresql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}"
        elif config["type"] == "mysql":
            return f"mysql+pymysql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}?charset={config.get('charset', 'utf8mb4')}"
        else:
            raise ValueError(f"Unsupported database type: {config['type']}")
    
    @classmethod
    def get_active_database_type(cls) -> str:
        """Get currently active database type"""
        return cls.ACTIVE_DB
    
    @classmethod
    def set_active_database(cls, db_type: str):
        """Set active database type"""
        if db_type not in cls.DATABASE_CONFIG:
            raise ValueError(f"Unsupported database type: {db_type}")
        cls.ACTIVE_DB = db_type
    
    @classmethod
    def get_nlp_config(cls) -> Dict[str, Any]:
        """Get NLP configuration"""
        return cls.NLP_CONFIG.copy()
    
    @classmethod
    def get_system_config(cls) -> Dict[str, Any]:
        """Get system configuration"""
        return cls.SYSTEM_CONFIG.copy()

# Environment variable overrides
def load_env_config():
    """Load configuration from environment variables"""
    # Database type
    if os.getenv("ACTIVE_DB"):
        Config.set_active_database(os.getenv("ACTIVE_DB"))
    
    # Database credentials
    if os.getenv("DB_HOST"):
        for db_type in ["postgresql", "mysql"]:
            if db_type in Config.DATABASE_CONFIG:
                Config.DATABASE_CONFIG[db_type]["host"] = os.getenv("DB_HOST")
    
    if os.getenv("DB_PORT"):
        for db_type in ["postgresql", "mysql"]:
            if db_type in Config.DATABASE_CONFIG:
                Config.DATABASE_CONFIG[db_type]["port"] = int(os.getenv("DB_PORT"))
    
    if os.getenv("DB_NAME"):
        for db_type in ["postgresql", "mysql"]:
            if db_type in Config.DATABASE_CONFIG:
                Config.DATABASE_CONFIG[db_type]["database"] = os.getenv("DB_NAME")
    
    if os.getenv("DB_USER"):
        for db_type in ["postgresql", "mysql"]:
            if db_type in Config.DATABASE_CONFIG:
                Config.DATABASE_CONFIG[db_type]["username"] = os.getenv("DB_USER")
    
    if os.getenv("DB_PASSWORD"):
        for db_type in ["postgresql", "mysql"]:
            if db_type in Config.DATABASE_CONFIG:
                Config.DATABASE_CONFIG[db_type]["password"] = os.getenv("DB_PASSWORD")

# Load environment configuration
load_env_config() 