#!/usr/bin/env python3
"""
Training Data Management Script
Manages dynamic training data and external datasets
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def show_dynamic_training_info():
    """Show information about dynamic training data generation"""
    print("\n🚀 Dynamic Training Data Generation")
    print("=" * 50)
    print("The system automatically generates training data from your database schema!")
    print("\n✨ Features:")
    print("• Connects to your database and discovers tables/columns")
    print("• Generates training examples based on actual schema")
    print("• Adapts to different database types (SQLite, PostgreSQL, MySQL)")
    print("• Creates generic patterns that work with any data")
    print("• Automatically refreshes when database changes")
    
    print("\n🔧 How it works:")
    print("1. System connects to configured database")
    print("2. Discovers all tables and their columns")
    print("3. Generates training examples for each table")
    print("4. Creates generic patterns for common query types")
    print("5. Combines with static and external training data")
    
    print("\n💡 Benefits:")
    print("• No manual training data entry required")
    print("• Automatically adapts to new databases")
    print("• Schema changes automatically update training")
    print("• Generic patterns work across different domains")

def show_external_datasets():
    """Show information about external training datasets"""
    print("\n🌐 External Training Datasets")
    print("=" * 50)
    
    try:
        from nlp.external_training import ExternalTrainingData
        
        external_training = ExternalTrainingData()
        dataset_info = external_training.get_dataset_info()
        
        print("Available datasets:")
        for name, info in dataset_info.items():
            status = "✅ Available" if info["exists"] else "📥 Download Required"
            print(f"\n• [bold]{name.upper()}[/bold] - {info['description']}")
            print(f"  Status: {status}")
            print(f"  URL: {info['url']}")
        
        print("\n📊 Sample Queries:")
        external_data = external_training.get_all_external_data()
        
        for i, example in enumerate(external_data[:5]):  # Show first 5
            source = example.get("source", "unknown").upper()
            complexity = example.get("complexity", "basic").title()
            query = example["nl_query"]
            
            print(f"\n{i+1}. {query}")
            print(f"   Source: {source} | Complexity: {complexity}")
        
        if len(external_data) > 5:
            print(f"\n... and {len(external_data) - 5} more examples")
            
    except Exception as e:
        print(f"Error loading external datasets: {e}")

def show_training_commands():
    """Show available training commands"""
    print("\n🛠️ Training Commands")
    print("=" * 50)
    print("Available commands in the chatbot:")
    print("\n• [bold]training[/bold] or [bold]train[/bold] - Show training data summary")
    print("• [bold]external[/bold] or [bold]datasets[/bold] - Show external datasets")
    print("• [bold]download <dataset>[/bold] - Download specific dataset")
    print("• [bold]refresh[/bold] or [bold]reload[/bold] - Refresh training data")
    
    print("\n📝 Example usage:")
    print("• In chatbot: 'training' - Shows current training data")
    print("• In chatbot: 'external' - Shows available datasets")
    print("• In chatbot: 'download spider' - Downloads Spider dataset")
    print("• In chatbot: 'refresh' - Regenerates training data")

def show_database_schema_info():
    """Show current database schema information"""
    print("\n🗄️ Database Schema Information")
    print("=" * 50)
    
    try:
        from database.database import DatabaseManager
        from config import Config
        
        config = Config()
        db_manager = DatabaseManager()
        
        print(f"Active Database: {config.ACTIVE_DB.upper()}")
        
        # Test connection
        if db_manager.test_connection():
            print("✅ Connection successful")
            
            # Get database info
            db_info = db_manager.get_database_info()
            
            if "error" not in db_info:
                print(f"\n📊 Database Information:")
                print(f"• Type: {db_info.get('database_type', 'Unknown')}")
                print(f"• Tables: {len(db_info.get('tables', []))}")
                
                for table in db_info.get("tables", []):
                    count = db_manager.get_table_count(table)
                    print(f"  - {table}: {count} records")
                    
                    if "schemas" in db_info and table in db_info["schemas"]:
                        columns = [col[0] for col in db_info["schemas"][table]]
                        print(f"    Columns: {', '.join(columns)}")
            else:
                print(f"❌ Error getting database info: {db_info['error']}")
        else:
            print("❌ Connection failed")
            
    except Exception as e:
        print(f"Error getting database info: {e}")

def refresh_training_data():
    """Refresh training data from database"""
    print("\n🔄 Refreshing Training Data")
    print("=" * 50)
    
    try:
        from chatbot.bot import DatabaseChatbot
        
        print("Initializing chatbot...")
        chatbot = DatabaseChatbot()
        
        print("Refreshing training data...")
        chatbot.refresh_training_data()
        
        print("✅ Training data refreshed successfully!")
        
        # Show updated training info
        training_info = chatbot.get_training_info()
        print(f"\n📊 Updated Training Summary:")
        print(f"• Total examples: {training_info.get('total_examples', 0)}")
        print(f"• Static examples: {training_info.get('static_examples', 0)}")
        print(f"• Dynamic examples: {training_info.get('dynamic_examples', 0)}")
        print(f"• External examples: {training_info.get('external_examples', 0)}")
        
    except Exception as e:
        print(f"❌ Error refreshing training data: {e}")

def switch_database():
    """Show database switching options"""
    print("\n🔄 Database Switching")
    print("=" * 50)
    print("To switch databases, use the 'switch' command in the chatbot interface.")
    print("\nSupported databases:")
    print("• [bold]SQLite[/bold] - Local file-based database (default)")
    print("• [bold]PostgreSQL[/bold] - Advanced relational database")
    print("• [bold]MySQL[/bold] - High-performance database")
    
    print("\n📝 Configuration:")
    print("• Set ACTIVE_DB environment variable")
    print("• Or use .env file (copy from env.example)")
    print("• Or use 'switch' command in chatbot")
    
    print("\n💡 Note: Training data automatically adapts to new database schema!")

def show_configuration():
    """Show current configuration"""
    print("\n⚙️ Current Configuration")
    print("=" * 50)
    
    try:
        from config import Config
        
        config = Config()
        
        print(f"Active Database: {config.ACTIVE_DB}")
        print(f"Database Host: {config.DB_HOST}")
        print(f"Database Port: {config.DB_PORT}")
        print(f"Database Name: {config.DB_NAME}")
        print(f"Database User: {config.DB_USER}")
        print(f"Operation Mode: SELECT ONLY")
        
        print("\n🔧 Environment Variables:")
        print("• ACTIVE_DB - Database type (sqlite/postgresql/mysql)")
        print("• DB_HOST - Database server hostname")
        print("• DB_PORT - Database server port")
        print("• DB_NAME - Database name")
        print("• DB_USER - Database username")
        print("• DB_PASSWORD - Database password")
        
    except Exception as e:
        print(f"Error loading configuration: {e}")

def main():
    """Main menu for training data management"""
    while True:
        print("\n" + "=" * 60)
        print("🤖 Database LLM Chatbot - Training Data Management")
        print("=" * 60)
        print("\nSelect an option:")
        print("1. 📚 Dynamic Training Data Info")
        print("2. 🌐 External Datasets Info")
        print("3. 🛠️ Training Commands")
        print("4. 🗄️ Database Schema Info")
        print("5. 🔄 Refresh Training Data")
        print("6. 🔄 Database Switching")
        print("7. ⚙️ Configuration")
        print("8. 🚀 Start Chatbot")
        print("9. ❌ Exit")
        
        try:
            choice = input("\nEnter your choice (1-9): ").strip()
            
            if choice == "1":
                show_dynamic_training_info()
            elif choice == "2":
                show_external_datasets()
            elif choice == "3":
                show_training_commands()
            elif choice == "4":
                show_database_schema_info()
            elif choice == "5":
                refresh_training_data()
            elif choice == "6":
                switch_database()
            elif choice == "7":
                show_configuration()
            elif choice == "8":
                print("\n🚀 Starting chatbot...")
                print("Use 'python main.py' to start the chatbot interface")
                break
            elif choice == "9":
                print("\n👋 Goodbye!")
                break
            else:
                print("\n❌ Invalid choice. Please enter a number between 1-9.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main() 