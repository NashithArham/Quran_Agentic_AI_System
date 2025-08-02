#!/usr/bin/env python3
"""
QuranApp Multi-Agent AI System Demo
Demonstrates the capabilities of the Islamic AI assistants
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append('.')

from core.supervisor import QuranAppSupervisor

def run_demo():
    """Run demonstration of the QuranApp system capabilities."""
    
    print("🕌 Welcome to QuranApp Multi-Agent AI System Demo")
    print("=" * 55)
    print()
    
    supervisor = QuranAppSupervisor()
    
    # Demo queries showcasing different agent capabilities
    demo_queries = [
        {
            "category": "📖 Quran Verses",
            "query": "Show me Ayat al-Kursi",
            "description": "Famous verse from the Quran"
        },
        {
            "category": "🤲 Islamic Duas", 
            "query": "What dua should I say before traveling?",
            "description": "Travel supplication"
        },
        {
            "category": "🕌 Prayer Times",
            "query": "When is the next prayer time?",
            "description": "Real-time prayer schedule"
        },
        {
            "category": "📚 Islamic Knowledge",
            "query": "What are the Five Pillars of Islam?",
            "description": "Fundamental Islamic teachings"
        },
        {
            "category": "🔍 Hadith Search",
            "query": "Give me a hadith about prayer importance",
            "description": "Authentic hadith collection"
        }
    ]
    
    for i, demo in enumerate(demo_queries, 1):
        print(f"🎯 Demo {i}: {demo['category']}")
        print(f"Query: \"{demo['query']}\"")
        print(f"Description: {demo['description']}")
        print("-" * 40)
        
        try:
            response = supervisor.process_request(demo['query'])
            print(f"Response Preview: {response[:200]}...")
            print("✅ Success")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("\n" + "=" * 55 + "\n")
    
    print("🎉 Demo Complete!")
    print("\n💡 To try the full interactive system:")
    print("   • Console: python main.py")
    print("   • Web App: streamlit run app.py")
    print("\n🤲 May Allah bless your journey with Islamic knowledge!")

if __name__ == "__main__":
    run_demo()
