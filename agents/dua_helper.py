"""
Dua Helper Agent - Provides authentic duas from API sources only.
Pure API-based implementation with LLM response generation.
"""

import re
from typing import Dict, Any, Optional
from services.dua_service import DuaService


class DuaHelperAgent:
    """Agent specialized in providing authentic Islamic duas from API sources."""
    
    def __init__(self, llm=None):
        """Initialize the Dua Helper Agent."""
        self.llm = llm
        self.agent_type = "DuaHelper"
        self.dua_service = DuaService()
    
    def process(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process user's dua request with direct database search and explicit source citation."""
        try:
            # Extract dua request from user input
            dua_category = self._extract_dua_request(user_input)
            
            if not dua_category:
                # Instead of showing menu, try direct search first
                direct_search_result = self._direct_search_for_dua(user_input)
                if direct_search_result:
                    response = self._generate_response_with_authentic_data(user_input, direct_search_result)
                    return {
                        "agent": self.agent_type,
                        "response": response,
                        "confidence": 0.8,
                        "next_agent": None
                    }
                
                return {
                    "agent": self.agent_type,
                    "response": self._get_general_help(),
                    "confidence": 0.3,
                    "next_agent": None
                }
            
            # Get authentic dua data from API service
            dua_data = self._get_authentic_dua(dua_category)
            
            if not dua_data or not dua_data.get('success'):
                # Try direct search as fallback
                direct_search_result = self._direct_search_for_dua(user_input)
                if direct_search_result:
                    response = self._generate_response_with_authentic_data(user_input, direct_search_result)
                    return {
                        "agent": self.agent_type,
                        "response": response,
                        "confidence": 0.7,
                        "next_agent": None
                    }
                
                return {
                    "agent": self.agent_type,
                    "response": self._handle_category_not_found(dua_category),
                    "confidence": 0.7,
                    "next_agent": None
                }
            
            # Generate response with authentic data
            response = self._generate_response_with_authentic_data(user_input, dua_data)
            
            return {
                "agent": self.agent_type,
                "response": response,
                "confidence": 0.9,
                "next_agent": None,
                "data": dua_data
            }
            
        except Exception as e:
            return {
                "agent": self.agent_type,
                "response": f"I apologize, but I encountered an error while fetching authentic dua content: {str(e)}",
                "confidence": 0.1,
                "next_agent": None
            }
    
    def _direct_search_for_dua(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Perform direct search for duas in user input without category matching."""
        try:
            # Extract potential dua keywords from input
            search_terms = self._extract_search_terms(user_input.lower())
            
            # Try each search term with the dua service
            for term in search_terms:
                dua_data = self.dua_service.get_dua_by_category(term)
                if dua_data and dua_data.get('success'):
                    dua_data['search_term'] = term
                    dua_data['found_via_direct_search'] = True
                    return dua_data
            
            # Try broader searches for common situations
            broader_terms = self._get_broader_search_terms(user_input.lower())
            for term in broader_terms:
                dua_data = self.dua_service.get_dua_by_category(term)
                if dua_data and dua_data.get('success'):
                    dua_data['search_term'] = term
                    dua_data['found_via_broad_search'] = True
                    return dua_data
            
            return None
            
        except Exception:
            return None
    
    def _extract_search_terms(self, text: str) -> list:
        """Extract specific search terms from user input."""
        # Remove common words and extract meaningful terms
        common_words = {'what', 'dua', 'should', 'i', 'say', 'for', 'when', 'how', 'to', 'can', 'you', 'give', 'me', 'show', 'tell', 'about', 'the', 'a', 'an', 'is', 'are', 'was', 'were', 'before', 'after', 'during', 'while'}
        
        # Split and clean words
        words = re.findall(r'\w+', text.lower())
        meaningful_words = [word for word in words if word not in common_words and len(word) > 2]
        
        # Combine meaningful words for search
        search_terms = []
        
        # Single meaningful words
        search_terms.extend(meaningful_words[:3])  # Top 3 most relevant
        
        # Two-word combinations
        for i in range(len(meaningful_words) - 1):
            search_terms.append(f"{meaningful_words[i]} {meaningful_words[i+1]}")
        
        return search_terms[:5]  # Limit to top 5 search attempts
    
    def _get_broader_search_terms(self, text: str) -> list:
        """Get broader search terms for common dua situations."""
        broader_mappings = {
            'travel': ['travel', 'journey', 'trip'],
            'morning': ['morning', 'wake', 'start', 'day'],
            'evening': ['evening', 'night', 'sleep', 'end'],
            'food': ['food', 'eat', 'meal', 'drink'],
            'protection': ['protection', 'safety', 'guard', 'shield'],
            'forgiveness': ['forgiveness', 'sorry', 'mistake', 'sin'],
            'guidance': ['guidance', 'help', 'direction', 'path'],
            'health': ['health', 'sick', 'illness', 'cure'],
            'knowledge': ['knowledge', 'learn', 'study', 'wisdom'],
            'gratitude': ['thanks', 'grateful', 'appreciate', 'blessing']
        }
        
        broader_terms = []
        for category, keywords in broader_mappings.items():
            if any(keyword in text for keyword in keywords):
                broader_terms.append(category)
        
        return broader_terms

    def _extract_dua_request(self, text: str) -> Optional[str]:
        """Extract dua category from user input using dynamic keyword mapping."""
        text_lower = text.lower()
        
        # Check for general help requests first
        help_keywords = ['help', 'available', 'what', 'show me', 'list', 'categories', 'types']
        if any(help_word in text_lower for help_word in help_keywords) and 'dua' in text_lower:
            # If it's a general help request about duas, return None to trigger help response
            specific_category_mentioned = False
            category_mappings = self._get_category_mappings()
            for category, keywords in category_mappings.items():
                if any(keyword in text_lower for keyword in keywords):
                    specific_category_mentioned = True
                    break
            
            if not specific_category_mentioned:
                return None  # This will trigger general help
        
        # Define dynamic keyword mappings for different dua categories
        category_mappings = self._get_category_mappings()
        
        # Find matching categories
        for category, keywords in category_mappings.items():
            if any(keyword in text_lower for keyword in keywords):
                return category
        
        # Check for direct dua mentions
        if 'dua' in text_lower:
            # Try to extract context around 'dua'
            words = text_lower.split()
            dua_index = -1
            for i, word in enumerate(words):
                if 'dua' in word:
                    dua_index = i
                    break
            
            if dua_index > 0:
                # Look at words before 'dua'
                context_words = words[max(0, dua_index-3):dua_index]
                context_text = ' '.join(context_words)
                
                for category, keywords in category_mappings.items():
                    if any(keyword in context_text for keyword in keywords):
                        return category
            
            if dua_index < len(words) - 1:
                # Look at words after 'dua'
                context_words = words[dua_index+1:min(len(words), dua_index+4)]
                context_text = ' '.join(context_words)
                
                for category, keywords in category_mappings.items():
                    if any(keyword in context_text for keyword in keywords):
                        return category
        
        return None
    
    def _get_category_mappings(self) -> Dict[str, list]:
        """Get dynamic category keyword mappings for broader coverage."""
        return {
            'sadness': ['sad', 'sadness', 'sorrow', 'grief', 'depressed', 'depression', 'down', 'upset'],
            'anxiety': ['anxiety', 'anxious', 'worry', 'worried', 'stress', 'stressed', 'nervous', 'fear'],
            'travel': ['travel', 'journey', 'trip', 'going', 'departure', 'leaving'],
            'food': ['food', 'eat', 'eating', 'meal', 'breakfast', 'lunch', 'dinner'],
            'protection': ['protection', 'protect', 'safety', 'safe', 'harm', 'danger'],
            'forgiveness': ['forgive', 'forgiveness', 'mercy', 'sin', 'mistake', 'wrong'],
            'guidance': ['guidance', 'guide', 'direction', 'path', 'way'],
            'gratitude': ['thank', 'grateful', 'gratitude', 'blessing', 'praise'],
            'health': ['health', 'sick', 'illness', 'heal', 'healing', 'recovery', 'headache', 'pain', 'hurt', 'fever', 'disease', 'cure'],
            'sleep': ['sleep', 'sleeping', 'bedtime', 'night', 'rest'],
            'morning': ['morning', 'dawn', 'sunrise', 'fajr'],
            'evening': ['evening', 'night', 'sunset', 'maghrib'],
            'success': ['success', 'achievement', 'victory', 'accomplish'],
            'patience': ['patience', 'patience', 'endurance', 'perseverance'],
            'wealth': ['money', 'wealth', 'prosperity', 'financial', 'sustenance'],
            'marriage': ['marriage', 'wedding', 'spouse', 'partner', 'relationship'],
            'children': ['children', 'child', 'baby', 'offspring', 'kids'],
            'exam': ['exam', 'test', 'study', 'examination', 'knowledge', 'learning'],
            'job': ['job', 'work', 'employment', 'career', 'profession'],
            'mosque': ['mosque', 'masjid', 'enter', 'entering', 'going to mosque', 'prayer hall']
        }
    
    def _get_authentic_dua(self, category: str) -> Dict[str, Any]:
        """Get authentic dua data from API-based Dua Service."""
        try:
            dua_data = self.dua_service.get_dua_by_category(category)
            return dua_data
        except Exception as e:
            return {
                'success': False,
                'error': f"Failed to fetch authentic dua for {category}: {str(e)}"
            }
    
    def _generate_response_with_authentic_data(self, user_input: str, dua_data: Dict[str, Any]) -> str:
        """Generate LLM response using only authentic dua data from APIs with explicit source citation."""
        if not self.llm:
            return self._format_dua_only(dua_data)
        
        try:
            # Determine response style based on user query
            is_brief_request = any(word in user_input.lower() for word in ["brief", "quickly", "short", "just", "only"])
            is_detailed_request = any(word in user_input.lower() for word in ["detailed", "explain", "comprehensive", "more about", "tell me about"])
            
            response_style = "brief and direct" if is_brief_request else "comprehensive and detailed" if is_detailed_request else "balanced and informative"
            
            # Determine search method for source attribution
            search_info = ""
            if dua_data.get('found_via_direct_search'):
                search_info = f" (Found via direct search for: {dua_data.get('search_term', 'keywords')})"
            elif dua_data.get('found_via_broad_search'):
                search_info = f" (Found via broad search for: {dua_data.get('search_term', 'category')})"
            
            # Create structured prompt with clear formatting requirements
            prompt = f"""You are an Islamic Dua Assistant helping a user who asked: "{user_input}"

AUTHENTIC DUA PROVIDED:
- Situation: {dua_data.get('situation', 'General supplication')}
- Arabic Text: {dua_data.get('arabic', '')}
- Translation: {dua_data.get('translation', '')}
- Source: {dua_data.get('source', 'Authentic Islamic source')}
- Search Method: {search_info}

CRITICAL SOURCE CITATION REQUIREMENTS:
1. ALWAYS include Arabic text when available
2. ALWAYS provide exact translation as given
3. ALWAYS end with explicit source: "✨ Source: [Exact Source Name]"
4. If from Al-Quran Cloud API, state "✨ Source: Al-Quran Cloud API"
5. If from multiple sources, list all: "✨ Sources: [Source1], [Source2]"
6. Never omit source information

OUTPUT EXACTLY THIS FORMAT (copy the structure):

## Here's the Dua You Requested

**Arabic:**
{dua_data.get('arabic', '')}

**Translation:**
{dua_data.get('translation', '')}

**When to Use:**
[Write {response_style} guidance about when and how to recite this dua, specifically addressing their request]

**Spiritual Significance:**
[Write {response_style} explanation of the Islamic spiritual benefits and context relevant to their situation]

**Source:** {dua_data.get('source', 'Authentic Islamic source')}

---

Please tell me how I can help you further! I can:
- Provide more duas for similar situations
- Explain the pronunciation or meaning in detail
- Share related Islamic guidance
- Help you find verses from the Quran
- Assist with other Islamic questions

RULES:
- Keep Arabic and translation text EXACTLY as provided above
- Write {response_style} explanations that directly address their request
- Use proper markdown formatting
- Include authentic Islamic teachings only
- Never modify the Arabic or translation text
- Be conversational and helpful in tone"""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            # Fallback to dua-only display if LLM fails
            return self._format_dua_only(dua_data)
    
    def _format_dua_only(self, dua_data: Dict[str, Any]) -> str:
        """Format authentic dua data with explicit source citation when LLM is unavailable."""
        # Determine search method for source attribution
        search_info = ""
        if dua_data.get('found_via_direct_search'):
            search_info = f" (Found via direct search for: {dua_data.get('search_term', 'keywords')})"
        elif dua_data.get('found_via_broad_search'):
            search_info = f" (Found via broad search for: {dua_data.get('search_term', 'category')})"
        
        return f"""## Here's the Dua You Requested

**Arabic:**
{dua_data.get('arabic', 'Arabic text not available')}

**Translation:**
{dua_data.get('translation', 'Translation not available')}

**When to Use:**
This dua can be recited {dua_data.get('situation', 'in various situations')}.

**Source:** {dua_data.get('source', 'Authentic Islamic source')}{search_info}

✨ **Source**: {dua_data.get('source', 'Authentic Islamic Sources')} via Al-Quran Cloud API

---

Please tell me how I can help you further! I can:
- Provide more duas for similar situations
- Share related Islamic guidance
- Help you find verses from the Quran
- Assist with other Islamic questions

May Allah accept your supplication."""
    
    def _handle_category_not_found(self, category: str) -> str:
        """Handle when a category is not found in the service with structured formatting."""
        return f"""## Dua Category Not Found

I apologize, I couldn't find authentic duas for the category **"{category}"** in our verified database.

{self._show_available_categories()}

**Suggestion:** You can always make personal dua in your own words. Allah (SWT) understands all languages and accepts sincere supplications from the heart.

May Allah guide us to the right supplications and accept our duas."""
    
    def _show_available_categories(self) -> str:
        """Show available dua categories with structured formatting."""
        return """## Available Dua Categories

I can help you find authentic duas from Islamic sources for these situations:

**Common Categories:**
- **Travel** - "Dua for traveling" or "Journey dua"
- **Food** - "Before eating dua" or "Food blessing"
- **Forgiveness** - "Istighfar" or "Forgiveness dua"
- **Guidance** - "Dua for guidance" or "Right path"
- **Protection** - "Protection dua" or "Safety prayer"
- **Morning** - "Morning dhikr" or "Fajr remembrance"
- **Evening** - "Evening dhikr" or "Night prayers"
- **Gratitude** - "Thank you dua" or "Alhamdulillah"
- **Health** - "Healing dua" or "When sick"
- **Study** - "Before exam dua" or "Knowledge prayer"

**How to Request:**
- "I need a dua for traveling"
- "Show me forgiveness dua"
- "What to say before eating?"
- "Morning remembrance duas"

All duas are from authentic Islamic sources with proper references.
May Allah accept all our supplications."""
    
    def _get_general_help(self) -> str:
        """Provide general help about dua requests with structured formatting."""
        categories_help = self._show_available_categories()
        return f"""## Islamic Dua Assistant

I can help you find authentic duas from Islamic sources for various situations.

**How to Ask for Duas:**
- "I need a dua for sadness"
- "Dua for protection"
- "What should I say before traveling?"
- "Show me morning remembrance"

{categories_help}

Please let me know what specific dua you're looking for, and I'll provide it from authentic Islamic sources."""

    def can_handle(self, user_input: str) -> bool:
        """Check if this agent can handle the user's request."""
        dua_keywords = [
            'dua', 'supplication', 'prayer', 'pray', 'dhikr', 'remembrance',
            'invoke', 'bless', 'blessing', 'recite', 'say'
        ]
        
        situation_keywords = [
            'sad', 'sadness', 'travel', 'eat', 'food', 'protection', 'forgive',
            'guidance', 'thank', 'grateful', 'sick', 'sleep', 'morning', 'evening'
        ]
        
        user_lower = user_input.lower()
        
        # Direct dua mentions
        if any(keyword in user_lower for keyword in dua_keywords):
            return True
        
        # Situation-based requests
        if any(keyword in user_lower for keyword in situation_keywords):
            # Check if it's in a religious context
            religious_context = any(word in user_lower for word in ['allah', 'god', 'islamic', 'muslim', 'islam'])
            if religious_context:
                return True
        
        return False
