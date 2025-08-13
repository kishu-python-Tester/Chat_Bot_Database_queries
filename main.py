#!/usr/bin/env python3
"""
Database LLM Chatbot System
Main application entry point

This system provides a secure, local natural language interface to a SQLite database
without requiring external API calls.
"""

import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Main application entry point"""
    try:
        from chatbot.interface import ChatbotInterface
        
        print("🚀 Starting Database LLM Chatbot System...")
        print("📚 Loading natural language processing models...")
        
        # Initialize and start the chatbot interface
        interface = ChatbotInterface()
        interface.start()
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Make sure all dependencies are installed: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting chatbot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 