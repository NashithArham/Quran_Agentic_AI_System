"""
Prayer Times Service using Aladhan API
Provides accurate global prayer times and Qibla direction
"""

import requests
from typing import Dict, Any, Optional
from datetime import datetime

class PrayerTimesService:
    """Service for fetching prayer times and related information."""
    
    def __init__(self):
        self.base_url = "http://api.aladhan.com/v1"
        self.method = 2  # Islamic Society of North America (ISNA)
        self.timeout = 10
    
    def get_prayer_times(self, latitude: float, longitude: float, 
                        date: Optional[str] = None) -> Dict[str, Any]:
        """
        Get prayer times for specific coordinates using Aladhan API.
        """
        try:
            if date is None:
                date = datetime.now().strftime("%d-%m-%Y")
            
            url = f"{self.base_url}/timings/{date}"
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'method': self.method
            }
            
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('code') == 200:
                timings = data['data']['timings']
                meta = data['data']['meta']
                
                return {
                    'success': True,
                    'date': data['data']['date']['readable'],
                    'location': f"{latitude}, {longitude}",
                    'timezone': meta['timezone'],
                    'method': meta['method']['name'],
                    'timings': {
                        'Fajr': timings['Fajr'],
                        'Sunrise': timings['Sunrise'],
                        'Dhuhr': timings['Dhuhr'],
                        'Asr': timings['Asr'],
                        'Maghrib': timings['Maghrib'],
                        'Isha': timings['Isha']
                    },
                    'qibla_direction': meta.get('qibla_direction', 'Not available')
                }
            else:
                return {
                    'success': False,
                    'error': 'Prayer times not found in API response'
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'Prayer times API request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Prayer times error: {str(e)}'
            }
    
    def get_prayer_times_by_city(self, city: str, country: str = "", 
                                date: Optional[str] = None) -> Dict[str, Any]:
        """Get prayer times for a specific city."""
        try:
            if date is None:
                date = datetime.now().strftime("%d-%m-%Y")
            
            url = f"{self.base_url}/timingsByCity/{date}"
            params = {
                'city': city,
                'country': country,
                'method': self.method
            }
            
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('code') == 200:
                timings = data['data']['timings']
                meta = data['data']['meta']
                
                return {
                    'success': True,
                    'city': city,
                    'country': country,
                    'date': data['data']['date']['readable'],
                    'timezone': meta['timezone'],
                    'method': meta['method']['name'],
                    'timings': {
                        'Fajr': timings['Fajr'],
                        'Sunrise': timings['Sunrise'],
                        'Dhuhr': timings['Dhuhr'],
                        'Asr': timings['Asr'],
                        'Maghrib': timings['Maghrib'],
                        'Isha': timings['Isha']
                    },
                    'coordinates': {
                        'latitude': meta['latitude'],
                        'longitude': meta['longitude']
                    }
                }
            else:
                return {
                    'success': False,
                    'error': f'Prayer times not found for {city}'
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'City prayer times API request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'City prayer times error: {str(e)}'
            }
    
    def get_qibla_direction(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """Get Qibla direction for specific coordinates."""
        try:
            url = f"{self.base_url}/qibla/{latitude}/{longitude}"
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('code') == 200:
                qibla_data = data['data']
                return {
                    'success': True,
                    'latitude': qibla_data['latitude'],
                    'longitude': qibla_data['longitude'],
                    'direction': qibla_data['direction']
                }
            else:
                return {
                    'success': False,
                    'error': 'Qibla direction not found'
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'Qibla API request failed: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Qibla direction error: {str(e)}'
            }
    
    def get_next_prayer(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """Get the next prayer time for specific coordinates."""
        try:
            prayer_times_result = self.get_prayer_times(latitude, longitude)
            
            if not prayer_times_result.get('success'):
                return prayer_times_result
            
            timings = prayer_times_result['timings']
            current_time = datetime.now().strftime("%H:%M")
            
            # Define prayer order
            prayer_order = ['Fajr', 'Sunrise', 'Dhuhr', 'Asr', 'Maghrib', 'Isha']
            
            for prayer in prayer_order:
                if prayer in timings:
                    prayer_time = timings[prayer]
                    if prayer_time > current_time:
                        return {
                            'success': True,
                            'next_prayer': prayer,
                            'time': prayer_time,
                            'all_timings': timings
                        }
            
            # If no prayer is found for today, next prayer is Fajr tomorrow
            return {
                'success': True,
                'next_prayer': 'Fajr (Tomorrow)',
                'time': timings['Fajr'],
                'all_timings': timings
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Next prayer calculation error: {str(e)}'
            }
