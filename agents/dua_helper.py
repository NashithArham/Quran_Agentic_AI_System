"""
Dua Helper Agent - Using Authentic Dua Service
Provides authentic Islamic supplications from verified sources
"""

from typing import Dict, Any
from core.state_manager import AppState
from services.dua_service import DuaService

class DuaHelperAgent:
    """Agent for providing appropriate authentic duas."""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.dua_service = DuaService()
    
    def process(self, user_input: str, state: AppState) -> str:
        """Process dua requests using authentic API data."""
        user_input_lower = user_input.lower()
        
        try:
            # Determine the category based on user input
            category = self._determine_dua_category(user_input_lower)
            
            if category:
                # Get authentic dua from service
                dua_data = self._get_authentic_dua(category)
                
                if dua_data:
                    return self._generate_response_with_authentic_data(user_input, dua_data)
                else:
                    return self._handle_category_not_found(category)
            else:
                return self._show_available_categories()
                
        except Exception as e:
            return f"I apologize, I encountered an error while searching for duas: {str(e)}. Please try a different request or check your internet connection."
    
    def _determine_dua_category(self, user_input: str) -> str:
        """Determine dua category from user input."""
        category_keywords = {
            "travel": ["travel", "journey", "trip", "driving", "plane", "car"],
            "food": ["food", "eating", "meal", "dinner", "lunch", "breakfast", "drink"],
            "forgiveness": ["forgive", "forgiveness", "sin", "repent", "tawbah", "istighfar"],
            "guidance": ["guidance", "guide", "hidayah", "right path", "direction"],
            "protection": ["protection", "protect", "safety", "refuge", "evil", "harm"],
            "morning": ["morning", "fajr", "dawn", "wake up", "start of day"],
            "evening": ["evening", "maghrib", "night", "end of day", "before sleep"],
            "gratitude": ["thanks", "grateful", "gratitude", "praise", "alhamdulillah"],
            "health": ["health", "illness", "sick", "healing", "medicine", "doctor"],
            "study": ["study", "knowledge", "exam", "learning", "education", "wisdom"]
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in user_input for keyword in keywords):
                return category
        
        return None
    
    def _get_authentic_dua(self, category: str) -> Dict[str, Any]:
        """Get authentic dua data from Dua Service."""
        try:
            dua_data = self.dua_service.get_dua_by_category(category)
            if dua_data and dua_data.get("success"):
                return dua_data
            else:
                return None
        except Exception as e:
            raise Exception(f"Failed to fetch authentic dua for {category}: {str(e)}")
    
    def _generate_response_with_authentic_data(self, user_input: str, dua_data: Dict[str, Any]) -> str:
        """Generate LLM response using only authentic dua data."""
        if not self.llm:
            return self._format_dua_only(dua_data)
        
        try:
            # Determine response style based on user query
            is_brief_request = any(word in user_input.lower() for word in ["brief", "quickly", "short", "just", "only"])
            is_detailed_request = any(word in user_input.lower() for word in ["detailed", "explain", "comprehensive", "more about", "tell me about"])
            
            response_style = "brief and direct" if is_brief_request else "comprehensive and detailed" if is_detailed_request else "balanced and informative"
            
            # Create prompt with authentic data only
            prompt = f"""TASK: Provide dua guidance in a {response_style} manner with complete accuracy.

USER QUESTION: "{user_input}"

AUTHENTIC DUA (Verified Islamic sources):
Situation: {dua_data.get('situation', 'Unknown')}
Arabic: {dua_data.get('arabic', '')}
Transliteration: {dua_data.get('transliteration', '')}
Translation: {dua_data.get('translation', '')}

RESPONSE GUIDELINES:
1. Answer exactly what they asked about this dua
2. If they want brief info, be concise; if they want details, be comprehensive
3. Present the authentic dua text EXACTLY as provided: Arabic → Transliteration → Translation
4. Provide accurate context about when and how to use this dua
5. Include authentic spiritual benefits and significance
6. Add practical guidance for incorporating into daily practice when relevant
7. Connect to broader Islamic principles of supplication appropriately
8. Always use only the authentic text provided - no modifications or additions to the dua
9. Mention the source accurately and offer related assistance

CRITICAL: Use ONLY the authentic dua text provided - never modify or generate dua text.

FOCUS: Match your response to what the user requested while providing completely authentic and accurate dua guidance.

Provide authentic dua guidance matching their request style."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            # Fallback to dua-only display if LLM fails
            return self._format_dua_only(dua_data)
    
    def _format_dua_only(self, dua_data: Dict[str, Any]) -> str:
        """Format authentic dua data without LLM generation."""
        return f"""🤲 Dua for {dua_data.get('situation', 'Various situations')}

🔤 Arabic (Authentic):
{dua_data.get('arabic', 'Arabic text not available')}

📝 Transliteration:
{dua_data.get('transliteration', 'Transliteration not available')}

📖 Translation:
{dua_data.get('translation', 'Translation not available')}

📚 Source: {dua_data.get('source', 'Authentic Islamic sources')}

✨ This dua is from verified Islamic sources
💝 May Allah accept your dua and grant you what is best for you in this world and the next."""
    
    def _handle_category_not_found(self, category: str) -> str:
        """Handle when a category is not found in the service."""
        return f"""I apologize, I couldn't find authentic duas for the category "{category}" in our verified database.

{self._show_available_categories()}

💡 **Suggestion**: You can always make personal dua in your own words. Allah (SWT) understands all languages and accepts sincere supplications from the heart.

💝 May Allah guide us to the right supplications and accept our duas."""
    
    def _show_available_categories(self) -> str:
        """Show available dua categories."""
        return """🤲 I can help you find authentic duas for these situations:

🔹 **Travel** - "Dua for traveling" or "Journey dua"
🔹 **Food** - "Before eating dua" or "Food blessing"
🔹 **Forgiveness** - "Istighfar" or "Forgiveness dua"
🔹 **Guidance** - "Dua for guidance" or "Right path"
🔹 **Protection** - "Protection dua" or "Safety prayer"
🔹 **Morning** - "Morning dhikr" or "Fajr remembrance"
🔹 **Evening** - "Evening dhikr" or "Night prayers"
🔹 **Gratitude** - "Thank you dua" or "Alhamdulillah"
🔹 **Health** - "Healing dua" or "When sick"
🔹 **Study** - "Before exam dua" or "Knowledge prayer"

💡 **How to request:**
• "I need a dua for traveling"
• "Show me forgiveness dua"
• "What to say before eating?"
• "Morning remembrance duas"

✨ All duas are from authentic Islamic sources with proper references
💝 May Allah accept all our supplications."""
    
    def _load_common_duas(self) -> Dict[str, Dict[str, str]]:
        """Load common duas for Month 1 implementation."""
        return {
            "travel": {
                "arabic": "سُبْحَانَ الَّذِي سَخَّرَ لَنَا هَٰذَا وَمَا كُنَّا لَهُ مُقْرِنِينَ",
                "transliteration": "Subhan alladhi sakhkhara lana hadha wa ma kunna lahu muqrinin",
                "translation": "Exalted is He who has subjected this to us, and we could not have [otherwise] subdued it.",
                "situation": "Before traveling"
            },
            "food": {
                "arabic": "بِسْمِ اللهِ وَعَلَى بَرَكَةِ اللهِ",
                "transliteration": "Bismillahi wa ala barakatillah",
                "translation": "In the name of Allah and with the blessings of Allah.",
                "situation": "Before eating"
            },
            "gratitude": {
                "arabic": "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ",
                "transliteration": "Alhamdulillahi rabbil alameen",
                "translation": "All praise is due to Allah, Lord of all the worlds.",
                "situation": "Expressing gratitude"
            },
            "forgiveness": {
                "arabic": "رَبِّ اغْفِرْ لِي ذَنْبِي وَتُبْ عَلَيَّ إِنَّكَ أَنْتَ التَّوَّابُ الرَّحِيمُ",
                "transliteration": "Rabbi ghfir li dhanbi wa tub alayya innaka anta at-tawwabu ar-rahim",
                "translation": "My Lord, forgive me my sin and turn towards me. Indeed, You are the Oft-Returning, the Merciful.",
                "situation": "Seeking forgiveness"
            },
            "guidance": {
                "arabic": "رَبَّنَا اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ",
                "transliteration": "Rabbana ihdina as-sirat al-mustaqeem",
                "translation": "Our Lord, guide us to the straight path.",
                "situation": "Seeking guidance"
            },
            "protection": {
                "arabic": "أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ",
                "transliteration": "A'udhu billahi min ash-shaytani'r-rajeem",
                "translation": "I seek refuge in Allah from Satan, the accursed.",
                "situation": "Seeking protection"
            },
            "morning": {
                "arabic": "أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ",
                "transliteration": "Asbahna wa asbahal mulku lillah",
                "translation": "We have reached the morning and at this very time unto Allah belongs all sovereignty.",
                "situation": "Morning remembrance"
            },
            "evening": {
                "arabic": "أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ",
                "transliteration": "Amsayna wa amsal mulku lillah",
                "translation": "We have reached the evening and at this very time unto Allah belongs all sovereignty.",
                "situation": "Evening remembrance"
            }
        }
    
    def _format_dua(self, situation: str, dua_data: Dict[str, str]) -> str:
        """Format dua for display."""
        return f"""🤲 Dua for {dua_data['situation']}:

🔤 Arabic:
{dua_data['arabic']}

📝 Transliteration:
{dua_data['transliteration']}

📖 Translation:
{dua_data['translation']}

💝 May Allah accept your dua and grant you what is best for you in this world and the next."""
    
    def _show_available_duas(self) -> str:
        """Show available duas in Month 1 implementation."""
        duas_list = "🤲 Available Duas (Month 1 Collection):\n\n"
        
        for key, dua_data in self.duas_collection.items():
            duas_list += f"• {dua_data['situation']}\n"
        
        duas_list += """\n💡 How to request:
• "I need a dua for traveling"
• "Show me forgiveness dua"
• "Dua before eating"
• "Morning remembrance"

📝 Note: This is a basic collection. Advanced version will have comprehensive dua database with categories and search."""
        
        return duas_list
