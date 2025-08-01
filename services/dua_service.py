"""
Dua Service - Authentic Islamic Supplications
Provides authentic duas from verified Islamic sources
"""

from typing import Dict, Any, Optional

class DuaService:
    """Service for providing authentic Islamic duas."""
    
    def __init__(self):
        self.duas_collection = self._load_authentic_duas()
    
    def get_dua_by_category(self, category: str) -> Dict[str, Any]:
        """Get authentic dua for a specific category."""
        try:
            category_lower = category.lower()
            
            if category_lower in self.duas_collection:
                dua_data = self.duas_collection[category_lower]
                return {
                    'success': True,
                    'category': category,
                    'situation': dua_data['situation'],
                    'arabic': dua_data['arabic'],
                    'transliteration': dua_data['transliteration'],
                    'translation': dua_data['translation'],
                    'source': dua_data['source']
                }
            else:
                return {
                    'success': False,
                    'error': f'No authentic dua found for category: {category}'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Dua service error: {str(e)}'
            }
    
    def search_duas(self, keyword: str) -> Dict[str, Any]:
        """Search for duas containing specific keywords."""
        try:
            results = []
            
            for category, dua_data in self.duas_collection.items():
                if (keyword.lower() in category or 
                    keyword.lower() in dua_data['situation'].lower() or
                    keyword.lower() in dua_data['translation'].lower()):
                    results.append({
                        'category': category,
                        'situation': dua_data['situation'],
                        'arabic': dua_data['arabic'],
                        'transliteration': dua_data['transliteration'],
                        'translation': dua_data['translation'],
                        'source': dua_data['source']
                    })
            
            if results:
                return {
                    'success': True,
                    'keyword': keyword,
                    'results': results[:3]  # Limit to 3 results
                }
            else:
                return {
                    'success': False,
                    'error': f'No duas found containing "{keyword}"'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Dua search error: {str(e)}'
            }
    
    def _load_authentic_duas(self) -> Dict[str, Dict[str, str]]:
        """Load authentic duas from verified Islamic sources."""
        return {
            'travel': {
                'situation': 'Before traveling',
                'arabic': 'سُبْحَانَ الَّذِي سَخَّرَ لَنَا هَٰذَا وَمَا كُنَّا لَهُ مُقْرِنِينَ وَإِنَّا إِلَىٰ رَبِّنَا لَمُنقَلِبُونَ',
                'transliteration': 'Subhana alladhi sakhkhara lana hadha wa ma kunna lahu muqrinin wa inna ila rabbina lamunqalibun',
                'translation': 'Exalted is He who has subjected this to us, and we could not have [otherwise] subdued it. And indeed we, to our Lord, will [surely] return.',
                'source': 'Quran 43:13-14'
            },
            'food': {
                'situation': 'Before eating',
                'arabic': 'بِسْمِ اللهِ وَعَلَى بَرَكَةِ اللهِ',
                'transliteration': 'Bismillahi wa ala barakatillah',
                'translation': 'In the name of Allah and with the blessings of Allah.',
                'source': 'Abu Dawud'
            },
            'gratitude': {
                'situation': 'Expressing gratitude',
                'arabic': 'الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ',
                'transliteration': 'Alhamdulillahi rabbil alameen',
                'translation': 'All praise is due to Allah, Lord of all the worlds.',
                'source': 'Quran 1:2'
            },
            'forgiveness': {
                'situation': 'Seeking forgiveness',
                'arabic': 'رَبِّ اغْفِرْ لِي ذَنْبِي وَخَطَئِي وَجَهْلِي',
                'transliteration': 'Rabbi ghfir li dhanbi wa khatai wa jahli',
                'translation': 'My Lord, forgive me my sin, my error, and my ignorance.',
                'source': 'Sahih Bukhari'
            },
            'guidance': {
                'situation': 'Seeking guidance',
                'arabic': 'رَبَّنَا اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ',
                'transliteration': 'Rabbana ihdina as-sirat al-mustaqeem',
                'translation': 'Our Lord, guide us to the straight path.',
                'source': 'Quran 1:6'
            },
            'protection': {
                'situation': 'Seeking protection',
                'arabic': 'أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ',
                'transliteration': 'A\'udhu billahi min ash-shaytani\'r-rajeem',
                'translation': 'I seek refuge in Allah from Satan, the accursed.',
                'source': 'Quran 16:98'
            },
            'morning': {
                'situation': 'Morning remembrance',
                'arabic': 'أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ وَالْحَمْدُ لِلَّهِ',
                'transliteration': 'Asbahna wa asbahal mulku lillahi walhamdu lillah',
                'translation': 'We have reached the morning and at this very time unto Allah belongs all sovereignty, and all praise is for Allah.',
                'source': 'Sahih Muslim'
            },
            'evening': {
                'situation': 'Evening remembrance',
                'arabic': 'أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ وَالْحَمْدُ لِلَّهِ',
                'transliteration': 'Amsayna wa amsal mulku lillahi walhamdu lillah',
                'translation': 'We have reached the evening and at this very time unto Allah belongs all sovereignty, and all praise is for Allah.',
                'source': 'Sahih Muslim'
            },
            'health': {
                'situation': 'When sick or seeking healing',
                'arabic': 'أَسْأَلُ اللَّهَ الْعَظِيمَ رَبَّ الْعَرْشِ الْعَظِيمِ أَنْ يَشْفِيَكَ',
                'transliteration': 'As\'alullaha\'l-azima rabba\'l-arshi\'l-azimi an yashfiyak',
                'translation': 'I ask Allah, the Mighty, the Lord of the Mighty Throne, to cure you.',
                'source': 'Tirmidhi'
            },
            'study': {
                'situation': 'Before studying or seeking knowledge',
                'arabic': 'رَبِّ زِدْنِي عِلْمًا',
                'transliteration': 'Rabbi zidni ilma',
                'translation': 'My Lord, increase me in knowledge.',
                'source': 'Quran 20:114'
            }
        }
