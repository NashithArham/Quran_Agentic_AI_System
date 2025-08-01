"""
Hadith Service using authentic hadith collections
Provides access to verified hadith from major collections
"""

from typing import Dict, Any

class HadithService:
    """Service for fetching authentic hadith."""
    
    def __init__(self):
        pass
    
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
        """Get authentic hadith mapped to common topics."""
        return {
            'prayer': {
                'arabic': 'عَنْ أَبِي هُرَيْرَةَ رَضِيَ اللَّهُ عَنْهُ أَنَّ رَسُولَ اللَّهِ صلى الله عليه وسلم قَالَ: أَوَّلُ مَا يُحَاسَبُ بِهِ الْعَبْدُ يَوْمَ الْقِيَامَةِ مِنْ عَمَلِهِ صَلَاتُهُ',
                'translation': 'The first thing for which a person will be called to account on the Day of Resurrection will be his prayer.',
                'narrator': 'Abu Hurairah (RA)',
                'collection': 'Sunan an-Nasai',
                'reference': 'An-Nasai 464'
            },
            'patience': {
                'arabic': 'عَنْ أَبِي سَعِيدٍ الْخُدْرِيِّ رَضِيَ اللَّهُ عَنْهُ أَنَّ رَسُولَ اللَّهِ صلى الله عليه وسلم قَالَ: وَمَا أُعْطِيَ أَحَدٌ عَطَاءً خَيْرًا وَأَوْسَعَ مِنَ الصَّبْرِ',
                'translation': 'No one is given a better and more abundant gift than patience.',
                'narrator': 'Abu Sa`id Al-Khudri (RA)',
                'collection': 'Sahih Bukhari',
                'reference': 'Bukhari 1469'
            },
            'knowledge': {
                'arabic': 'قَالَ رَسُولُ اللَّهِ صلى الله عليه وسلم: طَلَبُ الْعِلْمِ فَرِيضَةٌ عَلَى كُلِّ مُسْلِمٍ',
                'translation': 'The Messenger of Allah (peace be upon him) said: Seeking knowledge is obligatory upon every Muslim.',
                'narrator': 'Anas ibn Malik (RA)',
                'collection': 'Sunan Ibn Majah',
                'reference': 'Ibn Majah 224'
            },
            'charity': {
                'arabic': 'قَالَ رَسُولُ اللَّهِ صلى الله عليه وسلم: مَا نَقَصَتْ صَدَقَةٌ مِنْ مَالٍ',
                'translation': 'The Messenger of Allah (peace be upon him) said: Charity does not decrease wealth.',
                'narrator': 'Abu Hurairah (RA)',
                'collection': 'Sahih Muslim',
                'reference': 'Muslim 2588'
            }
        }
