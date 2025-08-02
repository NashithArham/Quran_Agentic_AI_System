"""
Islamic Scholar Agent - Using Authentic Hadith API
Provides comprehensive Islamic knowledge from verified sources
"""

from typing import Dict, Any
from core.state_manager import AppState
from services.hadith_service import HadithService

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
        """Process Islamic knowledge requests using authentic sources."""
        user_input_lower = user_input.lower()
        
        try:
            # First try to find relevant hadith
            hadith_keywords = self._extract_keywords_for_hadith(user_input_lower)
            
            if hadith_keywords:
                hadith_data = self._get_authentic_hadith(hadith_keywords[0])
                
                if hadith_data:
                    return self._generate_hadith_response_with_authentic_data(user_input, hadith_data)
            
            # If no specific hadith found, provide general Islamic knowledge
            return self._generate_general_islamic_response(user_input)
            
        except Exception as e:
            return f"I apologize, I encountered an error while providing Islamic knowledge: {str(e)}. Please try asking about a specific Islamic topic."
    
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
            prompt = f"""TASK: Answer the Islamic question in a {response_style} manner with complete accuracy.

USER QUESTION: "{user_input}"

AUTHENTIC HADITH (Sunnah.com API):
Text: {hadith_data.get('hadith_text', '')}
Source: {hadith_data.get('source', '')} | Book: {hadith_data.get('book', '')}
Reference: {hadith_data.get('reference', '')}

RESPONSE GUIDELINES:
1. Answer exactly what they asked about this Islamic topic
2. If they want brief info, be concise; if they want details, be comprehensive
3. Use the authentic hadith text EXACTLY as provided - never modify or paraphrase
4. Provide accurate Islamic context and teachings from established sources
5. Include practical applications and guidance when relevant
6. Connect to broader Islamic principles appropriately
7. Always cite the authentic source correctly
8. Offer specific follow-up assistance related to their query

CRITICAL: Use ONLY the exact hadith text provided. Be factually accurate with all citations and references.

FOCUS: Match your response style to what the user requested while maintaining complete authenticity and accuracy.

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

RESPONSE FORMAT:
- Start with "Assalamu alaikum" greeting
- Answer their specific question thoroughly
- End with a helpful follow-up section

END YOUR RESPONSE WITH:
---
Please tell me how I can help you further! I can:
- Provide more detailed explanations on specific aspects
- Share relevant Quranic verses or authentic hadiths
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
        """Format authentic hadith without LLM generation."""
        return f"""📚 Authentic Hadith

**Text**: {hadith_data.get('hadith_text', 'Hadith text not available')}

**Source**: {hadith_data.get('source', 'Source not available')}
**Book**: {hadith_data.get('book', 'Book not available')}
**Reference**: {hadith_data.get('reference', 'Reference not available')}

✨ Source: Authentic Sunnah.com API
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
