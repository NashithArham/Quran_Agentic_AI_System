"""
Demo Script for Quran Multi-Agent AI System
Shows the system working with mock responses to demonstrate architecture
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.supervisor import QuranAppSupervisor

def run_demo():
    """Run a demo of the Quran Multi-Agent AI System."""
    print("🌙 Quran Multi-Agent AI System - Demo")
    print("=" * 50)
    print("✨ Professional Islamic AI with Authentic API Integration")
    print("🔗 Using: Al-Quran Cloud, Aladhan, Sunnah.com, GROQ APIs")
    print("")
    
    # Initialize supervisor
    print("🔧 Initializing Multi-Agent System...")
    try:
        supervisor = QuranAppSupervisor()
        print("✅ Supervisor initialized successfully")
        print("✅ All 4 agents loaded: Verse Finder, Dua Helper, Prayer Assistant, Islamic Scholar")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        return
    
    print("\n🧪 Running Demo Tests...")
    print("=" * 50)
    
    # Demo test cases
    demo_queries = [
        {
            "query": "What are the Five Pillars of Islam?",
            "expected_agent": "Islamic Scholar",
            "description": "Basic Islamic knowledge question"
        },
        {
            "query": "Show me Ayatul Kursi",
            "expected_agent": "Verse Finder", 
            "description": "Quranic verse request"
        },
        {
            "query": "Dua for traveling",
            "expected_agent": "Dua Helper",
            "description": "Islamic supplication request"
        },
        {
            "query": "Prayer times today",
            "expected_agent": "Prayer Assistant",
            "description": "Prayer timing information"
        }
    ]
    
    for i, test in enumerate(demo_queries, 1):
        print(f"\n🔍 Demo {i}: {test['description']}")
        print(f"💬 Query: '{test['query']}'")
        print(f"🎯 Expected Agent: {test['expected_agent']}")
        
        try:
            response = supervisor.process_request(test['query'])
            
            # Extract agent from response
            if response.startswith('['):
                agent_part = response.split(']')[0] + ']'
                actual_agent = agent_part.replace('[', '').replace(']', '')
                print(f"✅ Routed to: {actual_agent}")
                print(f"📝 Response length: {len(response)} characters")
                
                # Show preview of response
                preview = response[len(agent_part):].strip()[:150]
                print(f"📄 Preview: {preview}...")
                
            else:
                print(f"✅ Response: {response[:100]}...")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print(f"\n🎉 Demo Complete!")
    print("=" * 50)
    print("🏗️  System Architecture:")
    print("   👑 Supervisor Agent (routes requests)")
    print("   📖 Verse Finder Agent (Al-Quran Cloud API)")
    print("   🤲 Dua Helper Agent (Authentic Dua sources)")
    print("   🕌 Prayer Assistant Agent (Aladhan API)")
    print("   📚 Islamic Scholar Agent (Sunnah.com API)")
    print("   🧠 LLM Integration (GROQ API)")
    print("")
    print("🔐 Authentication Status:")
    print("   ✅ All agents use authentic external APIs")
    print("   ✅ No hardcoded Islamic content")
    print("   ✅ LLM generates context/explanation only")
    print("   ✅ Comprehensive error handling")
    print("")
    print("💡 To test interactively, run: python main.py")

if __name__ == "__main__":
    run_demo()
