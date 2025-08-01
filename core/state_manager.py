"""
State Management for Quran App Multi-Agent System
Handles shared state between agents
"""

from typing import Annotated, List, Dict, Any, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from datetime import datetime

class AppState(TypedDict):
    """Shared state for all agents in the Quran app."""
    messages: Annotated[List[BaseMessage], add_messages]
    user_id: str
    session_id: str
    
    # User preferences and context
    location: Optional[str]
    timezone: Optional[str]
    preferred_language: str
    
    # Prayer tracking
    daily_prayers: Dict[str, bool]  # {"fajr": True, "dhuhr": False, ...}
    prayer_streak: int
    
    # Islamic knowledge context
    current_verse: Optional[Dict[str, Any]]
    current_hadith: Optional[Dict[str, Any]]
    
    # Agent routing
    current_agent: Optional[str]
    agent_context: Dict[str, Any]
    
    # Features
    last_prayer_check: Optional[datetime]
    duas_requested: List[str]
    quran_searches: List[str]

class StateManager:
    """Manages application state and user sessions."""
    
    def __init__(self):
        self.sessions: Dict[str, AppState] = {}
    
    def get_or_create_session(self, user_id: str = "default_user") -> AppState:
        """Get existing session or create new one."""
        session_id = f"{user_id}_{datetime.now().strftime('%Y%m%d')}"
        
        if session_id not in self.sessions:
            self.sessions[session_id] = AppState(
                messages=[],
                user_id=user_id,
                session_id=session_id,
                location=None,
                timezone="UTC",
                preferred_language="english",
                daily_prayers={
                    "fajr": False,
                    "dhuhr": False, 
                    "asr": False,
                    "maghrib": False,
                    "isha": False
                },
                prayer_streak=0,
                current_verse=None,
                current_hadith=None,
                current_agent=None,
                agent_context={},
                last_prayer_check=None,
                duas_requested=[],
                quran_searches=[]
            )
        
        return self.sessions[session_id]
    
    def update_prayer_status(self, session_id: str, prayer: str, completed: bool = True):
        """Update prayer completion status."""
        if session_id in self.sessions:
            self.sessions[session_id]["daily_prayers"][prayer.lower()] = completed
    
    def get_prayer_progress(self, session_id: str) -> Dict[str, Any]:
        """Get current prayer progress."""
        if session_id not in self.sessions:
            return {"completed": 0, "total": 5, "prayers": {}}
        
        prayers = self.sessions[session_id]["daily_prayers"]
        completed = sum(prayers.values())
        
        return {
            "completed": completed,
            "total": 5,
            "prayers": prayers,
            "percentage": (completed / 5) * 100
        }
