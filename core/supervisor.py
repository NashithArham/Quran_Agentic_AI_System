"""
Supervisor: sends each question to one of four agents.

The routing uses weighted keyword patterns, not a language model.
"""

import re
import os
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from core.state_manager import StateManager, AppState
from agents.islamic_scholar import IslamicScholarAgent
from agents.prayer_assistant import PrayerAssistantAgent
from agents.verse_finder import VerseFinderAgent
from agents.dua_helper import DuaHelperAgent

# Load environment variables from .env file
load_dotenv()

# Groq retires models regularly. Set GROQ_MODEL in .env to use another one.
DEFAULT_MODEL = "openai/gpt-oss-20b"

class QuranAppSupervisor:
    """Main supervisor that routes requests to appropriate agents."""
    
    def __init__(self):
        self.state_manager = StateManager()
        
        # Initialize LLM
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("⚠️  Warning: GROQ_API_KEY not found. Using demo mode.")
            self.llm = None
        else:
            self.llm = ChatGroq(api_key=api_key, model=os.getenv("GROQ_MODEL", DEFAULT_MODEL))
        
        # Initialize agents
        self.agents = {
            "scholar": IslamicScholarAgent(self.llm),
            "prayer": PrayerAssistantAgent(self.llm),
            "verse": VerseFinderAgent(self.llm),
            "dua": DuaHelperAgent(self.llm)
        }
    
    def route_request(self, user_input: str) -> str:
        """Enhanced routing with better hybrid query detection and topic analysis."""
        user_input_lower = user_input.lower()
        
        # Enhanced keyword matching with priority scoring
        routing_scores = {
            "prayer": 0,
            "verse": 0,
            "dua": 0,
            "scholar": 0
        }
        
        # Prayer-related keywords with weights
        prayer_patterns = {
            # High priority prayer keywords
            "prayer time|salah time|namaz time|when is": 3,
            "fajr|dhuhr|asr|maghrib|isha": 3,
            "qibla|direction|mecca|kaaba": 3,
            "completed|track|goal|progress|streak": 2,
            # Medium priority
            "prayer|salah|namaz": 1,
            "time for prayer|prayer schedule": 2
        }
        
        # Verse-related keywords with weights  
        verse_patterns = {
            # High priority verse keywords
            "verse|ayah": 3,
            "surah [a-z-]+|chapter [0-9]+": 3,
            "quran verse|quranic verse": 3,
            "al-[a-z]+": 2,  # Surah names starting with Al-
            "show me verse|recite verse": 3,
            "2:255|ayatul kursi": 3,
            # Medium priority
            "quran|qoran": 1,
            "chapter|sura": 1
        }
        
        # Dua-related keywords with weights
        dua_patterns = {
            # High priority dua keywords
            "dua|supplication": 3,
            "protection|protect me": 2,
            "traveling dua|travel prayer": 3,
            "morning dua|evening dua": 3,
            "forgiveness|forgive": 2,
            "anxious|anxiety|worried": 2,
            "grateful|gratitude|thank": 2,
            "sleep|wake up|study": 1,
            "success|help me": 1
        }
        
        # Scholar-related keywords with weights
        scholar_patterns = {
            "islamic|islam": 1,
            "hadith|sunnah": 2,
            "prophet|muhammad": 1,
            "halal|haram": 2,
            "islamic ruling|what does islam say": 2,
            "explain|meaning|significance": 1,
            "history|story": 1
        }
        
        # Calculate scores for each category
        patterns_map = {
            "prayer": prayer_patterns,
            "verse": verse_patterns,
            "dua": dua_patterns,
            "scholar": scholar_patterns
        }
        
        for category, patterns in patterns_map.items():
            for pattern, weight in patterns.items():
                if re.search(pattern, user_input_lower):
                    routing_scores[category] += weight
        
        # Special hybrid query detection
        hybrid_indicators = [
            "and", "also", "plus", "along with", "as well as", 
            "tell me about", "what about", "how about"
        ]
        
        has_hybrid = any(indicator in user_input_lower for indicator in hybrid_indicators)
        
        # Find the category with highest score
        max_score = max(routing_scores.values())
        if max_score == 0:
            # No clear match, check for more general patterns
            if any(word in user_input_lower for word in ["time", "when", "what time"]):
                return "prayer"
            elif any(word in user_input_lower for word in ["verse", "chapter", "surah"]):
                return "verse"
            elif any(word in user_input_lower for word in ["pray", "prayer", "dua"]):
                return "dua"
            else:
                return "scholar"  # Default fallback
        
        # Get the category with highest score
        best_category = max(routing_scores, key=routing_scores.get)
        
        # Handle ties or close scores (within 1 point)
        tied_categories = [cat for cat, score in routing_scores.items() if score >= max_score - 1 and score > 0]
        
        if len(tied_categories) > 1 and has_hybrid:
            # For hybrid queries, prioritize based on specific patterns
            if "prayer" in tied_categories and ("time" in user_input_lower or "qibla" in user_input_lower):
                return "prayer"
            elif "verse" in tied_categories and ("verse" in user_input_lower or "surah" in user_input_lower):
                return "verse"
            elif "dua" in tied_categories and "dua" in user_input_lower:
                return "dua"
        
        return best_category
    
    def process_request(self, user_input: str, user_id: str = "default_user") -> str:
        """Process user request through the multi-agent system."""
        try:
            # Get or create user session
            state = self.state_manager.get_or_create_session(user_id)
            
            # Route to appropriate agent
            agent_type = self.route_request(user_input)
            agent = self.agents[agent_type]
            
            # Process request
            response = agent.process(user_input, state)
            
            # Extract clean response content from agent response
            if isinstance(response, dict) and 'response' in response:
                clean_response = response['response']
            else:
                clean_response = str(response)
            
            # Add minimal agent attribution for transparency
            agent_names = {
                "scholar": "Islamic Scholar",
                "prayer": "Prayer Assistant", 
                "verse": "Verse Finder",
                "dua": "Dua Helper"
            }
            
            # For structured responses (like duas), show clean content with minimal header
            if agent_type == "dua" and clean_response.startswith("##"):
                return f"**[{agent_names[agent_type]}]**\n\n{clean_response}"
            else:
                return f"[{agent_names[agent_type]}] {clean_response}"
            
        except Exception as e:
            return f"I apologize, I encountered an error: {str(e)}. Please try again."
