"""
Islamic Scholar agent: answers general questions about Islam with the language model.

The hadith lookup is not connected to a source yet (see services/hadith_service.py).
Until it is, the agent says so instead of letting the model make up a hadith.
"""

from typing import Dict, Any
from core.state_manager import AppState
from services.hadith_service import HadithService

NO_HADITH_SOURCE = (
    "I can't quote a hadith yet, because this app isn't connected to a hadith collection. "
    "Please look it up at sunnah.com, where you can check the wording, source and grading."
)

class IslamicScholarAgent:
    """Agent for providing authentic Islamic knowledge and guidance."""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.hadith_service = HadithService()
        
        # Basic Islamic topics for direct answers
        self.basic_topics = {
            "prayer": "The five daily prayers (Salah) are fundamental to Islam",
            "zakat": "Charity and purification of wealth",
            "hajj": "Pilgrimage to Mecca",
            "fasting": "Ramadan and other Islamic fasting",
            "shahada": "Declaration of faith",
            "quran": "The holy book of Islam",
            "prophet": "Prophet Muhammad (peace be upon him)",
            "islam": "The religion of submission to Allah"
        }
    
    def process(self, user_input: str, state: AppState) -> str:
        """Process Islamic knowledge requests with strict source adherence."""
        user_input_lower = user_input.lower()
        
        if self._asks_for_hadith(user_input_lower) and not self.hadith_service.is_connected:
            return NO_HADITH_SOURCE
        
        try:
            # Check for specific hadith collection requests (Bukhari, Muslim, etc.)
            requested_collection = self._extract_specific_collection(user_input_lower)
            
            # Extract hadith keywords and topic
            hadith_keywords = self._extract_keywords_for_hadith(user_input_lower)
            
            if hadith_keywords:
                # If specific collection requested, enforce it
                if requested_collection:
                    hadith_data = self._get_hadith_from_specific_collection(
                        hadith_keywords[0], requested_collection, user_input
                    )
                else:
                    hadith_data = self._get_authentic_hadith(hadith_keywords[0])
                
                if hadith_data:
                    return self._generate_hadith_response_with_authentic_data(user_input, hadith_data)
            
            # If no specific hadith found, provide general Islamic knowledge
            return self._generate_general_islamic_response(user_input)
            
        except Exception as e:
            return f"I apologize, I encountered an error while providing Islamic knowledge: {str(e)}. Please try asking about a specific Islamic topic."
    
    def _asks_for_hadith(self, text: str) -> bool:
        """True if the user wants a hadith or names a hadith collection."""
        named = self._extract_specific_collection(text)
        # "muslim" alone usually means a person, not the collection Sahih Muslim.
        return "hadith" in text or "sunnah" in text or named not in (None, "muslim") or "sahih muslim" in text
    
    def _extract_specific_collection(self, text: str) -> str:
        """Extract specific hadith collection requests from user input."""
        collection_mappings = {
            "bukhari": ["bukhari", "sahih bukhari", "sahih al-bukhari"],
            "muslim": ["muslim", "sahih muslim", "sahih al-muslim"],
            "tirmidhi": ["tirmidhi", "jami tirmidhi", "sunan tirmidhi"],
            "abudawud": ["abu dawud", "abu dawood", "sunan abu dawud"],
            "nasai": ["nasai", "nasa'i", "sunan nasai", "sunan an-nasai"],
            "ibnmajah": ["ibn majah", "sunan ibn majah"],
            "muwatta": ["muwatta", "muwatta malik"],
            "darimi": ["darimi", "sunan darimi"]
        }
        
        for collection, variations in collection_mappings.items():
            for variation in variations:
                if variation in text:
                    return collection
        
        return None
    
    def _get_hadith_from_specific_collection(self, keyword: str, collection: str, user_input: str) -> Dict[str, Any]:
        """Get hadith from specific collection with strict filtering."""
        try:
            # Get hadith data with collection filter
            hadith_data = self.hadith_service.get_hadith_by_topic_and_collection(keyword, collection)
            
            if hadith_data and hadith_data.get("success"):
                # Verify the hadith is actually from the requested collection
                hadith_source = hadith_data.get('source', '').lower()
                hadith_book = hadith_data.get('book', '').lower()
                
                # Strict verification - ensure it's from the exact collection requested
                if self._verify_collection_match(hadith_source, hadith_book, collection):
                    return hadith_data
                else:
                    # If not from requested collection, try alternative search
                    return self._search_alternative_collection(keyword, collection, user_input)
            
            # If no results, try alternative search
            return self._search_alternative_collection(keyword, collection, user_input)
            
        except Exception as e:
            # Fallback: inform user about collection availability
            return self._create_collection_unavailable_response(collection, keyword, str(e))
    
    def _verify_collection_match(self, source: str, book: str, requested_collection: str) -> bool:
        """Verify if the hadith is actually from the requested collection."""
        collection_identifiers = {
            "bukhari": ["bukhari", "al-bukhari"],
            "muslim": ["muslim", "al-muslim"],
            "tirmidhi": ["tirmidhi"],
            "abudawud": ["abu dawud", "abu dawood"],
            "nasai": ["nasai", "nasa'i", "an-nasai"],
            "ibnmajah": ["ibn majah"],
            "muwatta": ["muwatta", "malik"],
            "darimi": ["darimi"]
        }
        
        identifiers = collection_identifiers.get(requested_collection, [])
        combined_text = f"{source} {book}".lower()
        
        return any(identifier in combined_text for identifier in identifiers)
    
    def _search_alternative_collection(self, keyword: str, collection: str, user_input: str) -> Dict[str, Any]:
        """Search for alternative when specific collection doesn't have the hadith."""
        try:
            # Get any authentic hadith on the topic
            general_hadith = self.hadith_service.get_hadith_by_topic(keyword)
            
            if general_hadith and general_hadith.get("success"):
                # Add note about collection availability
                general_hadith['collection_note'] = (
                    f"Note: No hadith found in {collection.title()} for this topic. "
                    f"Showing authentic hadith from {general_hadith.get('source', 'verified source')} instead."
                )
                return general_hadith
            
            return None
            
        except Exception:
            return None
    
    def _create_collection_unavailable_response(self, collection: str, keyword: str, error: str) -> Dict[str, Any]:
        """Create response when specific collection is unavailable."""
        return {
            'success': True,
            'hadith_text': f"I apologize, but I could not find a hadith about '{keyword}' specifically from {collection.title()}.",
            'source': f"Collection Search: {collection.title()}",
            'book': 'API Response',
            'reference': 'Search Result',
            'collection_note': (
                f"The {collection.title()} collection may not contain hadiths on this specific topic, "
                f"or the API might not have indexed them yet. Try asking for hadiths from other collections "
                f"like Sahih Bukhari, Sahih Muslim, or simply ask for 'authentic hadiths about {keyword}'."
            ),
            'error_details': error
        }
    
    def _extract_keywords_for_hadith(self, text: str) -> list:
        """Extract keywords that might relate to hadith topics."""
        hadith_keywords = [
            "prayer", "salah", "namaz", "charity", "zakat", "hajj", "pilgrimage",
            "fasting", "ramadan", "quran", "prophet", "muhammad", "allah",
            "paradise", "hell", "forgiveness", "faith", "belief", "worship",
            "jihad", "marriage", "family", "parents", "children", "knowledge",
            "patience", "gratitude", "death", "judgment", "afterlife"
        ]
        
        found_keywords = []
        for keyword in hadith_keywords:
            if keyword in text:
                found_keywords.append(keyword)
        
        return found_keywords
    
    def _get_authentic_hadith(self, keyword: str) -> Dict[str, Any]:
        """Get authentic hadith from Sunnah.com API."""
        try:
            hadith_data = self.hadith_service.get_hadith_by_topic(keyword)
            if hadith_data and hadith_data.get("success"):
                return hadith_data
            return None
        except Exception as e:
            raise Exception(f"Failed to fetch authentic hadith: {str(e)}")
    
    def _generate_hadith_response_with_authentic_data(self, user_input: str, hadith_data: Dict[str, Any]) -> str:
        """Generate LLM response using only authentic hadith data."""
        if not self.llm:
            return self._format_hadith_only(hadith_data)
        
        try:
            # Determine response style based on user query
            is_brief_request = any(word in user_input.lower() for word in ["brief", "quickly", "short", "just", "only"])
            is_detailed_request = any(word in user_input.lower() for word in ["detailed", "explain", "comprehensive", "more about", "tell me about"])
            
            response_style = "brief and direct" if is_brief_request else "comprehensive and detailed" if is_detailed_request else "balanced and informative"
            
            # Create prompt with authentic hadith data only
            prompt = f"""TASK: Answer the Islamic question in a {response_style} manner with complete accuracy and explicit source citation.

USER QUESTION: "{user_input}"

AUTHENTIC HADITH DATA:
Text: {hadith_data.get('hadith_text', hadith_data.get('translation', ''))}
Arabic: {hadith_data.get('arabic', 'Not available')}
Source: {hadith_data.get('source', hadith_data.get('collection', ''))} 
Book: {hadith_data.get('book', '')}
Reference: {hadith_data.get('reference', '')}
Collection Match: {hadith_data.get('collection_match', True)}
Requested Collection: {hadith_data.get('requested_collection', 'Any authentic source')}

RESPONSE GUIDELINES:
1. Answer exactly what they asked about this Islamic topic
2. If they want brief info, be concise; if they want details, be comprehensive
3. Use the authentic hadith text EXACTLY as provided - never modify or paraphrase
4. ALWAYS provide explicit source citation: "From [Collection Name]" or "Source: [API Name]"
5. If collection doesn't match request, acknowledge: "Note: Requested [requested collection] but showing from [actual collection]"
6. Include Arabic text when available with proper formatting
7. Provide accurate Islamic context and teachings from established sources
8. Include practical applications and guidance when relevant
9. Connect to broader Islamic principles appropriately
10. Offer specific follow-up assistance related to their query

CRITICAL SOURCE CITATION RULES:
- Always end with "✨ Source: [Exact Source Name]" 
- If from Sunnah.com API, state "✨ Source: Sunnah.com API"
- If specific collection verified, state "✨ Source: [Collection] via Sunnah.com"
- Never omit source information

FOCUS: Match your response style to what the user requested while maintaining complete authenticity, accuracy, and explicit source attribution.

Answer their Islamic question with authentic sources and appropriate detail level."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            # Fallback to hadith-only display if LLM fails
            return self._format_hadith_only(hadith_data)
    
    def _generate_general_islamic_response(self, user_input: str) -> str:
        """Generate response for general Islamic questions without specific hadith."""
        if not self.llm:
            return self._provide_basic_islamic_answer(user_input)
        
        try:
            # Determine if question is about basic Islamic topics
            basic_topic = self._identify_basic_topic(user_input.lower())
            
            prompt = f"""You are an Islamic Scholar helping a user who asked: "{user_input}"

RESPONSE GUIDELINES:
1. Answer exactly what they asked about this Islamic topic
2. Provide thorough explanation based on Quran and authentic Sunnah
3. Include relevant context and practical applications
4. Use proper Islamic terminology and respectful language
5. Connect to broader Islamic principles when relevant to their question
6. If uncertain about specifics, recommend consulting scholars
7. Focus on mainstream Islamic understanding
8. Do not quote or cite any hadith, because no hadith source is connected

RESPONSE FORMAT:
- Start with "Assalamu alaikum" greeting
- Answer their specific question thoroughly
- End with a helpful follow-up section

END YOUR RESPONSE WITH:
---
Please tell me how I can help you further! I can:
- Provide more detailed explanations on specific aspects
- Share relevant Quranic verses
- Discuss practical applications in daily life
- Answer related Islamic questions
- Connect you with other Islamic topics

FOCUS: Be on-point in addressing their specific Islamic question. Provide comprehensive understanding without adding unrelated topics. Only reference authentic sources - never create fake verses or hadiths."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            return f"I apologize, I encountered an error while providing Islamic knowledge: {str(e)}. Please try asking about a specific Islamic topic."
    
    def _identify_basic_topic(self, user_input: str) -> str:
        """Identify if the question is about basic Islamic topics."""
        for topic, description in self.basic_topics.items():
            if topic in user_input:
                return topic
        return None
    
    def _provide_basic_islamic_answer(self, user_input: str) -> str:
        """Provide basic Islamic answers without LLM."""
        topic = self._identify_basic_topic(user_input.lower())
        
        if topic and topic in self.basic_topics:
            return f"""📚 Islamic Knowledge

**Topic**: {topic.title()}
**Basic Information**: {self.basic_topics[topic]}

For comprehensive Islamic guidance on this topic, I recommend:
• Consulting authentic Islamic scholars
• Reading relevant sections of the Quran
• Studying authentic hadith collections

🤲 May Allah guide us to the right path and increase our knowledge.

💡 Ask for specific aspects of this topic for more detailed guidance."""
        
        return self._show_available_topics()
    
    def _format_hadith_only(self, hadith_data: Dict[str, Any]) -> str:
        """Format authentic hadith without LLM generation with explicit source citation."""
        # Handle collection mismatch if present
        collection_note = ""
        if hadith_data.get('collection_match') == False:
            requested = hadith_data.get('requested_collection', 'Unknown')
            actual = hadith_data.get('actual_collection', hadith_data.get('collection', 'Unknown'))
            collection_note = f"\n⚠️ **Collection Note**: Requested {requested} but showing from {actual}\n"
        
        arabic_text = hadith_data.get('arabic', '')
        arabic_section = f"\n**Arabic**: {arabic_text}\n" if arabic_text else ""
        
        return f"""📚 Authentic Hadith

**Text**: {hadith_data.get('hadith_text', hadith_data.get('translation', 'Hadith text not available'))}
{arabic_section}{collection_note}
**Source**: {hadith_data.get('source', hadith_data.get('collection', 'Source not available'))}
**Book**: {hadith_data.get('book', 'Book not available')}
**Reference**: {hadith_data.get('reference', 'Reference not available')}

✨ **Source**: {hadith_data.get('collection', 'Authentic Islamic Sources')} via Sunnah.com API
🤲 May Allah help us follow the guidance of our beloved Prophet (peace be upon him).

💡 Ask for explanation or related hadiths for deeper understanding."""
    
    def _show_available_topics(self) -> str:
        """Show available Islamic topics."""
        return """📚 Islamic Scholar Assistant

I can help you with authentic Islamic knowledge on:

🔹 **Five Pillars**: Prayer, Zakat, Hajj, Fasting, Shahada
🔹 **Prophet's Teachings**: Hadith and Sunnah guidance
🔹 **Islamic Principles**: Faith, worship, character, family
🔹 **Religious Practices**: Prayer times, religious obligations
🔹 **Islamic Ethics**: Moral guidance, social conduct

💡 **How to ask:**
• "What does Islam say about charity?"
• "Tell me about Islamic prayer"
• "What is the importance of family in Islam?"

✨ All responses based on authentic Quran and Sunnah
🤲 May Allah increase our knowledge and guide us to the straight path."""
