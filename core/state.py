"""
State Management for Month 1 Quran App
Simple state structure for beginner implementation
"""
from typing import Annotated, List, Dict, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class QuranAppState(TypedDict):
    """Simple state for Month 1 implementation"""
    messages: Annotated[List[BaseMessage], add_messages]
    user_id: Optional[str]
    current_agent: Optional[str]
    
    # Prayer tracking (Month 1 feature)
    daily_prayers: Dict[str, bool]  # {"fajr": True, "dhuhr": False, ...}
    prayer_streak: int
    
    # Basic user preferences
    user_location: Optional[str]
    preferred_language: str
    
    # Session context
    last_verse_reference: Optional[str]
    last_topic: Optional[str]

# Prayer names for tracking
PRAYER_NAMES = ["fajr", "dhuhr", "asr", "maghrib", "isha"]

def initialize_daily_prayers() -> Dict[str, bool]:
    """Initialize daily prayer tracking"""
    return {prayer: False for prayer in PRAYER_NAMES}

def get_prayer_progress(prayers: Dict[str, bool]) -> str:
    """Get prayer completion progress"""
    completed = sum(prayers.values())
    total = len(prayers)
    return f"{completed}/{total} prayers completed today"

