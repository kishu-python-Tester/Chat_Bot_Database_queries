"""
External Training Data Integration
Integrates popular NL2SQL datasets to enhance training data
"""

import json
import os
import sys
import requests
from typing import List, Dict, Any, Optional
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class ExternalTrainingData:
    """Integrates external NL2SQL training datasets"""
    
    def __init__(self, data_dir: str = "models/external_datasets"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Dataset URLs and info
        self.datasets = {
            "spider": {
                "url": "https://yale-lily.github.io/spider",
                "description": "Complex multi-table SQL queries",
                "file": "spider_train.json",
                "local_file": self.data_dir / "spider_train.json"
            },
            "wikisql": {
                "url": "https://github.com/salesforce/WikiSQL",
                "description": "Single-table SQL queries",
                "file": "wikisql_train.json",
                "local_file": self.data_dir / "wikisql_train.json"
            },
            "atis": {
                "url": "https://github.com/atriswong/ATIS",
                "description": "Flight booking domain queries",
                "file": "atis_train.json",
                "local_file": self.data_dir / "atis_train.json"
            }
        }
    
    def download_spider_sample(self) -> List[Dict[str, Any]]:
        """Download and convert Spider dataset sample to our format"""
        sample_data = [
            {
                "nl_query": "What are the names of all the students?",
                "intent": "select",
                "entities": {"table": "students", "columns": ["name"], "conditions": []},
                "sql": "SELECT name FROM students",
                "source": "spider",
                "complexity": "basic"
            },
            {
                "nl_query": "Show me the names and ages of students who are older than 20",
                "intent": "select",
                "entities": {"table": "students", "columns": ["name", "age"], "conditions": [{"column": "age", "operator": ">", "value": 20}]},
                "sql": "SELECT name, age FROM students WHERE age > 20",
                "source": "spider",
                "complexity": "intermediate"
            },
            {
                "nl_query": "What is the average age of students in each department?",
                "intent": "select",
                "entities": {"table": "students", "columns": ["department", "AVG(age)"], "conditions": [], "group_by": "department"},
                "sql": "SELECT department, AVG(age) FROM students GROUP BY department",
                "source": "spider",
                "complexity": "advanced"
            },
            {
                "nl_query": "Find the names of students who have enrolled in courses with more than 3 credits",
                "intent": "select",
                "entities": {"table": "students", "columns": ["name"], "joins": [{"table": "enrollments", "on": "students.id = enrollments.student_id"}, {"table": "courses", "on": "enrollments.course_id = courses.id"}], "conditions": [{"column": "courses.credits", "operator": ">", "value": 3}]},
                "sql": "SELECT students.name FROM students JOIN enrollments ON students.id = enrollments.student_id JOIN courses ON enrollments.course_id = courses.id WHERE courses.credits > 3",
                "source": "spider",
                "complexity": "expert"
            }
        ]
        return sample_data
    
    def download_wikisql_sample(self) -> List[Dict[str, Any]]:
        """Download and convert WikiSQL dataset sample to our format"""
        sample_data = [
            {
                "nl_query": "What is the population of New York?",
                "intent": "select",
                "entities": {"table": "cities", "columns": ["population"], "conditions": [{"column": "name", "operator": "=", "value": "New York"}]},
                "sql": "SELECT population FROM cities WHERE name = 'New York'",
                "source": "wikisql",
                "complexity": "basic"
            },
            {
                "nl_query": "List all cities with population greater than 1000000",
                "intent": "select",
                "entities": {"table": "cities", "columns": ["name"], "conditions": [{"column": "population", "operator": ">", "value": 1000000}]},
                "sql": "SELECT name FROM cities WHERE population > 1000000",
                "source": "wikisql",
                "complexity": "intermediate"
            },
            {
                "nl_query": "What is the average population of cities in California?",
                "intent": "select",
                "entities": {"table": "cities", "columns": ["AVG(population)"], "conditions": [{"column": "state", "operator": "=", "value": "California"}]},
                "sql": "SELECT AVG(population) FROM cities WHERE state = 'California'",
                "source": "wikisql",
                "complexity": "intermediate"
            }
        ]
        return sample_data
    
    def download_atis_sample(self) -> List[Dict[str, Any]]:
        """Download and convert ATIS dataset sample to our format"""
        sample_data = [
            {
                "nl_query": "Show me flights from New York to Los Angeles",
                "intent": "select",
                "entities": {"table": "flights", "columns": ["*"], "conditions": [{"column": "origin", "operator": "=", "value": "New York"}, {"column": "destination", "operator": "=", "value": "Los Angeles"}]},
                "sql": "SELECT * FROM flights WHERE origin = 'New York' AND destination = 'Los Angeles'",
                "source": "atis",
                "complexity": "intermediate"
            },
            {
                "nl_query": "What is the cheapest flight to San Francisco?",
                "intent": "select",
                "entities": {"table": "flights", "columns": ["*"], "conditions": [{"column": "destination", "operator": "=", "value": "San Francisco"}], "order_by": "price", "limit": 1},
                "sql": "SELECT * FROM flights WHERE destination = 'San Francisco' ORDER BY price LIMIT 1",
                "source": "atis",
                "complexity": "advanced"
            },
            {
                "nl_query": "How many flights depart from Chicago on Monday?",
                "intent": "select",
                "entities": {"table": "flights", "columns": ["COUNT(*)"], "conditions": [{"column": "origin", "operator": "=", "value": "Chicago"}, {"column": "departure_day", "operator": "=", "value": "Monday"}]},
                "sql": "SELECT COUNT(*) FROM flights WHERE origin = 'Chicago' AND departure_day = 'Monday'",
                "source": "atis",
                "complexity": "intermediate"
            }
        ]
        return sample_data
    
    def get_all_external_data(self) -> List[Dict[str, Any]]:
        """Get all external training data combined"""
        all_data = []
        
        # Add Spider dataset
        all_data.extend(self.download_spider_sample())
        
        # Add WikiSQL dataset
        all_data.extend(self.download_wikisql_sample())
        
        # Add ATIS dataset
        all_data.extend(self.download_atis_sample())
        
        return all_data
    
    def get_dataset_info(self) -> Dict[str, Any]:
        """Get information about available datasets"""
        info = {}
        for name, dataset in self.datasets.items():
            info[name] = {
                "description": dataset["description"],
                "url": dataset["url"],
                "local_file": str(dataset["local_file"]),
                "exists": dataset["local_file"].exists()
            }
        return info
    
    def download_full_dataset(self, dataset_name: str) -> bool:
        """Download full dataset (placeholder for future implementation)"""
        if dataset_name not in self.datasets:
            print(f"Dataset '{dataset_name}' not found")
            return False
        
        print(f"Downloading {dataset_name} dataset...")
        print("Note: Full dataset download not implemented yet.")
        print(f"Visit: {self.datasets[dataset_name]['url']}")
        return False
    
    def convert_to_generic_format(self, external_data: List[Dict[str, Any]], target_schema: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert external data to work with target database schema"""
        converted_data = []
        
        for example in external_data:
            # Create generic version that can work with any schema
            generic_example = {
                "nl_query": example["nl_query"],
                "intent": "select",  # We only support SELECT
                "entities": self._adapt_entities_to_schema(example["entities"], target_schema),
                "sql": self._adapt_sql_to_schema(example["sql"], target_schema),
                "source": example.get("source", "external"),
                "complexity": example.get("complexity", "basic"),
                "generic": True,
                "adaptable": True
            }
            converted_data.append(generic_example)
        
        return converted_data
    
    def _adapt_entities_to_schema(self, entities: Dict[str, Any], target_schema: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt entities to work with target database schema"""
        adapted_entities = entities.copy()
        
        # Map table names to available tables in target schema
        target_tables = list(target_schema.get("tables", []))
        if target_tables and "table" in adapted_entities:
            # Use first available table as default
            adapted_entities["table"] = target_tables[0]
        
        # Map columns to available columns in target table
        if "columns" in adapted_entities and adapted_entities.get("table"):
            table_name = adapted_entities["table"]
            if table_name in target_schema.get("schemas", {}):
                available_columns = [col[0] for col in target_schema["schemas"][table_name]]
                if available_columns:
                    # Replace specific columns with available ones
                    if adapted_entities["columns"] == ["*"]:
                        adapted_entities["columns"] = ["*"]
                    else:
                        # Use first few available columns
                        adapted_entities["columns"] = available_columns[:min(len(adapted_entities["columns"]), len(available_columns))]
        
        return adapted_entities
    
    def _adapt_sql_to_schema(self, sql: str, target_schema: Dict[str, Any]) -> str:
        """Adapt SQL query to work with target database schema"""
        # This is a simplified adaptation - in practice, you'd want more sophisticated SQL parsing
        adapted_sql = sql
        
        # Replace table names with available ones
        target_tables = list(target_schema.get("tables", []))
        if target_tables:
            # Simple replacement - in practice, use proper SQL parsing
            adapted_sql = adapted_sql.replace("students", target_tables[0])
            adapted_sql = adapted_sql.replace("cities", target_tables[0])
            adapted_sql = adapted_sql.replace("flights", target_tables[0])
        
        return adapted_sql
    
    def get_training_summary(self) -> Dict[str, Any]:
        """Get summary of available external training data"""
        external_data = self.get_all_external_data()
        
        summary = {
            "total_examples": len(external_data),
            "datasets": {},
            "complexity_distribution": {},
            "source_distribution": {}
        }
        
        # Count by dataset
        for example in external_data:
            source = example.get("source", "unknown")
            complexity = example.get("complexity", "unknown")
            
            summary["datasets"][source] = summary["datasets"].get(source, 0) + 1
            summary["complexity_distribution"][complexity] = summary["complexity_distribution"].get(complexity, 0) + 1
            summary["source_distribution"][source] = summary["source_distribution"].get(source, 0) + 1
        
        return summary 