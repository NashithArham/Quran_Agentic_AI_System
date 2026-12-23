"""
Dua service: supplications from the Quran, with text from the Al-Quran Cloud API.

An earlier version searched the Quran for a keyword and presented the first match as a
dua. That returned verses that only mention the word, such as 2:177 for "travel". This
version uses a fixed list of verses that are supplications, and says so when it has none.
"""

from typing import Any, Dict

import requests

# Topic -> (chapter, verse, when it fits). Each verse contains the words of a supplication.
QURANIC_DUAS = {
    "travel": (43, 13, "when setting out on a journey"),
    "exam": (20, 114, "when learning or before an exam"),
    "knowledge": (20, 114, "when learning"),
    "forgiveness": (7, 23, "when asking for forgiveness"),
    "patience": (7, 126, "when you need patience"),
    "health": (21, 83, "in illness or hardship"),
    "anxiety": (21, 87, "in distress"),
    "sadness": (21, 87, "in distress"),
    "guidance": (3, 8, "when asking for guidance"),
    "marriage": (25, 74, "for your family"),
    "children": (25, 74, "for your family"),
    "gratitude": (27, 19, "to express gratitude"),
    "protection": (23, 97, "when asking for protection"),
    "success": (2, 201, "when asking for good in this life and the next"),
    "wealth": (2, 201, "when asking for good in this life and the next"),
    "job": (28, 24, "when you are in need, for example of work"),
}


class DuaService:
    """Looks up a supplication for a topic."""
    
    def __init__(self):
        self.quran_base_url = "http://api.alquran.cloud/v1"
        self.timeout = 10
    
    def get_dua_by_category(self, category: str) -> Dict[str, Any]:
        """Return a supplication for a topic, or success=False if there is none."""
        if category not in QURANIC_DUAS:
            return {'success': False, 'error': f'No supplication for "{category}" yet'}
        surah, ayah, situation = QURANIC_DUAS[category]
        return self._get_complete_verse_data(surah, ayah, situation, category)
    
    def _get_complete_verse_data(self, surah: int, ayah: int, situation: str, category: str) -> Dict[str, Any]:
        """Get complete verse data from Quran API for any found verse."""
        try:
            # Get Arabic verse
            arabic_url = f"{self.quran_base_url}/ayah/{surah}:{ayah}"
            arabic_response = requests.get(arabic_url, timeout=self.timeout)
            arabic_response.raise_for_status()
            arabic_data = arabic_response.json()
            
            # Get English translation
            translation_url = f"{self.quran_base_url}/ayah/{surah}:{ayah}/en.sahih"
            translation_response = requests.get(translation_url, timeout=self.timeout)
            translation_response.raise_for_status()
            translation_data = translation_response.json()
            
            if arabic_data.get('code') == 200 and translation_data.get('code') == 200:
                arabic_ayah = arabic_data['data']
                translated_ayah = translation_data['data']
                
                return {
                    'success': True,
                    'category': category,
                    'situation': situation,
                    'arabic': arabic_ayah['text'],
                    'translation': translated_ayah['text'],
                    'source': f"Quran {surah}:{ayah}",
                    'surah_name': arabic_ayah['surah']['englishName'],
                    'reference': f"{surah}:{ayah}",
                    'type': 'quranic_verse'
                }
            else:
                return {
                    'success': False,
                    'error': f'Failed to retrieve verse {surah}:{ayah} from Quran API'
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'Quran API request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Error retrieving verse from Quran: {str(e)}'
            }
