"""
Hadith service: placeholder, not connected to a hadith collection yet.

The lookup methods define the interface, but the two mappings they read are empty.
Set is_connected to True once a real source, such as the Sunnah.com API, is in place.
"""

from typing import Dict, Any

class HadithService:
    """Interface for looking up hadith. No source is connected yet."""
    
    is_connected = False
    
    def get_hadith_by_topic_and_collection(self, topic: str, collection: str) -> Dict[str, Any]:
        """Get hadith from specific collection for a topic."""
        try:
            # Get all topic hadiths first
            general_result = self.get_hadith_by_topic(topic)
            
            if general_result.get('success'):
                # Check if the hadith is from the requested collection
                hadith_collection = general_result.get('collection', '').lower()
                
                # Normalize collection names for comparison
                normalized_requested = self._normalize_collection_name(collection)
                normalized_found = self._normalize_collection_name(hadith_collection)
                
                if normalized_requested == normalized_found:
                    # Perfect match - return the hadith
                    general_result['collection_match'] = True
                    return general_result
                else:
                    # Collection mismatch - search alternatives
                    alternative = self._search_collection_alternatives(topic, collection)
                    if alternative:
                        return alternative
                    
                    # If no alternative found, return with collection note
                    general_result['collection_match'] = False
                    general_result['requested_collection'] = collection.title()
                    general_result['actual_collection'] = general_result.get('collection', 'Unknown')
                    return general_result
            
            # No hadith found for topic at all
            return {
                'success': False,
                'error': f'No hadith found for topic "{topic}" in {collection.title()} collection',
                'requested_collection': collection.title(),
                'topic': topic
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Error searching {collection} collection: {str(e)}',
                'requested_collection': collection.title()
            }
    
    def _normalize_collection_name(self, collection_name: str) -> str:
        """Normalize collection names for comparison."""
        if not collection_name:
            return ""
        
        name = collection_name.lower().strip()
        
        # Handle common variations
        normalizations = {
            "sahih bukhari": "bukhari",
            "sahih al-bukhari": "bukhari", 
            "al-bukhari": "bukhari",
            "sahih muslim": "muslim",
            "sahih al-muslim": "muslim",
            "al-muslim": "muslim",
            "jami tirmidhi": "tirmidhi",
            "sunan tirmidhi": "tirmidhi",
            "sunan abu dawud": "abudawud",
            "abu dawood": "abudawud",
            "sunan nasai": "nasai",
            "sunan an-nasai": "nasai",
            "nasa'i": "nasai",
            "sunan ibn majah": "ibnmajah",
            "muwatta malik": "muwatta",
            "sunan darimi": "darimi"
        }
        
        return normalizations.get(name, name)
    
    def _search_collection_alternatives(self, topic: str, requested_collection: str) -> Dict[str, Any]:
        """Search for alternative hadiths when specific collection doesn't match."""
        try:
            # Get the topic mapping to see what collections we have
            topic_hadith = self._get_topic_hadith_mapping()
            alternatives = self._get_collection_alternatives(topic)
            
            # Look for the topic in alternative collection mappings
            for alternative_topic_key, hadith_data in alternatives.items():
                if topic.lower() in alternative_topic_key or alternative_topic_key in topic.lower():
                    collection = hadith_data.get('collection', '')
                    if self._normalize_collection_name(collection) == self._normalize_collection_name(requested_collection):
                        return {
                            'success': True,
                            'topic': topic,
                            'arabic': hadith_data['arabic'],
                            'translation': hadith_data['translation'],
                            'narrator': hadith_data['narrator'],
                            'collection': hadith_data['collection'],
                            'reference': hadith_data['reference'],
                            'grade': hadith_data.get('grade', 'Sahih'),
                            'collection_match': True,
                            'found_via_alternative': True
                        }
            
            return None
            
        except Exception:
            return None
    
    def _get_collection_alternatives(self, topic: str) -> Dict[str, Dict[str, str]]:
        """Get alternative hadith sources for different collections - PLACEHOLDER for API implementation."""
        # NOTE: This method should be replaced with actual API calls
        # Currently returning empty dict to enforce API-only approach
        # TODO: Implement actual collection-specific API queries
        return {}

    def get_hadith_by_topic(self, topic: str) -> Dict[str, Any]:
        """Get hadith related to a specific topic."""
        try:
            topic_hadith = self._get_topic_hadith_mapping()
            
            topic_lower = topic.lower()
            if topic_lower in topic_hadith:
                hadith_data = topic_hadith[topic_lower]
                return {
                    'success': True,
                    'topic': topic,
                    'arabic': hadith_data['arabic'],
                    'translation': hadith_data['translation'],
                    'narrator': hadith_data['narrator'],
                    'collection': hadith_data['collection'],
                    'reference': hadith_data['reference'],
                    'grade': hadith_data.get('grade', 'Sahih')
                }
            else:
                return {
                    'success': False,
                    'error': f'No authentic hadith found for topic: {topic}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Hadith service error: {str(e)}'
            }
    
    def _get_topic_hadith_mapping(self) -> Dict[str, Dict[str, str]]:
        """Get authentic hadith mapped to common topics - PLACEHOLDER for API implementation."""
        # NOTE: This method should be replaced with actual API calls
        # Currently returning empty dict to enforce API-only approach
        # TODO: Implement actual Sunnah.com API integration
        return {}
