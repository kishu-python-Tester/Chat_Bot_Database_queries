import spacy
import re
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.training_data import INTENT_PATTERNS, TRAINING_DATA
from nlp.dynamic_training import DynamicTrainingGenerator
from nlp.external_training import ExternalTrainingData

class IntentClassifier:
    """Classifies user intent using multiple classification methods"""
    
    def __init__(self, database_manager=None):
        """Initialize with database manager for dynamic training"""
        self.nlp = spacy.load("en_core_web_sm")
        self.patterns = INTENT_PATTERNS
        self.training_data = TRAINING_DATA.copy()
        
        # Initialize dynamic training generator
        if database_manager:
            self.dynamic_generator = DynamicTrainingGenerator(database_manager)
            self.external_training = ExternalTrainingData()
            self._update_training_data()
        else:
            self.dynamic_generator = None
            self.external_training = None
    
    def _update_training_data(self):
        """Update training data with dynamic and external data"""
        if not self.dynamic_generator:
            return
        
        # Get dynamic training data from database schema
        dynamic_data = self.dynamic_generator.generate_training_data()
        
        # Get external training data from popular datasets
        external_data = []
        if self.external_training:
            external_data = self.external_training.get_all_external_data()
            
            # Convert external data to work with current database schema
            if self.dynamic_generator.db_manager:
                schema_info = self.dynamic_generator.db_manager.get_database_info()
                external_data = self.external_training.convert_to_generic_format(external_data, schema_info)
        
        # Combine all training data
        self.training_data = TRAINING_DATA + dynamic_data + external_data
        
        print(f"📚 Training data updated: {len(TRAINING_DATA)} static + {len(dynamic_data)} dynamic + {len(external_data)} external = {len(self.training_data)} total examples")
    
    def refresh_training_data(self):
        """Refresh training data from database and external sources"""
        if self.dynamic_generator:
            self._update_training_data()
    
    def classify_intent(self, text: str) -> str:
        """Classify user intent - now only returns 'select' with sub-classification"""
        # Always classify as select since we only support SELECT operations
        intent = "select"
        
        # But internally classify the type of SELECT query for better understanding
        sub_intent = self._classify_select_type(text)
        
        return intent
    
    def _classify_select_type(self, text: str) -> str:
        """Classify the type of SELECT query"""
        text_lower = text.lower()
        
        # Check for aggregation queries
        if any(word in text_lower for word in ["count", "sum", "average", "avg", "maximum", "minimum", "max", "min"]):
            return "aggregation_select"
        
        # Check for JOIN queries
        if any(word in text_lower for word in ["with", "join", "together", "combined", "related"]):
            return "join_select"
        
        # Check for complex WHERE conditions
        if any(word in text_lower for word in ["where", "filter", "condition", "criteria"]):
            return "conditional_select"
        
        # Check for ordering
        if any(word in text_lower for word in ["order", "sort", "ascending", "descending", "highest", "lowest"]):
            return "ordered_select"
        
        # Check for limiting results
        if any(word in text_lower for word in ["limit", "first", "last", "top", "bottom"]):
            return "limited_select"
        
        # Default to basic select
        return "basic_select"
    
    def _pattern_based_classification(self, text: str) -> str:
        """Pattern-based intent classification - now only for SELECT"""
        text_lower = text.lower()
        
        # Only look for SELECT patterns
        for pattern in self.patterns.get("select", []):
            if pattern in text_lower:
                return "select"
        
        # Default to select for any query
        return "select"
    
    def _keyword_based_classification(self, text: str) -> str:
        """Keyword-based intent classification - now only for SELECT"""
        text_lower = text.lower()
        
        # Keywords that indicate SELECT operations
        select_keywords = [
            "show", "get", "find", "list", "display", "retrieve", "count", 
            "calculate", "sum", "average", "select", "view", "see", "what",
            "how many", "which", "where", "when", "who"
        ]
        
        for keyword in select_keywords:
            if keyword in text_lower:
                return "select"
        
        return "select"  # Default to select
    
    def _similarity_based_classification(self, text: str) -> str:
        """Similarity-based intent classification - now only for SELECT"""
        text_doc = self.nlp(text.lower())
        
        best_match = None
        best_score = 0
        
        # Only consider SELECT examples
        select_examples = [ex for ex in self.training_data if ex.get("intent") == "select"]
        
        for example in select_examples:
            example_doc = self.nlp(example["nl_query"].lower())
            similarity = text_doc.similarity(example_doc)
            
            if similarity > best_score:
                best_score = similarity
                best_match = example
        
        if best_match and best_score > 0.3:
            return "select"
        
        return "select"  # Default to select
    
    def get_confidence(self, text: str) -> float:
        """Get confidence score for the classification - now only for SELECT"""
        # Since we only support SELECT, confidence is based on how well we can parse the query
        confidence = 0.5  # Base confidence
        
        # Boost confidence based on SELECT-specific patterns
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["show", "get", "find", "list", "display"]):
            confidence += 0.3
        
        if any(word in text_lower for word in ["from", "table", "where", "select"]):
            confidence += 0.2
        
        return min(confidence, 1.0)
    
    def get_suggestions(self, text: str) -> list:
        """Get suggestions for similar queries - now only for SELECT"""
        suggestions = []
        text_lower = text.lower()
        
        # Only suggest SELECT examples
        select_examples = [ex for ex in self.training_data if ex.get("intent") == "select"]
        
        for example in select_examples:
            if any(word in example["nl_query"].lower() for word in text_lower.split()):
                suggestions.append(example["nl_query"])
        
        return suggestions[:5]  # Return top 5 suggestions
    
    def get_training_summary(self) -> dict:
        """Get summary of training data including external datasets"""
        summary = {
            "total_examples": len(self.training_data),
            "static_examples": len([ex for ex in self.training_data if not ex.get("dynamic") and not ex.get("source")]),
            "dynamic_examples": len([ex for ex in self.training_data if ex.get("dynamic")]),
            "external_examples": len([ex for ex in self.training_data if ex.get("source")]),
            "intent_distribution": {},
            "source_distribution": {},
            "complexity_distribution": {}
        }
        
        # Count by intent (should all be "select")
        for example in self.training_data:
            intent = example.get("intent", "unknown")
            source = example.get("source", "static")
            complexity = example.get("complexity", "basic")
            
            summary["intent_distribution"][intent] = summary["intent_distribution"].get(intent, 0) + 1
            summary["source_distribution"][source] = summary["source_distribution"].get(source, 0) + 1
            summary["complexity_distribution"][complexity] = summary["complexity_distribution"].get(complexity, 0) + 1
        
        # Add external dataset info if available
        if self.external_training:
            external_summary = self.external_training.get_training_summary()
            summary["external_datasets"] = external_summary
        
        return summary 