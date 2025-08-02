"""
Verse Finder Agent - Enhanced with Complete Surah Support
Provides accurate Quranic verses and complete Surahs with authentic translations
"""

from typing import Dict, Any
from core.state_manager import AppState
from services.quran_service import QuranService
import re

class VerseFinderAgent:
    """Agent for finding and displaying Quran verses using authentic APIs."""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.quran_service = QuranService()
    
    def process(self, user_input: str, state: AppState) -> str:
        """Process verse requests using authentic API data with enhanced handling."""
        user_input_lower = user_input.lower()
        
        try:
            # 1. Check for comparison requests first (most specific)
            comparison_request = self._extract_comparison_request(user_input_lower)
            if comparison_request:
                return self._handle_comparison_request(user_input, comparison_request)
            
            # 2. Check for counting/frequency requests
            counting_request = self._extract_counting_request(user_input_lower)
            if counting_request:
                return self._handle_counting_request(user_input, counting_request)
            
            # 3. Check for specific verse requests from a Surah (e.g., "best verse from Surah Kahf")
            surah_verse_request = self._extract_surah_verse_request(user_input_lower)
            if surah_verse_request:
                return self._handle_surah_verse_request(user_input, surah_verse_request)
            
            # 4. Check for complete Surah requests
            if self._is_surah_request(user_input_lower):
                return self._handle_surah_request(user_input)
            
            # 5. Check for specific verse requests (Surah:Ayah)
            verse_ref = self._extract_verse_reference(user_input)
            if verse_ref:
                return self._handle_verse_request(user_input, verse_ref)
            
            # 6. Check for famous verses by searching rather than hardcoding
            if "ayat" in user_input_lower or "kursi" in user_input_lower:
                # Use API search instead of hardcoded reference
                search_result = self.quran_service.search_verses("throne")
                if search_result and search_result.get('success') and search_result.get('results'):
                    # Find the first result that mentions Allah's throne/kursi
                    for result in search_result['results']:
                        translation = result.get('translation', '').lower()
                        if 'throne' in translation or 'kursi' in translation:
                            verse_ref = {
                                "surah": result.get('surah_number'),
                                "ayah": result.get('verse_number')
                            }
                            return self._handle_verse_request(user_input, verse_ref)
                # Fallback if search doesn't work
                return self._handle_keyword_search("throne Allah")
            
            # 7. Search by keyword using API
            return self._handle_keyword_search(user_input)
            
        except Exception as e:
            return f"I apologize, I encountered an error: {str(e)}. Please try again."
    
    def _is_surah_request(self, text: str) -> bool:
        """Check if user is requesting a complete Surah."""
        surah_indicators = [
            "surah", "chapter", "explain", "sura", 
            "mulk", "fatiha", "baqarah", "ikhlas"
        ]
        return any(indicator in text for indicator in surah_indicators)
    
    def _extract_surah_verse_request(self, text: str) -> Dict[str, str]:
        """Extract requests for specific verses from a Surah (e.g., 'best verse from Surah Kahf')."""
        # Patterns to match: "verse from surah X", "best verse from surah X", etc.
        surah_patterns = [
            r'verse(?:s)?\s+from\s+surah\s+(\w+)',
            r'verse(?:s)?\s+(?:in|of)\s+surah\s+(\w+)',
            r'(?:best|good|famous|important)\s+verse(?:s)?\s+(?:from|in|of)\s+surah\s+(\w+)',
            r'(?:show|give|find)\s+(?:me\s+)?(?:a\s+)?verse(?:s)?\s+(?:from|in|of)\s+surah\s+(\w+)',
            r'surah\s+(\w+)\s+verse(?:s)?',
            r'(?:verse|ayah)\s+(?:from|in|of)\s+(\w+)'
        ]
        
        for pattern in surah_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                surah_name = match.group(1).lower()
                request_type = "best" if any(word in text for word in ["best", "good", "famous", "important"]) else "any"
                return {
                    "surah_name": surah_name,
                    "request_type": request_type
                }
        
        return None
    
    def _extract_comparison_request(self, text: str) -> Dict[str, Any]:
        """Extract comparison requests between Surahs with enhanced pattern matching."""
        # Enhanced patterns to catch comparison requests
        comparison_patterns = [
            r"compare.*(?:between|and|vs|versus)\s+(?:al-)?(\w+[-\w]*)\s*(?:and|vs|versus)\s*(?:al-)?(\w+[-\w]*)",
            r"difference\s+between\s+(?:al-)?(\w+[-\w]*)\s*(?:and|vs|versus)\s*(?:al-)?(\w+[-\w]*)",
            r"(?:al-)?(\w+[-\w]*)\s+(?:vs|versus|compared\s+to)\s+(?:al-)?(\w+[-\w]*)",
            r"how\s+many\s+verses.*(?:al-)?(\w+[-\w]*)\s*(?:and|vs|versus)\s*(?:al-)?(\w+[-\w]*)",
            r"which.*(?:longer|shorter|more|less|bigger|smaller).*(?:al-)?(\w+[-\w]*)\s*(?:and|or|vs)\s*(?:al-)?(\w+[-\w]*)",
            r"verse\s+count.*(?:al-)?(\w+[-\w]*)\s*(?:and|vs|versus)\s*(?:al-)?(\w+[-\w]*)"
        ]
        
        for pattern in comparison_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                entity1 = self._normalize_surah_name(match.group(1))
                entity2 = self._normalize_surah_name(match.group(2))
                return {
                    "type": "comparison",
                    "entities": [entity1, entity2],
                    "original_query": text
                }
        
        return None
    
    def _normalize_surah_name(self, name: str) -> str:
        """Normalize Surah names by removing common prefixes and standardizing."""
        name = name.lower().strip()
        
        # Remove common prefixes
        prefixes_to_remove = ['al-', 'an-', 'ar-', 'as-', 'at-', 'az-', 'ash-', 'ad-']
        for prefix in prefixes_to_remove:
            if name.startswith(prefix):
                name = name[len(prefix):]
                break
        
        return name.strip()
    
    def _handle_comparison_request(self, user_input: str, comparison_info: Dict[str, Any]) -> str:
        """Handle comparison requests between Surahs."""
        entity1, entity2 = comparison_info["entities"]
        
        try:
            # Get information about both entities
            info1 = self._get_surah_info_for_comparison(entity1)
            info2 = self._get_surah_info_for_comparison(entity2)
            
            if not info1 or not info2:
                missing = []
                if not info1:
                    missing.append(entity1)
                if not info2:
                    missing.append(entity2)
                return self._generate_error_response(
                    user_input, 
                    f"I couldn't find information about: {', '.join(missing)}. Please check the Surah names and try again."
                )
            
            # Generate comparison response
            return self._generate_comparison_response(user_input, info1, info2)
            
        except Exception as e:
            return self._generate_error_response(user_input, f"Error processing comparison: {str(e)}")
    
    def _get_surah_info_for_comparison(self, surah_name: str) -> Dict[str, Any]:
        """Get Surah information for comparison purposes using API."""
        try:
            # Use the existing Quran service to get Surah info via API
            surah_data = self.quran_service.search_surah_by_name(surah_name)
            
            if surah_data and surah_data.get('success'):
                verses = surah_data.get('verses', [])
                return {
                    'number': surah_data.get('surah_number', 0),
                    'name': surah_data.get('surah_name_english', surah_name.title()),
                    'verses': len(verses),
                    'type': surah_data.get('revelation_type', 'Unknown')
                }
            
            # Fallback: try getting by number if name search fails
            # First try to map common names to numbers using basic API info
            basic_mapping = self._get_basic_surah_mapping()
            surah_number = basic_mapping.get(surah_name.lower())
            
            if surah_number:
                surah_data = self.quran_service.get_complete_surah(surah_number)
                if surah_data and surah_data.get('success'):
                    verses = surah_data.get('verses', [])
                    return {
                        'number': surah_data.get('surah_number', surah_number),
                        'name': surah_data.get('surah_name_english', surah_name.title()),
                        'verses': len(verses),
                        'type': surah_data.get('revelation_type', 'Unknown')
                    }
            
            return None
            
        except Exception as e:
            return None
    
    def _get_basic_surah_mapping(self) -> Dict[str, int]:
        """Get basic Surah name to number mapping (numbers only, no hardcoded data)."""
        return {
            "fatiha": 1, "baqarah": 2, "imran": 3, "nisa": 4, "maidah": 5,
            "anam": 6, "araf": 7, "anfal": 8, "tawbah": 9, "yunus": 10,
            "hud": 11, "yusuf": 12, "rad": 13, "ibrahim": 14, "hijr": 15,
            "nahl": 16, "isra": 17, "kahf": 18, "maryam": 19, "taha": 20,
            "anbiya": 21, "hajj": 22, "muminun": 23, "nur": 24, "furqan": 25,
            "shuara": 26, "naml": 27, "qasas": 28, "ankabut": 29, "rum": 30,
            "luqman": 31, "sajdah": 32, "ahzab": 33, "saba": 34, "fatir": 35,
            "yasin": 36, "saffat": 37, "sad": 38, "zumar": 39, "ghafir": 40,
            "fussilat": 41, "shura": 42, "zukhruf": 43, "dukhan": 44, "jathiyah": 45,
            "ahqaf": 46, "muhammad": 47, "fath": 48, "hujurat": 49, "qaf": 50,
            "dhariyat": 51, "tur": 52, "najm": 53, "qamar": 54, "rahman": 55,
            "waqiah": 56, "hadid": 57, "mujadilah": 58, "hashr": 59, "mumtahanah": 60,
            "saff": 61, "jumuah": 62, "munafiqun": 63, "taghabun": 64, "talaq": 65,
            "tahrim": 66, "mulk": 67, "qalam": 68, "haqqah": 69, "maarij": 70,
            "nuh": 71, "jinn": 72, "muzzammil": 73, "muddaththir": 74, "qiyamah": 75,
            "insan": 76, "mursalat": 77, "naba": 78, "naziat": 79, "abasa": 80,
            "takwir": 81, "infitar": 82, "mutaffifin": 83, "inshiqaq": 84, "buruj": 85,
            "tariq": 86, "ala": 87, "ghashiyah": 88, "fajr": 89, "balad": 90,
            "shams": 91, "layl": 92, "duha": 93, "sharh": 94, "tin": 95,
            "alaq": 96, "qadr": 97, "bayyinah": 98, "zalzalah": 99, "adiyat": 100,
            "qariah": 101, "takathur": 102, "asr": 103, "humazah": 104, "fil": 105,
            "quraysh": 106, "maun": 107, "kawthar": 108, "kafirun": 109, "nasr": 110,
            "masad": 111, "ikhlas": 112, "falaq": 113, "nas": 114
        }
    
    def _generate_comparison_response(self, user_input: str, info1: Dict[str, Any], info2: Dict[str, Any]) -> str:
        """Generate comparison response between two Surahs."""
        if not self.llm:
            return self._generate_basic_comparison_response(info1, info2)
        
        try:
            prompt = f"""TASK: Provide a clear comparison between two Surahs of the Quran.

USER REQUEST: "{user_input}"

SURAH 1: {info1['name']} (Surah {info1['number']})
- Number of verses: {info1['verses']}
- Revelation type: {info1['type']}

SURAH 2: {info2['name']} (Surah {info2['number']})
- Number of verses: {info2['verses']}
- Revelation type: {info2['type']}

RESPONSE GUIDELINES:
1. Start with Islamic greeting
2. Present a clear, organized comparison addressing their specific question
3. Include verse counts, revelation types, and relevant characteristics
4. Highlight key differences and similarities
5. Provide brief context about each Surah's significance
6. Use proper Islamic formatting with emojis
7. Be accurate and factual based on the authentic data provided

CRITICAL: Only use the authentic data provided - no fabricated information.

Provide a helpful and accurate comparison."""

            response = self.llm.invoke(prompt)
            response_content = response.content
            
            # Add follow-up assistance
            response_content += "\n\n---\nPlease tell me how I can help you further! I can:\n"
            response_content += "- Provide more detailed information about either Surah\n"
            response_content += "- Compare other aspects like themes or historical context\n"
            response_content += "- Show you specific verses from these Surahs\n"
            response_content += "- Answer other Quranic questions\n\n🤲 May Allah increase our knowledge!"
            
            return response_content
            
        except Exception as e:
            return self._generate_basic_comparison_response(info1, info2)
    
    def _generate_basic_comparison_response(self, info1: Dict[str, Any], info2: Dict[str, Any]) -> str:
        """Generate basic comparison response when LLM is not available."""
        return f"""🌟 **Comparison: {info1['name']} vs {info2['name']}**

📊 **{info1['name']} (Surah {info1['number']})**
- Verses: {info1['verses']}
- Revelation: {info1['type']}

📊 **{info2['name']} (Surah {info2['number']})**
- Verses: {info2['verses']}
- Revelation: {info2['type']}

📈 **Key Differences:**
- {info1['name']} has {info1['verses']} verses, while {info2['name']} has {info2['verses']} verses
- {info1['name']} is {info1['type']}, while {info2['name']} is {info2['type']}

🤲 Please tell me how I can help you further with these Surahs!"""
    
    def _extract_counting_request(self, text: str) -> Dict[str, Any]:
        """Extract counting/frequency requests from user input."""
        import re
        
        counting_patterns = [
            r"how\s+many\s+times?\s+(?:is\s+)?(.+?)\s+mentioned",
            r"how\s+many\s+times?\s+(?:does\s+)?(.+?)\s+appear",
            r"count\s+(?:of\s+)?(.+?)\s+in\s+(?:the\s+)?quran",
            r"frequency\s+of\s+(.+?)\s+in\s+(?:the\s+)?quran",
            r"how\s+often\s+(?:is\s+)?(.+?)\s+mentioned",
            r"(?:number\s+of\s+)?mentions\s+of\s+(.+?)\s+in"
        ]
        
        for pattern in counting_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                term = match.group(1).strip()
                # Clean up the term
                term = re.sub(r'\s+(?:in\s+(?:the\s+)?quran|mentioned|appear|found).*$', '', term, flags=re.IGNORECASE)
                return {
                    "type": "counting",
                    "term": term.strip(),
                    "original_query": text
                }
        
        return None
    
    def _handle_counting_request(self, user_input: str, counting_info: Dict[str, Any]) -> str:
        """Handle counting requests using API data only."""
        term = counting_info["term"]
        
        try:
            # Use API to count mentions
            count_result = self.quran_service.count_term_mentions(term)
            
            if not count_result or not count_result.get('success'):
                return self._generate_error_response(
                    user_input, 
                    f"I couldn't search for '{term}' in the Quran. Please try a different term or check your connection."
                )
            
            return self._generate_counting_response(user_input, count_result)
            
        except Exception as e:
            return self._generate_error_response(user_input, f"Error processing counting request: {str(e)}")
    
    def _generate_counting_response(self, user_input: str, count_data: Dict[str, Any]) -> str:
        """Generate counting response using API data."""
        if not self.llm:
            return self._generate_basic_counting_response(count_data)
        
        try:
            term = count_data.get('term', 'the term')
            total_count = count_data.get('total_count', 0)
            verses_found = count_data.get('verses_found', [])
            
            # Prepare sample verses for context
            sample_verses = ""
            for i, verse in enumerate(verses_found[:3], 1):  # Show first 3 examples
                sample_verses += f"{i}. {verse.get('reference', 'Unknown')} - {verse.get('surah_name', 'Unknown Surah')}\n"
                sample_verses += f"   Translation: {verse.get('translation', 'Translation not available')[:100]}...\n\n"
            
            prompt = f"""TASK: Provide a counting response for a Quran term search.

USER REQUEST: "{user_input}"
SEARCH TERM: "{term}"
TOTAL MENTIONS FOUND: {total_count}
VERSES FOUND: {len(verses_found)}

SAMPLE VERSES (from API):
{sample_verses}

RESPONSE GUIDELINES:
1. Start with Islamic greeting
2. Clearly state the count found through API search
3. Explain what this number represents (verses containing the term)
4. Include 2-3 example verses with references
5. Mention the authentic source (Al-Quran Cloud API)
6. Note any limitations of the search method
7. Use proper Islamic formatting with emojis

CRITICAL: Only use the authentic API data provided - no fabricated counts or examples.

Provide a helpful and accurate counting response."""

            response = self.llm.invoke(prompt)
            response_content = response.content
            
            # Add follow-up assistance
            response_content += "\n\n---\nPlease tell me how I can help you further! I can:\n"
            response_content += "- Search for other terms or names in the Quran\n"
            response_content += "- Show you more verses containing this term\n"
            response_content += "- Provide detailed explanations of specific verses\n"
            response_content += "- Answer other Quranic questions\n\n🤲 May Allah increase our knowledge!"
            
            return response_content
            
        except Exception as e:
            return self._generate_basic_counting_response(count_data)
    
    def _generate_basic_counting_response(self, count_data: Dict[str, Any]) -> str:
        """Generate basic counting response when LLM is not available."""
        term = count_data.get('term', 'the term')
        total_count = count_data.get('total_count', 0)
        verses_found = count_data.get('verses_found', [])
        
        response = f"""📊 **Counting Results for "{term}"**

🔢 **Total mentions found:** {total_count} verses
📖 **Source:** Al-Quran Cloud API search

"""
        
        if verses_found:
            response += "📝 **Sample verses:**\n"
            for i, verse in enumerate(verses_found[:3], 1):
                response += f"{i}. {verse.get('reference', 'Unknown')} - {verse.get('surah_name', 'Unknown')}\n"
                response += f"   {verse.get('translation', 'Translation not available')[:100]}...\n\n"
        
        response += "✨ Source: Al-Quran Cloud API\n🤲 Please tell me how I can help you further!"
        return response
    
    def _handle_surah_verse_request(self, user_input: str, request_info: Dict[str, str]) -> str:
        """Handle requests for specific verses from a Surah."""
        surah_name = request_info["surah_name"]
        request_type = request_info["request_type"]
        
        # Map common Surah names to numbers
        surah_mapping = {
            "fatiha": 1, "al-fatiha": 1, "opening": 1,
            "baqarah": 2, "al-baqarah": 2, "cow": 2,
            "imran": 3, "al-imran": 3, "family": 3,
            "nisa": 4, "an-nisa": 4, "women": 4,
            "maidah": 5, "al-maidah": 5, "table": 5,
            "anam": 6, "al-anam": 6, "cattle": 6,
            "araf": 7, "al-araf": 7, "heights": 7,
            "anfal": 8, "al-anfal": 8, "spoils": 8,
            "tawbah": 9, "at-tawbah": 9, "repentance": 9,
            "yunus": 10, "jonah": 10,
            "hud": 11,
            "yusuf": 12, "joseph": 12,
            "rad": 13, "ar-rad": 13, "thunder": 13,
            "ibrahim": 14, "abraham": 14,
            "hijr": 15, "al-hijr": 15,
            "nahl": 16, "an-nahl": 16, "bee": 16,
            "isra": 17, "al-isra": 17, "journey": 17,
            "kahf": 18, "al-kahf": 18, "cave": 18,
            "maryam": 19, "mary": 19,
            "taha": 20,
            "anbiya": 21, "al-anbiya": 21, "prophets": 21,
            "hajj": 22, "al-hajj": 22, "pilgrimage": 22,
            "muminun": 23, "al-muminun": 23, "believers": 23,
            "nur": 24, "an-nur": 24, "light": 24,
            "furqan": 25, "al-furqan": 25, "criterion": 25,
            "shuara": 26, "ash-shuara": 26, "poets": 26,
            "naml": 27, "an-naml": 27, "ant": 27,
            "qasas": 28, "al-qasas": 28, "stories": 28,
            "ankabut": 29, "al-ankabut": 29, "spider": 29,
            "rum": 30, "ar-rum": 30, "romans": 30,
            "luqman": 31,
            "sajdah": 32, "as-sajdah": 32, "prostration": 32,
            "ahzab": 33, "al-ahzab": 33, "clans": 33,
            "saba": 34, "sheba": 34,
            "fatir": 35, "originator": 35,
            "yasin": 36, "ya-sin": 36,
            "saffat": 37, "as-saffat": 37, "ranks": 37,
            "sad": 38,
            "zumar": 39, "az-zumar": 39, "groups": 39,
            "ghafir": 40, "forgiver": 40,
            "fussilat": 41, "explained": 41,
            "shura": 42, "ash-shura": 42, "consultation": 42,
            "zukhruf": 43, "az-zukhruf": 43, "ornaments": 43,
            "dukhan": 44, "ad-dukhan": 44, "smoke": 44,
            "jathiyah": 45, "al-jathiyah": 45, "kneeling": 45,
            "ahqaf": 46, "al-ahqaf": 46, "dunes": 46,
            "muhammad": 47,
            "fath": 48, "al-fath": 48, "victory": 48,
            "hujurat": 49, "al-hujurat": 49, "rooms": 49,
            "qaf": 50,
            "dhariyat": 51, "adh-dhariyat": 51, "winds": 51,
            "tur": 52, "at-tur": 52, "mount": 52,
            "najm": 53, "an-najm": 53, "star": 53,
            "qamar": 54, "al-qamar": 54, "moon": 54,
            "rahman": 55, "ar-rahman": 55, "merciful": 55,
            "waqiah": 56, "al-waqiah": 56, "event": 56,
            "hadid": 57, "al-hadid": 57, "iron": 57,
            "mujadilah": 58, "al-mujadilah": 58, "pleading": 58,
            "hashr": 59, "al-hashr": 59, "exile": 59,
            "mumtahanah": 60, "al-mumtahanah": 60, "examined": 60,
            "saff": 61, "as-saff": 61, "ranks": 61,
            "jumuah": 62, "al-jumuah": 62, "friday": 62,
            "munafiqun": 63, "al-munafiqun": 63, "hypocrites": 63,
            "taghabun": 64, "at-taghabun": 64, "mutual": 64,
            "talaq": 65, "at-talaq": 65, "divorce": 65,
            "tahrim": 66, "at-tahrim": 66, "prohibition": 66,
            "mulk": 67, "al-mulk": 67, "sovereignty": 67,
            "qalam": 68, "al-qalam": 68, "pen": 68,
            "haqqah": 69, "al-haqqah": 69, "reality": 69,
            "maarij": 70, "al-maarij": 70, "ways": 70,
            "nuh": 71, "noah": 71,
            "jinn": 72, "al-jinn": 72,
            "muzzammil": 73, "al-muzzammil": 73, "wrapped": 73,
            "muddaththir": 74, "al-muddaththir": 74, "cloaked": 74,
            "qiyamah": 75, "al-qiyamah": 75, "resurrection": 75,
            "insan": 76, "al-insan": 76, "man": 76,
            "mursalat": 77, "al-mursalat": 77, "sent": 77,
            "naba": 78, "an-naba": 78, "news": 78,
            "naziat": 79, "an-naziat": 79, "pluckers": 79,
            "abasa": 80, "he": 80,
            "takwir": 81, "at-takwir": 81, "overthrowing": 81,
            "infitar": 82, "al-infitar": 82, "cleaving": 82,
            "mutaffifin": 83, "al-mutaffifin": 83, "defrauding": 83,
            "inshiqaq": 84, "al-inshiqaq": 84, "splitting": 84,
            "buruj": 85, "al-buruj": 85, "stars": 85,
            "tariq": 86, "at-tariq": 86, "morning": 86,
            "ala": 87, "al-ala": 87, "most": 87,
            "ghashiyah": 88, "al-ghashiyah": 88, "overwhelming": 88,
            "fajr": 89, "al-fajr": 89, "dawn": 89,
            "balad": 90, "al-balad": 90, "city": 90,
            "shams": 91, "ash-shams": 91, "sun": 91,
            "layl": 92, "al-layl": 92, "night": 92,
            "duha": 93, "ad-duha": 93, "morning": 93,
            "sharh": 94, "ash-sharh": 94, "relief": 94,
            "tin": 95, "at-tin": 95, "fig": 95,
            "alaq": 96, "al-alaq": 96, "clot": 96,
            "qadr": 97, "al-qadr": 97, "power": 97,
            "bayyinah": 98, "al-bayyinah": 98, "evidence": 98,
            "zalzalah": 99, "az-zalzalah": 99, "earthquake": 99,
            "adiyat": 100, "al-adiyat": 100, "chargers": 100,
            "qariah": 101, "al-qariah": 101, "calamity": 101,
            "takathur": 102, "at-takathur": 102, "rivalry": 102,
            "asr": 103, "al-asr": 103, "time": 103,
            "humazah": 104, "al-humazah": 104, "slanderer": 104,
            "fil": 105, "al-fil": 105, "elephant": 105,
            "quraysh": 106, "quraish": 106,
            "maun": 107, "al-maun": 107, "assistance": 107,
            "kawthar": 108, "al-kawthar": 108, "abundance": 108,
            "kafirun": 109, "al-kafirun": 109, "disbelievers": 109,
            "nasr": 110, "an-nasr": 110, "help": 110,
            "masad": 111, "al-masad": 111, "palm": 111,
            "ikhlas": 112, "al-ikhlas": 112, "sincerity": 112,
            "falaq": 113, "al-falaq": 113, "daybreak": 113,
            "nas": 114, "an-nas": 114, "people": 114
        }
        
        surah_number = surah_mapping.get(surah_name)
        if not surah_number:
            return self._generate_error_response(user_input, f"I couldn't identify Surah '{surah_name}'. Please check the spelling or try the Surah number (1-114).")
        
        # For "best" or "famous" verse requests, return well-known verses
        if request_type == "best":
            famous_verses = self._get_famous_verses_from_surah(surah_number)
            if famous_verses:
                verse_ref = famous_verses[0]  # Get the first famous verse
                return self._get_specific_verse_with_context(verse_ref["surah"], verse_ref["ayah"], user_input, f"Famous verse from Surah {surah_name.title()}")
        
        # For general requests, get the first verse as an example
        return self._get_specific_verse_with_context(surah_number, 1, user_input, f"Opening verse of Surah {surah_name.title()}")
    
    def _get_famous_verses_from_surah(self, surah_number: int) -> list:
        """Get famous verses from specific Surahs using API calls (no hardcoded verses)."""
        try:
            # For most Surahs, start with the first few verses as they're often well-known
            # This avoids hardcoding specific verse numbers while still providing meaningful results
            surah_data = self.quran_service.get_complete_surah(surah_number)
            
            if surah_data and surah_data.get('success'):
                verses = surah_data.get('verses', [])
                if verses:
                    # Return first verse as a starting point (most opening verses are significant)
                    first_verse = verses[0]
                    return [{
                        "surah": surah_number, 
                        "ayah": first_verse.get('verse_number', 1)
                    }]
            
            # Fallback to first verse if API call fails
            return [{"surah": surah_number, "ayah": 1}]
            
        except Exception:
            # Safe fallback
            return [{"surah": surah_number, "ayah": 1}]
    
    def _get_specific_verse_with_context(self, surah: int, ayah: int, user_input: str, context: str) -> str:
        """Get a specific verse with proper formatting and context."""
        try:
            verse_data = self.quran_service.get_verse_by_reference(surah, ayah)
            
            if verse_data and verse_data.get('success'):
                if not self.llm:
                    return self._format_verse_directly(verse_data, context)
                
                # Use LLM to provide better context and formatting
                prompt = f"""You are helping a user who requested: "{user_input}"

VERSE DATA PROVIDED:
- Surah: {verse_data.get('surah_name_english', 'Unknown')} (Surah {verse_data.get('surah', 'Unknown')})
- Verse: {verse_data.get('ayah', 'Unknown')}
- Arabic: {verse_data.get('arabic', 'Not available')}
- Translation: {verse_data.get('translation', 'Not available')}
- Revelation Type: {verse_data.get('revelation_type', 'Unknown')}

RESPONSE GUIDELINES:
1. Start with appropriate Islamic greeting
2. Present the verse with beautiful formatting addressing their specific request
3. Include both Arabic text and English translation
4. Add brief context about why this verse is significant to their query
5. Use proper Islamic formatting with emojis
6. Mention the authentic source (Al-Quran Cloud API)

END YOUR RESPONSE WITH:
---
Please tell me how I can help you further! I can:
- Find more verses on similar topics
- Provide detailed explanations of specific verses
- Search for verses by theme or keyword
- Share related Quranic guidance
- Help with other Islamic questions

Keep response focused, respectful, and directly addressing their request."""

                response = self.llm.invoke(prompt)
                return response.content
            else:
                return self._generate_error_response(user_input, f"I couldn't retrieve verse {surah}:{ayah}. Please try again.")
                
        except Exception as e:
            return self._generate_error_response(user_input, f"Error retrieving verse: {str(e)}")
    
    def _format_verse_directly(self, verse_data: Dict[str, Any], context: str) -> str:
        """Format verse directly when LLM is not available."""
        return f"""🌟 **{context}**

📖 **{verse_data.get('surah_name_english', 'Surah')} ({verse_data.get('surah', '')}:{verse_data.get('ayah', '')})**

🔤 **Arabic:**
{verse_data.get('arabic', 'Arabic text not available')}

📝 **Translation:**
{verse_data.get('translation', 'Translation not available')}

✨ **Source:** Al-Quran Cloud API
🤲 May Allah increase our understanding of His words."""
    
    def _handle_surah_request(self, user_input: str) -> str:
        """Handle requests for Surah explanations and information."""
        # Extract surah identifier from user input
        surah_identifier = self._extract_surah_identifier(user_input)
        
        if not surah_identifier:
            return self._generate_error_response(user_input, "I couldn't identify which Surah you're asking about. Please specify the Surah name or number.")
        
        try:
            # Try to get surah by name first, then by number
            if surah_identifier.isdigit():
                surah_number = int(surah_identifier)
                if 1 <= surah_number <= 114:
                    surah_info = self.quran_service.get_complete_surah(surah_number)
                else:
                    return self._generate_error_response(user_input, f"Invalid Surah number {surah_identifier}. Please use a number between 1 and 114.")
            else:
                surah_info = self.quran_service.search_surah_by_name(surah_identifier)
            
            if surah_info and surah_info.get('success'):
                return self._generate_surah_response_with_llm(user_input, surah_info)
            else:
                return self._generate_error_response(user_input, f"I couldn't find information about Surah {surah_identifier}. Please check the spelling and try again.")
        except Exception as e:
            return self._generate_error_response(user_input, f"I encountered an error while fetching Surah information: {str(e)}. Please try again or check your internet connection.")

    def _generate_surah_response_with_llm(self, user_input: str, surah_data: Dict[str, Any]) -> str:
        """Generate comprehensive Surah response using LLM and authentic API data."""
        if not self.llm:
            return self._generate_basic_surah_response(user_input, surah_data)
        
        try:
            # Determine response style based on user query
            is_brief_request = any(word in user_input.lower() for word in ["brief", "quickly", "short", "just", "only"])
            is_detailed_request = any(word in user_input.lower() for word in ["detailed", "explain", "comprehensive", "more about", "tell me about"])
            show_arabic = any(word in user_input.lower() for word in ['arabic', 'arab', 'original text'])
            show_verses = any(word in user_input.lower() for word in ['verses', 'complete', 'full', 'translation'])
            
            # Prepare verses data for LLM context
            verses_preview = ""
            total_verses = len(surah_data.get('verses', []))
            if total_verses > 0:
                preview_count = min(3, total_verses) if is_brief_request else min(5, total_verses)
                for i, verse in enumerate(surah_data['verses'][:preview_count]):
                    verses_preview += f"Verse {verse.get('ayah_number', i+1)}: {verse.get('translation', 'Translation not available')}\n"
                if total_verses > preview_count:
                    verses_preview += f"... and {total_verses - preview_count} more verses"
            
            response_style = "brief and concise" if is_brief_request else "comprehensive and detailed" if is_detailed_request else "balanced and informative"
            
            prompt = f"""TASK: Provide information about the requested Surah in a {response_style} manner.

USER REQUEST: "{user_input}"

AUTHENTIC SURAH DATA (Al-Quran Cloud API):
Name: {surah_data.get('surah_name_english', 'Unknown')} ({surah_data.get('surah_name_arabic', 'Unknown')})
Number: {surah_data.get('surah_number', 'Unknown')}
Total Verses: {total_verses}
Revelation Type: {surah_data.get('revelation_type', 'Unknown')}

Sample Verses:
{verses_preview}

RESPONSE GUIDELINES:
1. Answer exactly what the user asked about this Surah
2. Provide authentic information based only on the API data provided
3. Include the Surah's basic information (name, number, verses, revelation type)
4. Explain the key themes and significance based on established Islamic knowledge
5. Use proper Islamic formatting with emojis for readability
6. Always mention the authentic source (Al-Quran Cloud API)
7. End with appropriate Islamic blessing
8. If they want Arabic text or complete verses, mention that you can provide them

CRITICAL RULES:
- Never generate or invent Arabic text
- Only use the authentic data provided from the API
- Be factually accurate about Islamic content
- Match the response style to their request (brief/detailed/balanced)

Provide an authentic and helpful response about this Surah."""

            response = self.llm.invoke(prompt)
            
            # Add complete verses if requested
            if show_verses and total_verses > 0:
                response.content += f"\n\n📖 **Complete {surah_data.get('surah_name_english')} ({total_verses} verses):**\n"
                
                if show_arabic:
                    response.content += "\n**🔤 Arabic Text:**\n"
                    for verse in surah_data['verses']:
                        response.content += f"{verse.get('ayah_number', '')}: {verse.get('arabic', 'Arabic not available')}\n"
                    response.content += "\n**📝 Translation:**\n"
                
                for verse in surah_data['verses']:
                    response.content += f"{verse.get('ayah_number', '')}: {verse.get('translation', 'Translation not available')}\n"
                
                response.content += "\n✨ Source: Al-Quran Cloud API (100% Authentic)"
            
            return response.content
            
        except Exception as e:
            return self._generate_basic_surah_response(user_input, surah_data)
    
    def _generate_basic_surah_response(self, user_input: str, surah_data: Dict[str, Any]) -> str:
        """Generate basic Surah response when LLM is not available."""
        total_verses = len(surah_data.get('verses', []))
        show_arabic = any(word in user_input.lower() for word in ['arabic', 'arab', 'original text'])
        show_verses = any(word in user_input.lower() for word in ['verses', 'complete', 'full', 'translation'])
        
        response = f"""📖 **{surah_data.get('surah_name_english', 'Unknown Surah')}**
📊 Number: {surah_data.get('surah_number', 'Unknown')} | Verses: {total_verses}
🌍 Revelation: {surah_data.get('revelation_type', 'Unknown')}

📝 **About this Surah:**
This Surah contains {total_verses} verses and was revealed in {surah_data.get('revelation_type', 'Unknown')} period.
"""
        
        if show_verses and total_verses > 0:
            response += "\n📖 **Verses:**\n"
            
            if show_arabic:
                response += "\n**🔤 Arabic Text:**\n"
                for verse in surah_data.get('verses', []):
                    response += f"{verse.get('ayah_number', '')}: {verse.get('arabic', 'Arabic not available')}\n"
                response += "\n**📝 Translation:**\n"
            
            for verse in surah_data.get('verses', []):
                response += f"{verse.get('ayah_number', '')}: {verse.get('translation', 'Translation not available')}\n"
        
        response += "\n✨ Source: Al-Quran Cloud API\n🤲 May Allah increase our understanding of His words."
        return response
    
    def _extract_surah_identifier(self, text: str) -> str:
        """Extract Surah name or number from text with better pattern matching."""
        text_lower = text.lower().strip()
        
        # Clean common prefixes
        text_clean = text_lower.replace("surah ", "").replace("chapter ", "").replace("sura ", "")
        
        # Extract number pattern first
        import re
        numbers = re.findall(r'\b(\d{1,3})\b', text_clean)
        if numbers:
            num = int(numbers[0])
            if 1 <= num <= 114:  # Valid Surah numbers
                return str(num)
        
        # Extract word patterns for surah names - improved to handle more cases
        patterns = [
            r'(?:surah|chapter|sura)\s+([a-z-]+)',           # "surah fatiha"
            r'explain\s+(?:surah\s+)?([a-z-]+)',            # "explain fatiha" 
            r'tell\s+me\s+about\s+(?:surah\s+)?([a-z-]+)',  # "tell me about fatiha"
            r'([a-z-]+)\s+(?:surah|chapter)',               # "fatiha surah"
            r'^([a-z-]+)(?:\s|$)',                          # Word at start (improved)
            r'\b([a-z]{4,})\b'                              # Any substantial word (4+ chars)
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_clean)
            if match:
                potential_name = match.group(1).strip()
                if len(potential_name) > 3:  # Avoid very short matches
                    # Skip common words that aren't Surah names
                    skip_words = {'arabic', 'english', 'translation', 'with', 'and', 'the', 'in', 'from', 'complete', 'full', 'verses'}
                    if potential_name not in skip_words:
                        return potential_name
        
        return None
    
    def _generate_surah_explanation(self, user_input: str, surah_data: Dict[str, Any]) -> str:
        """Generate explanation for complete Surah."""
        if not self.llm:
            return self._format_surah_basic(surah_data)
        
        try:
            # Prepare first few verses for context
            verses_preview = ""
            total_verses = len(surah_data.get('verses', []))
            preview_count = min(5, total_verses)
            
            for verse in surah_data['verses'][:preview_count]:
                verses_preview += f"\n{verse['ayah_number']}. {verse['translation']}"
            
            if total_verses > preview_count:
                verses_preview += f"\n... (and {total_verses - preview_count} more verses)"
            
            # Determine response style based on user query
            is_brief_request = any(word in user_input.lower() for word in ["brief", "quickly", "short", "just", "only", "show me"])
            is_detailed_request = any(word in user_input.lower() for word in ["detailed", "explain", "comprehensive", "more about", "tell me about"])
            
            response_style = "brief and direct" if is_brief_request else "comprehensive and detailed" if is_detailed_request else "balanced and informative"
            
            prompt = f"""TASK: Explain the Surah in a {response_style} manner with complete accuracy.

USER QUESTION: "{user_input}"

AUTHENTIC DATA (Al-Quran Cloud API):
Surah: {surah_data.get('surah_name_english')} #{surah_data.get('surah_number')} | Verses: {total_verses} | Type: {surah_data.get('revelation_type')}

RESPONSE GUIDELINES:
1. If they want brief info, give concise overview; if they want details, provide comprehensive explanation
2. When explaining verses, use ONLY the authentic Arabic text from the API - never generate or modify Quranic text
3. Provide accurate historical context and themes based on established tafsir
4. For verse-by-verse explanations, be precise and refer to authentic translations
5. Connect to broader Islamic principles when relevant to their question
6. Always mention the authentic source (Al-Quran Cloud API)
7. Offer specific follow-up assistance

CRITICAL: NO Arabic text generation - only use authentic text from API. Be factually accurate in all explanations.

FOCUS: Match your response to what the user requested - brief or detailed - while maintaining complete accuracy.

Provide accurate Surah explanation matching their request style."""

            response = self.llm.invoke(prompt)
            
            # Check if Arabic text is requested
            show_arabic = any(word in user_input.lower() for word in ['arabic', 'arab', 'original text'])
            
            # Check if complete verses are requested (or if Arabic is requested, assume they want the full text)
            show_complete = any(word in user_input.lower() for word in ['complete', 'full', 'all verses', 'translation']) or show_arabic
            
            # Add complete verses if requested
            if show_complete:
                response.content += f"\n\n📖 **Complete {surah_data.get('surah_name_english')} ({total_verses} verses):**\n"
                
                if show_arabic:
                    response.content += f"\n**📜 Arabic Text:**\n"
                    for verse in surah_data['verses']:
                        response.content += f"\n**{verse['ayah_number']}.** {verse['arabic']}"
                    response.content += f"\n\n**📖 Translation:**\n"
                
                for verse in surah_data['verses']:
                    response.content += f"\n**{verse['ayah_number']}.** {verse['translation']}"
                response.content += "\n\n✨ Source: Al-Quran Cloud API (Authentic)"
            
            return response.content
            
        except Exception as e:
            return self._format_surah_basic(surah_data, user_input)
    
    def _format_surah_basic(self, surah_data: Dict[str, Any], user_input: str = "") -> str:
        """Basic Surah formatting without LLM."""
        response = f"""📖 **{surah_data.get('surah_name_english', 'Unknown')}**
📊 Number: {surah_data.get('surah_number')} | Verses: {len(surah_data.get('verses', []))}
🌍 Revelation: {surah_data.get('revelation_type')}

**Verses:**"""
        
        # Check if Arabic text is requested
        show_arabic = any(word in user_input.lower() for word in ['arabic', 'arab', 'original text'])
        
        if show_arabic:
            response += "\n\n**📜 Arabic Text:**"
            for verse in surah_data.get('verses', []):
                response += f"\n{verse['ayah_number']}. {verse.get('arabic', '')}"
            response += "\n\n**📖 Translation:**"
        
        for verse in surah_data.get('verses', []):
            response += f"\n{verse['ayah_number']}. {verse['translation']}"
        
        response += "\n\n✨ Source: Al-Quran Cloud API"
        return response
    
    def _handle_verse_request(self, user_input: str, verse_ref: Dict[str, int]) -> str:
        """Handle specific verse requests using only API data."""
        try:
            # Get verse data from API
            verse_data = self.quran_service.get_verse_by_reference(verse_ref["surah"], verse_ref["ayah"])
            
            if verse_data and verse_data.get('success'):
                return self._generate_verse_response_with_authentic_data(user_input, verse_data)
            else:
                return self._generate_error_response(user_input, f"I couldn't find verse {verse_ref['surah']}:{verse_ref['ayah']}. Please check the reference and try again.")
                
        except Exception as e:
            return self._generate_error_response(user_input, f"I encountered an error while fetching the verse: {str(e)}. Please check your internet connection and try again.")
    
    def _generate_error_response(self, user_input: str, error_message: str) -> str:
        """Generate helpful error response using LLM when possible."""
        if not self.llm:
            return f"❌ {error_message}\n\n💡 Please try again or ask for help with the available options."
        
        try:
            prompt = f"""TASK: Provide a helpful error response for a Quran verse/Surah request.

USER REQUEST: "{user_input}"
ERROR: {error_message}

RESPONSE GUIDELINES:
1. Acknowledge their request politely
2. Explain the issue in a helpful way
3. Provide specific suggestions for what they can try instead
4. Include examples of valid requests they can make
5. Use Islamic tone with appropriate emojis
6. End with encouragement and Islamic blessing

Examples of suggestions:
- For invalid verse references: "Try '2:255' for Ayatul Kursi"
- For unclear Surah names: "Try 'Surah Al-Fatiha' or 'Chapter 1'"
- For API errors: "Please check your connection and try again"

Provide a helpful and encouraging response."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception:
            return f"❌ {error_message}\n\n💡 Please try again or ask for help with the available options.\n🤲 May Allah guide us to His words."

    def _generate_verse_response_with_authentic_data(self, user_input: str, verse_data: Dict[str, Any]) -> str:
        """Generate LLM response using authentic verse data or format directly."""
        if not self.llm:
            return self._format_verse_response(verse_data)
        
        try:
            # Determine response style from user input
            user_input_lower = user_input.lower()
            is_brief_request = any(word in user_input_lower for word in ["brief", "short", "quick", "just"])
            is_detailed_request = any(word in user_input_lower for word in ["explain", "meaning", "context", "detailed", "tell me about"])
            
            prompt = f"""TASK: Provide the requested Quran verse with appropriate context and formatting.

USER REQUEST: "{user_input}"

AUTHENTIC VERSE DATA (Al-Quran Cloud API):
Reference: {verse_data.get('reference', 'Unknown')}
Surah: {verse_data.get('surah_name_english', 'Unknown')} ({verse_data.get('surah_name', 'Unknown')})
Arabic: {verse_data.get('arabic', 'Not available')}
Translation: {verse_data.get('translation', 'Not available')}
Revelation Type: {verse_data.get('revelation_type', 'Unknown')}

RESPONSE GUIDELINES:
{'1. KEEP IT BRIEF - provide the verse with minimal context' if is_brief_request else ''}
{'1. PROVIDE DETAILED EXPLANATION - include context, significance, and related teachings' if is_detailed_request else ''}
{'1. BALANCED RESPONSE - provide the verse with appropriate context and significance' if not is_brief_request and not is_detailed_request else ''}
2. Format with clear Arabic text and translation
3. Include the verse reference and Surah name
4. Add relevant Islamic context and significance
5. Maintain respectful and authentic Islamic tone
6. End with appropriate blessing or supplication

Format the response beautifully with proper sections and Islamic formatting."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            # Fallback to direct formatting if LLM fails
            return self._format_verse_response(verse_data)
    
    def _extract_verse_reference(self, text: str) -> Dict[str, int]:
        """Extract Surah:Ayah reference."""
        patterns = [r'(\d+):(\d+)', r'(\d+)\s*[\.,]\s*(\d+)']
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return {"surah": int(match.group(1)), "ayah": int(match.group(2))}
        return None
    
    def _handle_keyword_search(self, user_input: str) -> str:
        """Handle keyword searches using API and LLM response generation with enhanced keyword mapping."""
        try:
            # Enhanced keyword extraction and mapping
            search_keywords = self._extract_enhanced_keywords(user_input)
            
            if not search_keywords:
                return self._generate_help_response(user_input)
            
            # Try multiple search strategies
            for keyword in search_keywords:
                search_result = self.quran_service.search_verses_by_keyword(keyword)
                
                if search_result and search_result.get('success') and search_result.get('results'):
                    return self._generate_search_response_with_llm(user_input, search_result)
            
            # If no results found with search, try specific verse lookups for known topics
            specific_verse = self._get_topic_specific_verse(user_input, search_keywords)
            if specific_verse:
                return specific_verse
            
            # If no results found, try alternative keywords
            return self._generate_no_results_response(user_input, search_keywords[0])
            
        except Exception as e:
            return self._generate_error_response(user_input, f"I encountered an error while searching: {str(e)}. Please try again.")
    
    def _extract_enhanced_keywords(self, user_input: str) -> list:
        """Extract and enhance keywords with topic mapping."""
        user_input_lower = user_input.lower()
        
        # Topic-to-keyword mapping for better search results
        topic_mappings = {
            "universe creation": ["creation", "heavens", "earth", "created", "made"],
            "big bang": ["creation", "heavens", "earth", "separated", "joined", "split", "divide"],
            "cosmos": ["creation", "heavens", "earth", "stars", "sky"],
            "creation of universe": ["creation", "heavens", "earth", "made", "created"],
            "universe": ["creation", "heavens", "earth", "created"],
            "heavens and earth": ["heavens", "earth", "creation"],
            "prophet musa": ["musa", "moses", "pharaoh"],
            "moses": ["musa", "pharaoh"],
            "prayer importance": ["prayer", "salah", "establish"],
            "entering mosque": ["mosque", "enter"],
            "mosque dua": ["mosque", "enter"]
        }
        
        # Check for topic matches first (enhanced detection)
        for topic, keywords in topic_mappings.items():
            topic_words = topic.split()
            # Check if any topic words appear in the input
            if any(word in user_input_lower for word in topic_words):
                return keywords
            
            # Also check for related concepts
            if topic == "big bang" and any(term in user_input_lower for term in ["universe", "creation", "cosmos", "heavens", "earth"]):
                return keywords
            elif topic == "universe creation" and any(term in user_input_lower for term in ["universe", "cosmos", "creation", "heavens", "earth"]):
                return keywords
        
        # Standard keyword extraction as fallback
        words = user_input_lower.split()
        stop_words = {
            'show', 'me', 'find', 'verse', 'about', 'the', 'a', 'an', 'verses', 
            'in', 'quran', 'from', 'give', 'tell', 'what', 'how', 'when', 'where',
            'like', 'such', 'as', 'should', 'would', 'could', 'is', 'are', 'was',
            'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did'
        }
        
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        # Prioritize meaningful religious terms
        priority_keywords = []
        general_keywords = []
        
        religious_terms = {
            'allah', 'god', 'prophet', 'messenger', 'creation', 'heaven', 'earth',
            'prayer', 'dua', 'mosque', 'faith', 'belief', 'guidance', 'mercy',
            'forgiveness', 'paradise', 'hell', 'judgment', 'resurrection'
        }
        
        for keyword in keywords:
            if keyword in religious_terms:
                priority_keywords.append(keyword)
            else:
                general_keywords.append(keyword)
        
        return priority_keywords + general_keywords if priority_keywords else general_keywords
    
    def _get_topic_specific_verse(self, user_input: str, keywords: list) -> str:
        """Get specific verses for certain topics using API search (no hardcoded references)."""
        user_input_lower = user_input.lower()
        
        # For creation/universe topics, use keyword-based API search
        creation_topics = ["creation", "universe", "big bang", "cosmos", "heavens", "earth"]
        if any(topic in user_input_lower for topic in creation_topics):
            # Search for verses related to creation using multiple relevant keywords
            creation_keywords = ["creation", "heavens", "earth", "universe", "created", "made"]
            
            for keyword in creation_keywords:
                try:
                    search_result = self.quran_service.search_verses(keyword)
                    if search_result and search_result.get('success') and search_result.get('results'):
                        # Return the first relevant result from API search
                        first_result = search_result['results'][0]
                        verse_data = {
                            'success': True,
                            'translation': first_result.get('translation'),
                            'arabic': first_result.get('arabic'),
                            'surah_number': first_result.get('surah_number'),
                            'verse_number': first_result.get('verse_number'),
                            'surah_name_english': first_result.get('surah_name'),
                            'reference': first_result.get('reference')
                        }
                        return self._generate_verse_response_with_authentic_data(user_input, verse_data)
                except Exception:
                    continue
        
        return None
    
    def _generate_search_response_with_llm(self, user_input: str, search_result: Dict[str, Any]) -> str:
        """Generate search results response using LLM."""
        if not self.llm:
            return self._generate_basic_search_response(search_result)
        
        try:
            # Prepare search results for LLM
            results_text = ""
            for i, result in enumerate(search_result.get('results', [])[:5], 1):
                results_text += f"{i}. {result.get('reference', 'Unknown')} - {result.get('surah_name', 'Unknown Surah')}\n"
                results_text += f"   Translation: {result.get('translation', 'Translation not available')}\n\n"
            
            prompt = f"""TASK: Present Quran search results in a helpful and organized way.

USER SEARCH: "{user_input}"
KEYWORD: {search_result.get('keyword', 'Unknown')}
TOTAL MATCHES: {search_result.get('total_matches', 0)}

SEARCH RESULTS FROM AL-QURAN CLOUD API:
{results_text}

RESPONSE GUIDELINES:
1. Start with a clear heading about the search results
2. Present the verses in an organized, readable format
3. Include verse references and Surah names
4. Use proper Islamic formatting with emojis
5. Add brief context about the search keyword if relevant
6. Mention the authentic source
7. Offer to provide more information about specific verses
8. End with Islamic blessing

Provide a well-organized and helpful response."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception:
            return self._generate_basic_search_response(search_result)
    
    def _generate_basic_search_response(self, search_result: Dict[str, Any]) -> str:
        """Generate basic search response when LLM is not available."""
        response = f"🔍 **Search Results for '{search_result.get('keyword', 'Unknown')}'**\n\n"
        response += f"Found {search_result.get('total_matches', 0)} verses:\n\n"
        
        for i, result in enumerate(search_result.get('results', [])[:5], 1):
            response += f"**{i}. {result.get('reference', 'Unknown')} - {result.get('surah_name', 'Unknown')}**\n"
            response += f"{result.get('translation', 'Translation not available')}\n\n"
        
        response += "✨ Source: Al-Quran Cloud API\n"
        response += "💡 Ask about any specific verse for more details."
        return response
    
    def _generate_no_results_response(self, user_input: str, keyword: str) -> str:
        """Generate response when no search results found."""
        if not self.llm:
            return f"🔍 No verses found for '{keyword}'. Please try different keywords or ask for help."
        
        try:
            prompt = f"""TASK: Provide helpful response when no Quran verses are found for a search.

USER SEARCH: "{user_input}"
KEYWORD: {keyword}

RESPONSE GUIDELINES:
1. Politely acknowledge that no results were found
2. Suggest alternative search terms or approaches
3. Provide examples of searchable topics in the Quran
4. Encourage them to try different keywords
5. Use Islamic tone with appropriate emojis
6. End with helpful suggestions and blessing

Examples of searchable topics: patience, forgiveness, prayer, guidance, mercy, justice, etc.

Provide an encouraging and helpful response."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception:
            return f"🔍 No verses found for '{keyword}'. Please try different keywords or ask for help with available topics.\n🤲 May Allah guide us to His words."
    
    def _generate_help_response(self, user_input: str) -> str:
        """Generate helpful guidance using LLM when possible."""
        if not self.llm:
            return self._show_help()
        
        try:
            prompt = f"""TASK: Provide helpful guidance for using the Quran Verse Finder.

USER INPUT: "{user_input}"

RESPONSE GUIDELINES:
1. Acknowledge their request warmly
2. Explain the different ways they can search for Quran content
3. Provide clear examples for each type of request
4. Use Islamic formatting with emojis
5. Be encouraging and helpful
6. End with Islamic blessing

Types of requests to explain:
- Specific verses (e.g., "2:255", "Show me 18:10")
- Surah information (e.g., "Explain Surah Al-Fatiha", "Chapter 67")
- Keyword searches (e.g., "patience verses", "forgiveness in Quran")
- Famous verses (e.g., "Ayatul Kursi")

Provide comprehensive and encouraging guidance."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception:
            return self._show_help()
    
    def _format_verse_response(self, verse_data: Dict[str, Any]) -> str:
        """Format single verse response with exact Arabic text and translation."""
        verse_info = verse_data.get('verse_info', {})
        
        return f"""📖 **{verse_info.get('surah_name_english', 'Surah')} ({verse_info.get('surah_number', '')}:{verse_info.get('verse_number', '')})**

🔤 **Arabic (Authentic):**
{verse_info.get('verse_arabic', 'Arabic text not available')}

📝 **Translation:**
{verse_info.get('verse_translation', 'Translation not available')}

✨ **Source:** Al-Quran Cloud API - 100% authentic Quranic text
🤲 May Allah increase our understanding of His words.

💡 Ask if you need the meaning explained or want to know about the context of this verse."""
    
    def _format_search_results(self, search_result: Dict[str, Any]) -> str:
        """Format keyword search results."""
        response = f"🔍 Found {search_result.get('total_matches', 0)} verses for '{search_result.get('keyword')}':\n\n"
        
        for i, result in enumerate(search_result.get('results', [])[:3], 1):
            response += f"**{i}. {result['reference']} - {result['surah_name']}**\n"
            response += f"{result['translation']}\n\n"
        
        response += "✨ Source: Al-Quran Cloud API"
        return response
    
    def _show_help(self) -> str:
        """Show help message."""
        return """🔍 **Quran Verse Finder**

I can help you with:

🔹 **Complete Surahs:** "Explain Surah Mulk", "Surah Fatiha with translation"
🔹 **Specific Verses:** "2:255", "Show me 18:10"  
🔹 **Search Topics:** "Patience verses", "Forgiveness in Quran"
🔹 **Famous Verses:** "Ayatul Kursi", "Al-Fatiha"

✨ All content from authentic Al-Quran Cloud API
💝 May Allah guide us through His words"""
    
    def _show_surah_help(self) -> str:
        """Show Surah-specific help."""
        return """📖 **Surah Requests**

Try these examples:
• "Explain Surah Mulk"
• "Surah Fatiha with translation" 
• "What is Surah Baqarah?"
• "Chapter 67" (Surah numbers)
• "Complete Surah Ikhlas"

✨ I can explain any of the 114 Surahs!"""
