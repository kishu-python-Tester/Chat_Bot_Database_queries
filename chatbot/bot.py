import sys
import os
import logging

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.intent_classifier import IntentClassifier
from nlp.entity_extractor import EntityExtractor
from nlp.query_generator import QueryGenerator
from database.database import DatabaseManager
from config import Config

class DatabaseChatbot:
    def __init__(self, db_type=None):
        """Initialize the database chatbot (SELECT only)"""
        self.db_type = db_type or Config.get_active_database_type()
        self.db_manager = DatabaseManager(self.db_type)
        self.intent_classifier = IntentClassifier(self.db_manager)
        self.entity_extractor = EntityExtractor(self.db_manager)
        self.query_generator = QueryGenerator()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Test database connection
        self._test_connection()
        
        # Log training data summary
        self._log_training_summary()
    
    def _test_connection(self):
        """Test database connection and log status"""
        try:
            success, message = self.db_manager.test_connection()
            if success:
                self.logger.info(f"✅ Connected to {self.db_type} database: {message}")
            else:
                self.logger.warning(f"⚠️ Database connection warning: {message}")
        except Exception as e:
            self.logger.error(f"❌ Database connection failed: {e}")
            raise
    
    def _log_training_summary(self):
        """Log summary of generated training data"""
        try:
            summary = self.intent_classifier.get_training_summary()
            self.logger.info(f"📚 Training Data Summary:")
            self.logger.info(f"   Total examples: {summary['total_examples']}")
            self.logger.info(f"   Tables covered: {', '.join(summary['tables_covered'])}")
            self.logger.info(f"   Query types: {', '.join(summary['query_types'])}")
            self.logger.info(f"   Dynamic generation: {summary['dynamic_generation']}")
        except Exception as e:
            self.logger.warning(f"⚠️ Could not get training summary: {e}")
    
    def refresh_training_data(self):
        """Refresh training data from current database schema"""
        try:
            success = self.intent_classifier.refresh_training_data()
            if success:
                self._log_training_summary()
                return {"message": "Training data refreshed successfully"}
            else:
                return {"error": "Could not refresh training data"}
        except Exception as e:
            self.logger.error(f"Error refreshing training data: {e}")
            return {"error": str(e)}
    
    def process_query(self, natural_language_query):
        """Process natural language query and return results (SELECT only)"""
        try:
            self.logger.info(f"Processing query: {natural_language_query}")
            
            # Step 1: Classify intent (always SELECT)
            intent = self.intent_classifier.classify_intent(natural_language_query)
            confidence = self.intent_classifier.get_confidence(natural_language_query)
            
            self.logger.info(f"Intent classified as: {intent} (confidence: {confidence:.2f})")
            
            # Step 2: Extract entities
            entities = self.entity_extractor.extract_entities(natural_language_query)
            self.logger.info(f"Entities extracted: {entities}")
            
            # Step 3: Generate SQL query
            sql_query = self.query_generator.generate_sql(intent, entities)
            self.logger.info(f"Generated SQL: {sql_query}")
            
            # Step 4: Validate query
            is_safe, safety_message = self.query_generator.validate_query(sql_query)
            if not is_safe:
                return {
                    "success": False,
                    "error": f"Query blocked for safety: {safety_message}",
                    "intent": intent,
                    "confidence": confidence,
                    "entities": entities,
                    "sql_query": sql_query
                }
            
            # Step 5: Execute SELECT query
            results = self._execute_select_query(sql_query)
            
            # Step 6: Get query type
            query_type = self.query_generator.get_query_type(entities)
            
            # Step 7: Format response
            response = {
                "success": True,
                "intent": intent,
                "confidence": confidence,
                "entities": entities,
                "sql_query": sql_query,
                "query_type": query_type,
                "results": results,
                "suggestions": self.intent_classifier.get_suggestions(natural_language_query),
                "database_type": self.db_type
            }
            
            self.logger.info(f"Query processed successfully. Type: {query_type}, Results: {len(str(results))} characters")
            return response
            
        except Exception as e:
            self.logger.error(f"Error processing query: {e}")
            return {
                "success": False,
                "error": str(e),
                "intent": intent if 'intent' in locals() else "select",
                "confidence": confidence if 'confidence' in locals() else 0.0,
                "entities": entities if 'entities' in locals() else {},
                "sql_query": sql_query if 'sql_query' in locals() else "",
                "suggestions": self.intent_classifier.get_suggestions(natural_language_query) if 'natural_language_query' in locals() else [],
                "database_type": self.db_type
            }
    
    def _execute_select_query(self, sql_query):
        """Execute SELECT query and return results"""
        try:
            return self.db_manager.execute_query(sql_query)
        except Exception as e:
            self.logger.error(f"Error executing SELECT query: {e}")
            return {"error": str(e)}
    
    def get_database_info(self):
        """Get information about the database structure and data"""
        try:
            db_info = self.db_manager.get_database_info()
            
            # Get record counts for each table
            table_counts = {}
            for table in db_info.get("tables", []):
                count = self.db_manager.get_table_count(table)
                table_counts[table] = count
            
            info = {
                "database_type": self.db_type,
                "connection_string": db_info.get("connection_string", ""),
                "tables": table_counts,
                "schemas": db_info.get("schemas", {}),
                "sample_queries": [
                    "show me all records from users",
                    "find records with price less than 100",
                    "count total records in products table",
                    "show records where department equals engineering",
                    "get records with their category information"
                ]
            }
            
            return info
            
        except Exception as e:
            self.logger.error(f"Error getting database info: {e}")
            return {"error": str(e)}
    
    def reset_database(self):
        """Reset database and recreate sample data (SQLite only)"""
        if self.db_type != "sqlite":
            return {"error": f"Database reset is only supported for SQLite. Current database: {self.db_type}"}
        
        try:
            self.db_manager.reset_database()
            # Refresh training data after reset
            self.refresh_training_data()
            return {"message": "Database reset successfully"}
        except Exception as e:
            self.logger.error(f"Error resetting database: {e}")
            return {"error": str(e)}
    
    def change_database(self, new_db_type):
        """Change to a different database type"""
        try:
            # Validate new database type
            if new_db_type not in Config.DATABASE_CONFIG:
                return {"error": f"Unsupported database type: {new_db_type}"}
            
            # Update configuration
            Config.set_active_database(new_db_type)
            
            # Reinitialize with new database
            self.db_type = new_db_type
            self.db_manager = DatabaseManager(self.db_type)
            self.intent_classifier = IntentClassifier(self.db_manager)
            self.entity_extractor = EntityExtractor(self.db_manager)
            
            # Test new connection
            self._test_connection()
            
            # Log new training data summary
            self._log_training_summary()
            
            return {"message": f"Successfully switched to {new_db_type} database"}
            
        except Exception as e:
            self.logger.error(f"Error changing database: {e}")
            return {"error": str(e)}
    
    def get_available_databases(self):
        """Get list of available database types"""
        return list(Config.DATABASE_CONFIG.keys())
    
    def get_training_info(self):
        """Get information about current training data"""
        try:
            return self.intent_classifier.get_training_summary()
        except Exception as e:
            self.logger.error(f"Error getting training info: {e}")
            return {"error": str(e)} 