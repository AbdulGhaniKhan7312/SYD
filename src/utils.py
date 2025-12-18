import json
import os
from typing import List, Dict

DATA_PATH = "data/wellbeing_content.json"

def load_content() -> List[Dict]:
    """Loads wellbeing content from the local JSON file."""
    if not os.path.exists(DATA_PATH):
        # Fallback if file is missing (should not happen with your setup)
        return []
    
    with open(DATA_PATH, 'r') as f:
        return json.load(f)

def retrieve_relevant_content(analysis: Dict, all_content: List[Dict]) -> List[Dict]:
    """
    Selects content based on the user's analyzed themes.
    Adapts to the provided schema (tags, title, summary).
    """
    themes = [t.lower() for t in analysis.get('key_themes', [])]
    mood = analysis.get('sentiment', '').lower()
    
    scored_content = []
    
    for item in all_content:
        score = 0
        # Safe access to fields
        item_tags = [t.lower() for t in item.get('tags', [])]
        item_text = (item.get('title', '') + " " + item.get('summary', '')).lower()
        
        # 1. Tag Matching (High weight)
        if any(theme in item_tags for theme in themes):
            score += 3
            
        # 2. Text/Theme Matching (Medium weight)
        if any(theme in item_text for theme in themes):
            score += 2
            
        # 3. Sentiment heuristics
        if mood in ['stressed', 'anxious'] and ('breathing' in item_tags or 'calm' in item_text):
            score += 2
        if mood in ['tired', 'low energy'] and ('energy' in item_tags or 'mobility' in item_tags):
            score += 2
            
        # Default score to keep items in the pool if we have little context
        if score == 0:
            score = 1
            
        scored_content.append((score, item))
            
    # Sort by score descending and return the top 3 matches
    scored_content.sort(key=lambda x: x[0], reverse=True)
    return [x[1] for x in scored_content[:3]]