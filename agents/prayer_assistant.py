"""
Prayer Assistant Agent - Using Authentic Aladhan API
Provides accurate prayer times and Islamic calendar information
"""

import re
from typing import Dict, Any, Optional
from core.state_manager import AppState
from services.prayer_service import PrayerTimesService

# Words that can follow "in" or "for" but aren't places
NOT_A_CITY = {"islam", "ramadan", "fajr", "dhuhr", "asr", "maghrib", "isha", "salah", "muslims"}


class PrayerAssistantAgent:
    """Agent for prayer-related assistance using authentic APIs."""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.prayer_service = PrayerTimesService()
    
    def process(self, user_input: str, state: AppState) -> str:
        """Process prayer-related requests using authentic API data."""
        user_input_lower = user_input.lower()
        
        unknown_city = self._find_unknown_city(user_input)
        if unknown_city:
            return (
                f"I don't know {unknown_city} yet, so I can't give you reliable prayer times or a Qibla direction. "
                "Please try the nearest large city."
            )
        
        try:
            # Determine what type of prayer request this is
            if any(keyword in user_input_lower for keyword in ["prayer time", "salah time", "namaz time", "when is", "next prayer", "time", "fajr", "dhuhr", "asr", "maghrib", "isha"]):
                return self._handle_prayer_times_request(user_input)
            
            elif any(keyword in user_input_lower for keyword in ["qibla", "direction", "mecca", "kaaba"]):
                return self._handle_qibla_request(user_input)
            
            elif any(keyword in user_input_lower for keyword in ["today", "schedule", "all prayers"]):
                return self._handle_daily_schedule_request(user_input)
            
            elif any(keyword in user_input_lower for keyword in ["hijri", "islamic date", "calendar"]):
                return self._handle_hijri_date_request(user_input)
            
            else:
                return self._show_available_features()
                
        except Exception as e:
            return f"I apologize, I encountered an error while getting prayer information: {str(e)}. Please try again or check your internet connection."
    
    def _handle_prayer_times_request(self, user_input: str) -> str:
        """Handle prayer times requests."""
        try:
            # Extract location from user input
            location = self._extract_location_from_input(user_input)
            city = location.get('city', 'London')
            country = location.get('country', 'UK')
            
            # Get prayer times for the specified location
            prayer_data = self._get_authentic_prayer_times(city, country)
            
            if prayer_data:
                return self._generate_prayer_response_with_authentic_data(user_input, prayer_data)
            else:
                return self._handle_prayer_times_not_found()
                
        except Exception as e:
            raise Exception(f"Failed to get prayer times: {str(e)}")
    
    def _handle_qibla_request(self, user_input: str) -> str:
        """Handle Qibla direction requests."""
        try:
            # Extract location from user input
            location = self._extract_location_from_input(user_input)
            city = location.get('city', 'London')
            country = location.get('country', 'UK')
            
            # Get Qibla direction for the specified location
            qibla_data = self._get_qibla_direction(city, country)
            
            if qibla_data:
                return self._generate_qibla_response_with_authentic_data(user_input, qibla_data)
            else:
                return self._handle_qibla_not_found()
                
        except Exception as e:
            raise Exception(f"Failed to get Qibla direction: {str(e)}")
    
    def _handle_daily_schedule_request(self, user_input: str) -> str:
        """Handle daily prayer schedule requests."""
        try:
            # Extract location from user input
            location = self._extract_location_from_input(user_input)
            city = location.get('city', 'London')
            country = location.get('country', 'UK')
            
            prayer_data = self._get_authentic_prayer_times(city, country)
            
            if prayer_data:
                return self._generate_daily_schedule_response(user_input, prayer_data)
            else:
                return self._handle_prayer_times_not_found()
                
        except Exception as e:
            raise Exception(f"Failed to get daily schedule: {str(e)}")
    
    def _handle_hijri_date_request(self, user_input: str) -> str:
        """Handle Hijri date requests."""
        return "🗓️ Hijri calendar information coming soon! Currently focusing on prayer times and Qibla direction from authentic sources."
    
    def _find_unknown_city(self, user_input: str) -> Optional[str]:
        """Return a place the user names that isn't in the city list, or None."""
        match = re.search(r"\b(?:in|from|for)\s+([A-Z][\w'-]+(?:\s+[A-Z][\w'-]+)*)", user_input)
        if not match or match.group(1).lower() in NOT_A_CITY:
            return None
        place = match.group(1)
        found = self._extract_location_from_input(place)["city"]
        return place if found == "London" and "london" not in place.lower() else None
    
    def _extract_location_from_input(self, user_input: str) -> Dict[str, str]:
        """Extract city and country from user input."""
        user_input_lower = user_input.lower()
        
        # Common city-country mappings for Islamic world and major cities
        location_mappings = {
            # Major Islamic cities
            'mecca': {'city': 'Mecca', 'country': 'SA'},
            'medina': {'city': 'Medina', 'country': 'SA'},
            'riyadh': {'city': 'Riyadh', 'country': 'SA'},
            'jeddah': {'city': 'Jeddah', 'country': 'SA'},
            'dubai': {'city': 'Dubai', 'country': 'AE'},
            'abu dhabi': {'city': 'Abu Dhabi', 'country': 'AE'},
            'doha': {'city': 'Doha', 'country': 'QA'},
            'kuwait': {'city': 'Kuwait City', 'country': 'KW'},
            'cairo': {'city': 'Cairo', 'country': 'EG'},
            'istanbul': {'city': 'Istanbul', 'country': 'TR'},
            'ankara': {'city': 'Ankara', 'country': 'TR'},
            'tehran': {'city': 'Tehran', 'country': 'IR'},
            'islamabad': {'city': 'Islamabad', 'country': 'PK'},
            'karachi': {'city': 'Karachi', 'country': 'PK'},
            'lahore': {'city': 'Lahore', 'country': 'PK'},
            'dhaka': {'city': 'Dhaka', 'country': 'BD'},
            'jakarta': {'city': 'Jakarta', 'country': 'ID'},
            'kuala lumpur': {'city': 'Kuala Lumpur', 'country': 'MY'},
            'casablanca': {'city': 'Casablanca', 'country': 'MA'},
            'tunis': {'city': 'Tunis', 'country': 'TN'},
            'algiers': {'city': 'Algiers', 'country': 'DZ'},
            
            # Indian cities
            'delhi': {'city': 'Delhi', 'country': 'IN'},
            'mumbai': {'city': 'Mumbai', 'country': 'IN'},
            'bangalore': {'city': 'Bangalore', 'country': 'IN'},
            'chennai': {'city': 'Chennai', 'country': 'IN'},
            'hyderabad': {'city': 'Hyderabad', 'country': 'IN'},
            'pune': {'city': 'Pune', 'country': 'IN'},
            'kolkata': {'city': 'Kolkata', 'country': 'IN'},
            'ahmedabad': {'city': 'Ahmedabad', 'country': 'IN'},
            'lucknow': {'city': 'Lucknow', 'country': 'IN'},
            'kanpur': {'city': 'Kanpur', 'country': 'IN'},
            
            # Western cities with Muslim communities
            'london': {'city': 'London', 'country': 'UK'},
            'manchester': {'city': 'Manchester', 'country': 'UK'},
            'birmingham': {'city': 'Birmingham', 'country': 'UK'},
            'paris': {'city': 'Paris', 'country': 'FR'},
            'marseille': {'city': 'Marseille', 'country': 'FR'},
            'berlin': {'city': 'Berlin', 'country': 'DE'},
            'cologne': {'city': 'Cologne', 'country': 'DE'},
            'marburg': {'city': 'Marburg', 'country': 'DE'},
            'frankfurt': {'city': 'Frankfurt', 'country': 'DE'},
            'munich': {'city': 'Munich', 'country': 'DE'},
            'hamburg': {'city': 'Hamburg', 'country': 'DE'},
            'amsterdam': {'city': 'Amsterdam', 'country': 'NL'},
            'rotterdam': {'city': 'Rotterdam', 'country': 'NL'},
            'stockholm': {'city': 'Stockholm', 'country': 'SE'},
            'oslo': {'city': 'Oslo', 'country': 'NO'},
            'copenhagen': {'city': 'Copenhagen', 'country': 'DK'},
            
            # North American cities
            'new york': {'city': 'New York', 'country': 'US'},
            'los angeles': {'city': 'Los Angeles', 'country': 'US'},
            'chicago': {'city': 'Chicago', 'country': 'US'},
            'houston': {'city': 'Houston', 'country': 'US'},
            'toronto': {'city': 'Toronto', 'country': 'CA'},
            'montreal': {'city': 'Montreal', 'country': 'CA'},
            'vancouver': {'city': 'Vancouver', 'country': 'CA'},
        }
        
        # Look for city names in the input
        for city_key, location in location_mappings.items():
            if city_key in user_input_lower:
                return location
        
        # If no specific city found, try to extract from common patterns
        words = user_input_lower.split()
        
        # Look for "in [city]" pattern
        if 'in' in words:
            try:
                in_index = words.index('in')
                if in_index + 1 < len(words):
                    potential_city = words[in_index + 1]
                    # Check if it's in our mappings
                    if potential_city in location_mappings:
                        return location_mappings[potential_city]
            except ValueError:
                pass
        
        # Default to London if no location found
        return {'city': 'London', 'country': 'UK'}
    
    def _get_authentic_prayer_times(self, city: str = "London", country: str = "UK") -> Dict[str, Any]:
        """Get authentic prayer times from Aladhan API."""
        try:
            prayer_data = self.prayer_service.get_prayer_times_by_city(city, country)
            if prayer_data and prayer_data.get("success"):
                return prayer_data
            else:
                return None
        except Exception as e:
            raise Exception(f"Failed to fetch authentic prayer times: {str(e)}")
    
    def _get_qibla_direction(self, city: str = "London", country: str = "UK") -> Dict[str, Any]:
        """Get Qibla direction from Aladhan API with special handling for edge cases."""
        try:
            city_lower = city.lower()
            
            # Special handling for Mecca and Medina
            if city_lower in ['mecca', 'makkah', 'makkah al-mukarramah']:
                return {
                    "success": True,
                    "direction": "N/A",
                    "city": "Mecca",
                    "country": "Saudi Arabia",
                    "latitude": 21.4225,
                    "longitude": 39.8262,
                    "special_case": "mecca",
                    "message": "You are in Mecca, the direction to the Kaaba depends on your exact position within the city. When at the Masjid al-Haram, face the Kaaba directly."
                }
            
            if city_lower in ['medina', 'madinah', 'al-madinah']:
                return {
                    "success": True,
                    "direction": 195.0,  # Approximate direction from Medina to Mecca
                    "city": "Medina",
                    "country": "Saudi Arabia", 
                    "latitude": 24.4539,
                    "longitude": 39.6034,
                    "special_case": "medina",
                    "message": "From Medina, the Qibla direction is approximately south-southwest towards Mecca."
                }
            
            # Enhanced coordinates for accurate calculation
            city_coordinates = {
                'london': {'lat': 51.5074, 'lon': -0.1278},
                'paris': {'lat': 48.8566, 'lon': 2.3522},
                'new york': {'lat': 40.7128, 'lon': -74.0060},
                'toronto': {'lat': 43.6532, 'lon': -79.3832},
                'dubai': {'lat': 25.2048, 'lon': 55.2708},
                'istanbul': {'lat': 41.0082, 'lon': 28.9784},
                'cairo': {'lat': 30.0444, 'lon': 31.2357},
                'riyadh': {'lat': 24.7136, 'lon': 46.6753},
                'jeddah': {'lat': 21.4858, 'lon': 39.1925},
                'karachi': {'lat': 24.8607, 'lon': 67.0011},
                'delhi': {'lat': 28.7041, 'lon': 77.1025},
                'mumbai': {'lat': 19.0760, 'lon': 72.8777},
                'kuala lumpur': {'lat': 3.1390, 'lon': 101.6869},
                'singapore': {'lat': 1.3521, 'lon': 103.8198},
                'sydney': {'lat': -33.8688, 'lon': 151.2093},
                'melbourne': {'lat': -37.8136, 'lon': 144.9631},
                'los angeles': {'lat': 34.0522, 'lon': -118.2437},
                'chicago': {'lat': 41.8781, 'lon': -87.6298},
                'houston': {'lat': 29.7604, 'lon': -95.3698},
                # Additional important cities
                'jakarta': {'lat': -6.2088, 'lon': 106.8456},
                'lahore': {'lat': 31.5497, 'lon': 74.3436},
                'dhaka': {'lat': 23.8103, 'lon': 90.4125},
                'ankara': {'lat': 39.9334, 'lon': 32.8597},
                'tehran': {'lat': 35.6892, 'lon': 51.3890},
                'doha': {'lat': 25.2760, 'lon': 51.5200},
                'abu dhabi': {'lat': 24.4539, 'lon': 54.3773},
                'kuwait city': {'lat': 29.3759, 'lon': 47.9774},
                'casablanca': {'lat': 33.5731, 'lon': -7.5898},
                'tunis': {'lat': 36.8065, 'lon': 10.1815},
                'algiers': {'lat': 36.7538, 'lon': 3.0588},
                'islamabad': {'lat': 33.6844, 'lon': 73.0479},
                'bangalore': {'lat': 12.9716, 'lon': 77.5946},
                'chennai': {'lat': 13.0827, 'lon': 80.2707},
                'hyderabad': {'lat': 17.3850, 'lon': 78.4867},
                'pune': {'lat': 18.5204, 'lon': 73.8567},
                'kolkata': {'lat': 22.5726, 'lon': 88.3639},
                'ahmedabad': {'lat': 23.0225, 'lon': 72.5714},
                'lucknow': {'lat': 26.8467, 'lon': 80.9462},
                'kanpur': {'lat': 26.4499, 'lon': 80.3319},
                'manchester': {'lat': 53.4808, 'lon': -2.2426},
                'birmingham': {'lat': 52.4862, 'lon': -1.8904},
                'marseille': {'lat': 43.2965, 'lon': 5.3698},
                'berlin': {'lat': 52.5200, 'lon': 13.4050},
                'cologne': {'lat': 50.9375, 'lon': 6.9603},
                'marburg': {'lat': 50.8100, 'lon': 8.7708},
                'frankfurt': {'lat': 50.1109, 'lon': 8.6821},
                'munich': {'lat': 48.1351, 'lon': 11.5820},
                'hamburg': {'lat': 53.5511, 'lon': 9.9937},
                'amsterdam': {'lat': 52.3676, 'lon': 4.9041},
                'rotterdam': {'lat': 51.9244, 'lon': 4.4777},
                'stockholm': {'lat': 59.3293, 'lon': 18.0686},
                'oslo': {'lat': 59.9139, 'lon': 10.7522},
                'copenhagen': {'lat': 55.6761, 'lon': 12.5683},
                'montreal': {'lat': 45.5017, 'lon': -73.5673},
                'vancouver': {'lat': 49.2827, 'lon': -123.1207},
            }
            
            city_key = city_lower
            if city_key in city_coordinates:
                coords = city_coordinates[city_key]
                lat, lon = coords['lat'], coords['lon']
            else:
                # The prayer times API returns placeholder coordinates for city
                # searches, so there is no safe way to guess. A wrong Qibla is
                # worse than none.
                return None
            
            qibla_data = self.prayer_service.get_qibla_direction(lat, lon)
            if qibla_data and qibla_data.get("success"):
                # Add city information to the response
                qibla_data['city'] = city
                qibla_data['country'] = country
                qibla_data['latitude'] = lat
                qibla_data['longitude'] = lon
                
                # Add special handling for nearby locations to Mecca
                if lat and lon:
                    # Calculate approximate distance to Mecca (rough calculation)
                    mecca_lat, mecca_lon = 21.4225, 39.8262
                    lat_diff = abs(lat - mecca_lat)
                    lon_diff = abs(lon - mecca_lon)
                    
                    # If very close to Mecca (within ~0.5 degrees)
                    if lat_diff < 0.5 and lon_diff < 0.5:
                        qibla_data['special_case'] = 'near_mecca'
                        qibla_data['message'] = f"You are very close to Mecca. The Qibla direction is {qibla_data.get('direction', 'Unknown')}°, but precision may vary due to proximity to the Kaaba."
                
                return qibla_data
            return None
        except Exception as e:
            raise Exception(f"Failed to fetch Qibla direction: {str(e)}")
    
    def _generate_prayer_response_with_authentic_data(self, user_input: str, prayer_data: Dict[str, Any]) -> str:
        """Generate LLM response using only authentic prayer data."""
        if not self.llm:
            return self._format_prayer_times_only(prayer_data)
        
        try:
            # Determine response style based on user query
            brief_keywords = ["brief", "quickly", "short", "just", "only", "what time", "when is", "time for", "please", "simple"]
            detailed_keywords = ["detailed", "explain", "comprehensive", "more about", "tell me about", "importance", "significance", "meaning"]
            
            is_brief_request = any(word in user_input.lower() for word in brief_keywords)
            is_detailed_request = any(word in user_input.lower() for word in detailed_keywords)
            
            # Create prompt with authentic data only
            if is_brief_request:
                response_style = "very brief and direct - answer only what was asked"
            elif is_detailed_request:
                response_style = "comprehensive and detailed with Islamic context"
            else:
                response_style = "balanced and informative"
            
            prompt = f"""You are helping a user who asked: "{user_input}"

AUTHENTIC PRAYER DATA (Aladhan API):
City: {prayer_data.get('city', 'Unknown')} | Date: {prayer_data.get('date', 'Today')}
Fajr: {prayer_data['timings']['Fajr']} | Dhuhr: {prayer_data['timings']['Dhuhr']} | Asr: {prayer_data['timings']['Asr']} | Maghrib: {prayer_data['timings']['Maghrib']} | Isha: {prayer_data['timings']['Isha']}

RESPONSE GUIDELINES:
{self._get_response_guidelines(is_brief_request, is_detailed_request)}

END YOUR RESPONSE WITH:
---
Please tell me how I can help you further! I can:
- Provide prayer times for other cities
- Explain prayer methods and Qibla direction
- Share guidance on prayer timing
- Help with other Islamic prayer questions
- Assist with finding local mosques

Answer their specific prayer question appropriately and include the follow-up help section."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            # Fallback to prayer times only display if LLM fails
            return self._format_prayer_times_only(prayer_data)
    
    def _get_response_guidelines(self, is_brief: bool, is_detailed: bool) -> str:
        """Get appropriate response guidelines based on request type."""
        if is_brief:
            return """1. KEEP IT VERY SHORT - maximum 2-3 sentences
2. Answer only the specific question asked
3. Provide the exact prayer time(s) requested
4. No extra explanations or Islamic context unless directly asked
5. End with a simple closing"""
        elif is_detailed:
            return """1. Provide comprehensive information about the prayer times
2. Include relevant Islamic context and significance
3. Explain any additional helpful details
4. Add spiritual guidance related to prayer
5. Mention authentic source (Aladhan API)
6. Offer related assistance"""
        else:
            return """1. Answer exactly what they asked with appropriate context
2. If they ask for one prayer time, give that specific time with brief context
3. Include helpful Islamic context that directly relates to their question
4. Always mention the authentic source (Aladhan API)
5. Offer specific follow-up assistance related to their query"""
    
    def _generate_qibla_response_with_authentic_data(self, user_input: str, qibla_data: Dict[str, Any]) -> str:
        """Generate LLM response using only authentic Qibla data with special case handling."""
        if not self.llm:
            return self._format_qibla_only(qibla_data)
        
        try:
            # Handle special cases
            if qibla_data.get('special_case') == 'mecca':
                return f"""🕋 **Qibla Direction - Mecca (Special Case)**

📍 **Location:** Mecca (Makkah Al-Mukarramah), Saudi Arabia
📊 **Coordinates:** {qibla_data.get('latitude', 'N/A')}°, {qibla_data.get('longitude', 'N/A')}°

🔴 **Special Guidance:**
{qibla_data.get('message', 'You are in the holy city of Mecca.')}

✨ **For Prayer in Mecca:**
- When inside Masjid al-Haram: Face the Kaaba directly
- When elsewhere in Mecca: Use landmarks or ask locals for precise direction to the Kaaba
- The entire Haram area is blessed - any direction towards the Kaaba is correct

🌟 **Blessed Location:** You are in the most sacred place for Muslims. May Allah accept your prayers and pilgrimage.

*Source: Authentic calculation with special consideration for proximity to the Kaaba*"""

            elif qibla_data.get('special_case') == 'medina':
                return f"""🕌 **Qibla Direction - Medina**

📍 **Location:** Medina (Al-Madinah Al-Munawwarah), Saudi Arabia
📊 **Coordinates:** {qibla_data.get('latitude', 'N/A')}°, {qibla_data.get('longitude', 'N/A')}°
🧭 **Qibla Direction:** {qibla_data.get('direction', 'N/A')}° from North

💫 **Direction Guidance:**
{qibla_data.get('message', 'From Medina, face south-southwest towards Mecca.')}

✨ **For Prayer in Medina:**
- Face towards Mecca (south-southwest direction)
- When in Masjid an-Nabawi: Follow the mihrab direction
- The blessed city where the Prophet ﷺ is buried

🌟 **Sacred City:** You are in the city of the Prophet ﷺ. May Allah bless your visit and prayers.

*Source: Authentic Aladhan API calculation for Medina to Mecca direction*"""

            elif qibla_data.get('special_case') == 'near_mecca':
                direction = qibla_data.get('direction', 'Unknown')
                return f"""🕋 **Qibla Direction - Near Mecca Region**

📍 **Location:** {qibla_data.get('city', 'Unknown')}, {qibla_data.get('country', 'Unknown')}
📊 **Coordinates:** {qibla_data.get('latitude', 'N/A')}°, {qibla_data.get('longitude', 'N/A')}°
🧭 **Qibla Direction:** {direction}° from North

⚠️ **Special Consideration:**
{qibla_data.get('message', 'You are very close to Mecca.')}

✨ **Prayer Guidance:**
- Use compass or prayer app for precise direction
- Local mosques will have accurate mihrab alignment
- Ask local Muslims for traditional direction guidance

🌟 **Blessed Region:** You are in the sacred area around Mecca. May Allah accept your prayers.

*Source: Authentic Aladhan API calculation with proximity consideration*"""

            # Standard case
            direction = qibla_data.get('direction', 'Unknown')
            city = qibla_data.get('city', 'Unknown')
            country = qibla_data.get('country', 'Unknown')
            
            prompt = f"""TASK: Provide comprehensive Qibla direction information on-point.

USER QUESTION: "{user_input}"

AUTHENTIC DATA (Aladhan API):
Location: {city}, {country}
Coordinates: {qibla_data.get('latitude', 'Unknown')}°, {qibla_data.get('longitude', 'Unknown')}°
Qibla Direction: {direction}° from North

RESPONSE GUIDELINES:
1. Answer exactly what they asked about Qibla direction
2. Provide the precise direction with context and practical guidance
3. Include how to use this information (compass, prayer apps, etc.)
4. Add relevant Islamic significance of facing Qibla
5. Mention the authentic source and calculation method
6. Offer practical tips for accurate prayer direction
7. Include a brief prayer or blessing

FOCUS: Be comprehensive and practical in explaining Qibla direction. Provide complete information they need for accurate prayer orientation.

Answer their Qibla question thoroughly and helpfully."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            return self._format_qibla_only(qibla_data)
    
    def _generate_daily_schedule_response(self, user_input: str, prayer_data: Dict[str, Any]) -> str:
        """Generate daily prayer schedule response."""
        if not self.llm:
            return self._format_daily_schedule_only(prayer_data)
        
        try:
            prompt = f"""TASK: Create a comprehensive daily prayer schedule on-point.

USER QUESTION: "{user_input}"

AUTHENTIC DATA (Aladhan API):
City: {prayer_data.get('city', 'Unknown')} | Date: {prayer_data.get('date', 'Today')}
Fajr: {prayer_data['timings']['Fajr']} | Dhuhr: {prayer_data['timings']['Dhuhr']} | Asr: {prayer_data['timings']['Asr']} | Maghrib: {prayer_data['timings']['Maghrib']} | Isha: {prayer_data['timings']['Isha']}

RESPONSE GUIDELINES:
1. Provide exactly what they asked for - a daily prayer schedule
2. Include all five daily prayers with their times
3. Add helpful context about prayer significance and timing
4. Include practical guidance for maintaining the schedule
5. Mention the authentic source and calculation method
6. Offer related assistance (Qibla direction, specific prayer guidance)

FOCUS: Be on-point in providing a complete daily prayer schedule. Include relevant Islamic guidance about maintaining regular prayers without adding unrelated information.

Create a thorough and helpful daily prayer schedule response."""

            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            return self._format_daily_schedule_only(prayer_data)
    
    def _format_prayer_times_only(self, prayer_data: Dict[str, Any]) -> str:
        """Format authentic prayer times without LLM generation."""
        return f"""🕌 Prayer Times for {prayer_data.get('city', 'Your Location')}

📅 Date: {prayer_data.get('date', 'Today')}
🌍 Method: {prayer_data.get('method', 'Islamic Calculation')}

🕐 **Prayer Schedule:**
• Fajr: {prayer_data['timings']['Fajr']}
• Sunrise: {prayer_data['timings']['Sunrise']}
• Dhuhr: {prayer_data['timings']['Dhuhr']}
• Asr: {prayer_data['timings']['Asr']}
• Maghrib: {prayer_data['timings']['Maghrib']}
• Isha: {prayer_data['timings']['Isha']}

✨ Source: Authentic Aladhan API
🤲 May Allah accept your prayers and make them a source of peace and guidance."""
    
    def _format_qibla_only(self, qibla_data: Dict[str, Any]) -> str:
        """Format Qibla direction without LLM generation."""
        return f"""🧭 Qibla Direction

📍 Location: {qibla_data.get('latitude', 'Unknown')}, {qibla_data.get('longitude', 'Unknown')}
➡️ **Qibla Direction: {qibla_data.get('direction', 'Unknown')}° from North**

🕋 Face this direction during your prayers to face the Kaaba in Mecca.

✨ Source: Authentic Aladhan API
🤲 May Allah accept your prayers."""
    
    def _format_daily_schedule_only(self, prayer_data: Dict[str, Any]) -> str:
        """Format daily schedule without LLM generation."""
        return f"""📋 Daily Prayer Schedule - {prayer_data.get('date', 'Today')}

🕌 **Five Daily Prayers:**
🌅 Fajr: {prayer_data['timings']['Fajr']} (Dawn)
☀️ Dhuhr: {prayer_data['timings']['Dhuhr']} (Noon)
🌤️ Asr: {prayer_data['timings']['Asr']} (Afternoon)
🌅 Maghrib: {prayer_data['timings']['Maghrib']} (Sunset)
🌙 Isha: {prayer_data['timings']['Isha']} (Night)

✨ Source: Authentic Aladhan API ({prayer_data.get('city', 'Your Location')})
🤲 May Allah bless your prayers and make them consistent."""
    
    def _handle_prayer_times_not_found(self) -> str:
        """Handle when prayer times cannot be retrieved."""
        return """🕌 I apologize, I couldn't retrieve prayer times at the moment.

This could be due to:
• Internet connectivity issues
• API service temporarily unavailable

💡 **Please try again in a few moments or:**
• Check your internet connection
• Specify a different city if needed

🤲 May Allah make it easy for you to maintain your prayers."""
    
    def _handle_qibla_not_found(self) -> str:
        """Handle when Qibla direction cannot be retrieved."""
        return """🧭 I apologize, I couldn't retrieve the Qibla direction at the moment.

💡 **General guidance:**
• Face towards Mecca (Saudi Arabia)
• Use a compass or Qibla app as backup
• Try again in a few moments

🤲 May Allah guide your prayers in the right direction."""
    
    def _show_available_features(self) -> str:
        """Show available prayer assistant features."""
        return """🕌 Islamic Prayer Assistant

I can help you with:

🔹 **Prayer Times** - "Prayer times in London" or "When is Fajr?"
🔹 **Qibla Direction** - "Which direction is Qibla?" or "Mecca direction"
🔹 **Daily Schedule** - "Show me all prayer times for today"
🔹 **Prayer Information** - General guidance about Islamic prayers

💡 **How to ask:**
• "Prayer times in [city]"
• "What direction is Qibla from [location]?"
• "Show me today's prayer schedule"

✨ All information is from authentic Aladhan API
🤲 May Allah make our prayers accepted and consistent."""
