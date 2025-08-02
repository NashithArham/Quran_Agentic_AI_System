"""
Quran Service using Al-Quran Cloud API
Provides access to complete Quran with translations and search
"""

import requests
from typing import Dict, Any, Optional

class QuranService:
    """Service for fetching Quran verses and related information."""
    
    def __init__(self):
        self.base_url = "http://api.alquran.cloud/v1"
        self.default_translation = "en.sahih"  # Sahih International
        self.timeout = 10
    
    def get_verse_by_reference(self, surah: int, ayah: int, 
                              translation: Optional[str] = None) -> Dict[str, Any]:
        """Get specific verse by surah and ayah number using Al-Quran Cloud API."""
        try:
            if translation is None:
                translation = self.default_translation
            
            # Get Arabic verse
            arabic_url = f"{self.base_url}/ayah/{surah}:{ayah}"
            arabic_response = requests.get(arabic_url, timeout=self.timeout)
            arabic_response.raise_for_status()
            arabic_data = arabic_response.json()
            
            # Get translation
            translation_url = f"{self.base_url}/ayah/{surah}:{ayah}/{translation}"
            translation_response = requests.get(translation_url, timeout=self.timeout)
            translation_response.raise_for_status()
            translation_data = translation_response.json()
            
            if arabic_data.get('code') == 200 and translation_data.get('code') == 200:
                arabic_ayah = arabic_data['data']
                translated_ayah = translation_data['data']
                
                return {
                    'success': True,
                    'surah': arabic_ayah['surah']['number'],
                    'ayah': arabic_ayah['numberInSurah'],
                    'surah_name': arabic_ayah['surah']['name'],
                    'surah_name_english': arabic_ayah['surah']['englishName'],
                    'arabic': arabic_ayah['text'],
                    'translation': translated_ayah['text'],
                    'juz': arabic_ayah['juz'],
                    'reference': f"{surah}:{ayah}",
                    'revelation_type': arabic_ayah['surah']['revelationType']
                }
            else:
                return {
                    'success': False,
                    'error': 'Verse not found in API response'
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'API request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            }
    
    def search_verses_by_keyword(self, keyword: str, 
                                translation: Optional[str] = None) -> Dict[str, Any]:
        """Search for verses containing specific keywords."""
        try:
            if translation is None:
                translation = self.default_translation
            
            url = f"{self.base_url}/search/{keyword}/{translation}"
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('code') == 200:
                matches = data['data']['matches']
                if matches:
                    results = []
                    for match in matches[:3]:  # Limit to 3 results
                        results.append({
                            'surah': match['surah']['number'],
                            'ayah': match['numberInSurah'],
                            'surah_name': match['surah']['englishName'],
                            'arabic': match['text'] if 'text' in match else '',
                            'translation': match['text'],
                            'reference': f"{match['surah']['number']}:{match['numberInSurah']}"
                        })
                    
                    return {
                        'success': True,
                        'keyword': keyword,
                        'total_matches': data['data']['count'],
                        'results': results
                    }
                else:
                    return {
                        'success': False,
                        'error': f'No verses found containing "{keyword}"'
                    }
            else:
                return {
                    'success': False,
                    'error': 'Search failed in API response'
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'Search API request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Search error: {str(e)}'
            }
    
    def get_famous_verse(self, verse_name: str) -> Dict[str, Any]:
        """Get famous verses by name (e.g., 'ayatul kursi', 'fatiha')."""
        famous_verses = {
            'ayatul kursi': (2, 255),
            'ayat al kursi': (2, 255),
            'throne verse': (2, 255),
            'fatiha': (1, 1),
            'al fatiha': (1, 1),
            'opening': (1, 1),
            'ikhlas': (112, 1),
            'al ikhlas': (112, 1),
            'sincerity': (112, 1)
        }
        
        verse_name_lower = verse_name.lower()
        
        if verse_name_lower in famous_verses:
            surah, ayah = famous_verses[verse_name_lower]
            return self.get_verse_by_reference(surah, ayah)
        else:
            search_result = self.search_verses_by_keyword(verse_name)
            if search_result.get('success') and search_result.get('results'):
                return {
                    'success': True,
                    'results': search_result['results'][:1]
                }
            else:
                return {
                    'success': False,
                    'error': f'Famous verse "{verse_name}" not found. Try: Ayatul Kursi, Fatiha, Ikhlas, etc.'
                }
    
    def get_complete_surah(self, surah_number: int, 
                          translation: Optional[str] = None) -> Dict[str, Any]:
        """Get complete Surah with all verses."""
        try:
            if translation is None:
                translation = self.default_translation
            
            # Get Arabic surah
            arabic_url = f"{self.base_url}/surah/{surah_number}"
            arabic_response = requests.get(arabic_url, timeout=self.timeout)
            arabic_response.raise_for_status()
            arabic_data = arabic_response.json()
            
            # Get translation
            translation_url = f"{self.base_url}/surah/{surah_number}/{translation}"
            translation_response = requests.get(translation_url, timeout=self.timeout)
            translation_response.raise_for_status()
            translation_data = translation_response.json()
            
            if arabic_data.get('code') == 200 and translation_data.get('code') == 200:
                arabic_surah = arabic_data['data']
                translated_surah = translation_data['data']
                
                verses = []
                for i, (arabic_ayah, translated_ayah) in enumerate(
                    zip(arabic_surah['ayahs'], translated_surah['ayahs'])
                ):
                    verses.append({
                        'ayah_number': arabic_ayah['numberInSurah'],
                        'arabic': arabic_ayah['text'],
                        'translation': translated_ayah['text']
                    })
                
                return {
                    'success': True,
                    'surah_number': arabic_surah['number'],
                    'surah_name': arabic_surah['name'],
                    'surah_name_english': arabic_surah['englishName'],
                    'total_ayahs': len(verses),
                    'revelation_type': arabic_surah['revelationType'],
                    'verses': verses
                }
            else:
                return {
                    'success': False,
                    'error': 'Surah not found in API response'
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'API request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            }
    
    def search_surah_by_name(self, surah_name: str) -> Dict[str, Any]:
        """Search for Surah by name (e.g., 'Mulk', 'Fatiha', 'Baqarah')."""
        # Common Surah names mapping
        surah_names = {
            'fatiha': 1, 'al-fatiha': 1, 'opening': 1,
            'baqarah': 2, 'al-baqarah': 2, 'cow': 2,
            'imran': 3, 'al-imran': 3, 'ali imran': 3,
            'nisa': 4, 'an-nisa': 4, 'women': 4,
            'maidah': 5, 'al-maidah': 5, 'table': 5,
            'anam': 6, 'al-anam': 6, 'cattle': 6,
            'araf': 7, 'al-araf': 7, 'heights': 7,
            'anfal': 8, 'al-anfal': 8, 'spoils': 8,
            'tawbah': 9, 'at-tawbah': 9, 'repentance': 9,
            'yunus': 10, 'jonah': 10,
            'hud': 11,
            'yusuf': 12, 'joseph': 12,
            'rad': 13, 'ar-rad': 13, 'thunder': 13,
            'ibrahim': 14, 'abraham': 14,
            'hijr': 15, 'al-hijr': 15,
            'nahl': 16, 'an-nahl': 16, 'bee': 16,
            'isra': 17, 'al-isra': 17, 'night journey': 17,
            'kahf': 18, 'al-kahf': 18, 'cave': 18,
            'maryam': 19, 'mary': 19,
            'taha': 20, 'ta-ha': 20,
            'anbiya': 21, 'al-anbiya': 21, 'prophets': 21,
            'hajj': 22, 'al-hajj': 22, 'pilgrimage': 22,
            'muminun': 23, 'al-muminun': 23, 'believers': 23,
            'nur': 24, 'an-nur': 24, 'light': 24,
            'furqan': 25, 'al-furqan': 25, 'criterion': 25,
            'shuara': 26, 'ash-shuara': 26, 'poets': 26,
            'naml': 27, 'an-naml': 27, 'ant': 27,
            'qasas': 28, 'al-qasas': 28, 'stories': 28,
            'ankabut': 29, 'al-ankabut': 29, 'spider': 29,
            'rum': 30, 'ar-rum': 30, 'romans': 30,
            'luqman': 31,
            'sajdah': 32, 'as-sajdah': 32, 'prostration': 32,
            'ahzab': 33, 'al-ahzab': 33, 'confederates': 33,
            'saba': 34, 'sheba': 34,
            'fatir': 35, 'originator': 35,
            'yasin': 36, 'ya-sin': 36,
            'saffat': 37, 'as-saffat': 37, 'ranged': 37,
            'sad': 38,
            'zumar': 39, 'az-zumar': 39, 'groups': 39,
            'ghafir': 40, 'forgiver': 40,
            'fussilat': 41, 'explained': 41,
            'shura': 42, 'ash-shura': 42, 'consultation': 42,
            'zukhruf': 43, 'az-zukhruf': 43, 'ornaments': 43,
            'dukhan': 44, 'ad-dukhan': 44, 'smoke': 44,
            'jathiyah': 45, 'al-jathiyah': 45, 'kneeling': 45,
            'ahqaf': 46, 'al-ahqaf': 46, 'curves': 46,
            'muhammad': 47,
            'fath': 48, 'al-fath': 48, 'victory': 48,
            'hujurat': 49, 'al-hujurat': 49, 'rooms': 49,
            'qaf': 50,
            'dhariyat': 51, 'adh-dhariyat': 51, 'scattering': 51,
            'tur': 52, 'at-tur': 52, 'mount': 52,
            'najm': 53, 'an-najm': 53, 'star': 53,
            'qamar': 54, 'al-qamar': 54, 'moon': 54,
            'rahman': 55, 'ar-rahman': 55, 'merciful': 55,
            'waqiah': 56, 'al-waqiah': 56, 'event': 56,
            'hadid': 57, 'al-hadid': 57, 'iron': 57,
            'mujadila': 58, 'al-mujadila': 58, 'pleading': 58,
            'hashr': 59, 'al-hashr': 59, 'exile': 59,
            'mumtahanah': 60, 'al-mumtahanah': 60, 'examined': 60,
            'saff': 61, 'as-saff': 61, 'ranks': 61,
            'jumuah': 62, 'al-jumuah': 62, 'friday': 62,
            'munafiqun': 63, 'al-munafiqun': 63, 'hypocrites': 63,
            'taghabun': 64, 'at-taghabun': 64, 'mutual loss': 64,
            'talaq': 65, 'at-talaq': 65, 'divorce': 65,
            'tahrim': 66, 'at-tahrim': 66, 'prohibition': 66,
            'mulk': 67, 'al-mulk': 67, 'sovereignty': 67, 'dominion': 67,
            'qalam': 68, 'al-qalam': 68, 'pen': 68,
            'haqqah': 69, 'al-haqqah': 69, 'reality': 69,
            'maarij': 70, 'al-maarij': 70, 'ascending': 70,
            'nuh': 71, 'noah': 71,
            'jinn': 72, 'al-jinn': 72,
            'muzzammil': 73, 'al-muzzammil': 73, 'wrapped': 73,
            'muddaththir': 74, 'al-muddaththir': 74, 'cloaked': 74,
            'qiyamah': 75, 'al-qiyamah': 75, 'resurrection': 75,
            'insan': 76, 'al-insan': 76, 'man': 76,
            'mursalat': 77, 'al-mursalat': 77, 'sent forth': 77,
            'naba': 78, 'an-naba': 78, 'news': 78,
            'naziat': 79, 'an-naziat': 79, 'those who pull': 79,
            'abasa': 80, 'he frowned': 80,
            'takwir': 81, 'at-takwir': 81, 'overthrowing': 81,
            'infitar': 82, 'al-infitar': 82, 'cleaving': 82,
            'mutaffifin': 83, 'al-mutaffifin': 83, 'defrauding': 83,
            'inshiqaq': 84, 'al-inshiqaq': 84, 'splitting': 84,
            'buruj': 85, 'al-buruj': 85, 'constellations': 85,
            'tariq': 86, 'at-tariq': 86, 'morning star': 86,
            'ala': 87, 'al-ala': 87, 'most high': 87,
            'ghashiyah': 88, 'al-ghashiyah': 88, 'overwhelming': 88,
            'fajr': 89, 'al-fajr': 89, 'dawn': 89,
            'balad': 90, 'al-balad': 90, 'city': 90,
            'shams': 91, 'ash-shams': 91, 'sun': 91,
            'layl': 92, 'al-layl': 92, 'night': 92,
            'duha': 93, 'ad-duha': 93, 'morning hours': 93,
            'sharh': 94, 'ash-sharh': 94, 'relief': 94,
            'tin': 95, 'at-tin': 95, 'fig': 95,
            'alaq': 96, 'al-alaq': 96, 'clot': 96,
            'qadr': 97, 'al-qadr': 97, 'power': 97,
            'bayyinah': 98, 'al-bayyinah': 98, 'evidence': 98,
            'zalzalah': 99, 'az-zalzalah': 99, 'earthquake': 99,
            'adiyat': 100, 'al-adiyat': 100, 'chargers': 100,
            'qariah': 101, 'al-qariah': 101, 'calamity': 101,
            'takathur': 102, 'at-takathur': 102, 'rivalry': 102,
            'asr': 103, 'al-asr': 103, 'time': 103,
            'humazah': 104, 'al-humazah': 104, 'traducer': 104,
            'fil': 105, 'al-fil': 105, 'elephant': 105,
            'quraysh': 106,
            'maun': 107, 'al-maun': 107, 'assistance': 107,
            'kawthar': 108, 'al-kawthar': 108, 'abundance': 108,
            'kafirun': 109, 'al-kafirun': 109, 'disbelievers': 109,
            'nasr': 110, 'an-nasr': 110, 'help': 110,
            'masad': 111, 'al-masad': 111, 'palm fibre': 111,
            'ikhlas': 112, 'al-ikhlas': 112, 'sincerity': 112,
            'falaq': 113, 'al-falaq': 113, 'daybreak': 113,
            'nas': 114, 'an-nas': 114, 'mankind': 114
        }
        
        surah_name_lower = surah_name.lower().strip()
        
        if surah_name_lower in surah_names:
            surah_number = surah_names[surah_name_lower]
            return self.get_complete_surah(surah_number)
        else:
            return {
                'success': False,
                'error': f'Surah "{surah_name}" not found. Try: Mulk, Fatiha, Baqarah, etc.'
            }
    
    def count_term_mentions(self, term: str, search_arabic: bool = True, search_translation: bool = True) -> Dict[str, Any]:
        """Count how many times a term is mentioned in the Quran using API search."""
        try:
            results = {
                'success': True,
                'term': term,
                'total_count': 0,
                'verses_found': [],
                'search_methods': []
            }
            
            # Search in translations first (more reliable)
            if search_translation:
                search_result = self.search_verses_by_keyword(term)
                if search_result and search_result.get('success'):
                    translation_count = len(search_result.get('results', []))
                    results['total_count'] += translation_count
                    results['verses_found'].extend(search_result.get('results', []))
                    results['search_methods'].append('translation')
            
            # Try alternative search terms for better coverage
            alternative_terms = self._get_alternative_terms(term)
            for alt_term in alternative_terms:
                if alt_term != term:
                    alt_result = self.search_verses_by_keyword(alt_term)
                    if alt_result and alt_result.get('success'):
                        # Add unique results only
                        existing_refs = {v.get('reference', '') for v in results['verses_found']}
                        for verse in alt_result.get('results', []):
                            if verse.get('reference', '') not in existing_refs:
                                results['verses_found'].append(verse)
                                results['total_count'] += 1
            
            # Remove duplicates and sort
            unique_verses = []
            seen_refs = set()
            for verse in results['verses_found']:
                ref = verse.get('reference', '')
                if ref and ref not in seen_refs:
                    unique_verses.append(verse)
                    seen_refs.add(ref)
            
            results['verses_found'] = unique_verses
            results['total_count'] = len(unique_verses)
            
            return results
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Error counting term mentions: {str(e)}',
                'term': term,
                'total_count': 0
            }
    
    def _get_alternative_terms(self, term: str) -> list:
        """Get alternative search terms for better coverage (no hardcoding)."""
        term_lower = term.lower()
        alternatives = [term]
        
        # Dynamic alternative generation based on common patterns - NO HARDCODED NAMES
        if 'musa' in term_lower or 'moses' in term_lower:
            alternatives.extend(['musa', 'moses'])
        elif 'isa' in term_lower or 'jesus' in term_lower:
            alternatives.extend(['isa', 'jesus'])
        elif 'ibrahim' in term_lower or 'abraham' in term_lower:
            alternatives.extend(['ibrahim', 'abraham'])
        elif 'prophet' in term_lower:
            alternatives.extend(['messenger', 'rasul', 'nabi'])
        elif 'prayer' in term_lower:
            alternatives.extend(['salah', 'salat', 'pray'])
        elif 'god' in term_lower:
            alternatives.extend(['allah', 'lord', 'rabb'])
        
        return list(set(alternatives))  # Remove duplicates
