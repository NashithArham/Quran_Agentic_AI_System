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
        """Process verse requests using authentic API data."""
        user_input_lower = user_input.lower()
        
        try:
            # 1. Check for complete Surah requests first
            if self._is_surah_request(user_input_lower):
                return self._handle_surah_request(user_input)
            
            # 2. Check for specific verse requests (Surah:Ayah)
            verse_ref = self._extract_verse_reference(user_input)
            if verse_ref:
                return self._handle_verse_request(user_input, verse_ref)
            
            # 3. Check for famous verses
            if "ayat" in user_input_lower or "kursi" in user_input_lower:
                return self._handle_verse_request(user_input, {"surah": 2, "ayah": 255})
            
            # 4. Search by keyword using API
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
    
    def _handle_surah_request(self, user_input: str) -> str:
        """Handle requests for Surah explanations and information."""
        # Extract surah identifier from user input
        surah_identifier = self._extract_surah_identifier(user_input)
        
        if not surah_identifier:
            return self._generate_error_response(user_input, "I couldn't identify which Surah you're asking about. Please specify the Surah name or number.")
        
        try:
            surah_info = self.quran_service.get_surah_info(surah_identifier)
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
        
        # Extract word patterns for surah names
        patterns = [
            r'(?:surah|chapter|sura)\s+([a-z-]+)',
            r'explain\s+(?:surah\s+)?([a-z-]+)',
            r'tell\s+me\s+about\s+(?:surah\s+)?([a-z-]+)',
            r'([a-z-]+)\s+(?:surah|chapter)',
            r'^([a-z-]+)$'  # Single word that might be a surah name
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_clean)
            if match:
                potential_name = match.group(1).strip()
                if len(potential_name) > 2:  # Avoid very short matches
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
        """Handle keyword searches using API and LLM response generation."""
        try:
            # Extract keywords from user input
            words = user_input.lower().split()
            stop_words = {'show', 'me', 'find', 'verse', 'about', 'the', 'a', 'an', 'verses', 'in', 'quran', 'from'}
            keywords = [w for w in words if w not in stop_words and len(w) > 2]
            
            if not keywords:
                return self._generate_help_response(user_input)
            
            # Try to search using the first meaningful keyword
            search_result = self.quran_service.search_verses_by_keyword(keywords[0])
            
            if search_result and search_result.get('success') and search_result.get('results'):
                return self._generate_search_response_with_llm(user_input, search_result)
            else:
                return self._generate_no_results_response(user_input, keywords[0])
            
        except Exception as e:
            return self._generate_error_response(user_input, f"I encountered an error while searching: {str(e)}. Please try again.")
    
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
