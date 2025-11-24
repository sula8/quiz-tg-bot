import json
import os

# Module-level variable to cache the questions data
_QUESTIONS_DATA = None

def load_questions():
    """Load questions from quiz_config.json and cache them."""
    global _QUESTIONS_DATA
    
    file_path = os.path.join(os.path.dirname(__file__), '../data/quiz_config.json')
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Questions file not found at {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        _QUESTIONS_DATA = json.load(f)
    
    return _QUESTIONS_DATA

def get_questions():
    """Get cached questions data, loading if necessary."""
    global _QUESTIONS_DATA
    if _QUESTIONS_DATA is None:
        return load_questions()
    return _QUESTIONS_DATA

def reload_questions():
    """Force reload questions from disk."""
    return load_questions()
