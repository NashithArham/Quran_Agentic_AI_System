"""
Services package for Quran Multi-Agent AI System
API service integrations for external Islamic data sources
"""

from .prayer_service import PrayerTimesService
from .quran_service import QuranService
from .hadith_service import HadithService
from .dua_service import DuaService

__all__ = [
    "PrayerTimesService",
    "QuranService", 
    "HadithService",
    "DuaService"
]
