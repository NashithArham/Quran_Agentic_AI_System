#!/usr/bin/env python3
"""
System Analysis and Fix Implementation Test
Testing the issues identified by Grok 4 analysis
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append('.')

from core.supervisor import QuranAppSupervisor

def test_identified_issues():
    """Test the specific issues identified in the Grok 4 analysis."""
    
    print("🔍 TESTING IDENTIFIED ISSUES FROM GROK 4 ANALYSIS")
    print("=" * 60)
    
    supervisor = QuranAppSupervisor()
    
    # Issues from analysis
    test_cases = [
        {
            "issue": "Parsing Issue - 'many' misinterpretation",
            "query": "How many times is Prophet Musa mentioned in the Quran?",
            "expected": "Should provide count (136) and examples, not treat 'many' as Surah name"
        },
        {
            "issue": "Missing Direct Answer - Mosque Dua", 
            "query": "What dua should I say when entering the mosque?",
            "expected": "Should provide 'Allahumma iftah li abwaba rahmatik' with source"
        },
        {
            "issue": "Wrong Source - Hadith Collection",
            "query": "Give me a hadith from Sahih Bukhari about prayer importance", 
            "expected": "Should provide specifically from Bukhari, not other collections"
        },
        {
            "issue": "Failed Universe Creation Query",
            "query": "Show me verses about universe creation like Big Bang",
            "expected": "Should find Quran 21:30 (heavens and earth were joined)"
        },
        {
            "issue": "Parsing Issue - 'al' prefix",
            "query": "Compare verse count between Al-Baqarah and Al-Ikhlas",
            "expected": "Should provide counts (286 vs 4) not parsing errors"
        }
    ]
    
    failed_tests = []
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n🧪 Test {i}: {test['issue']}")
        print(f"Query: '{test['query']}'")
        print(f"Expected: {test['expected']}")
        
        try:
            response = supervisor.process_request(test['query'])
            print(f"Response Preview: {response[:200]}...")
            
            # Check for actual failure indicators (more specific)
            failure_indicators = [
                "I apologize, I encountered an error",
                "couldn't find",
                "couldn't identify", 
                "Please check the spelling",
                "I'm sorry, I couldn't",
                "Error:",
                "couldn't retrieve",
                "no results found",
                "unable to find",
                "parsing error",
                "invalid request"
            ]
            
            has_failure = any(indicator.lower() in response.lower() for indicator in failure_indicators)
            
            if has_failure:
                failed_tests.append({
                    "test": test['issue'],
                    "query": test['query'],
                    "response_preview": response[:300]
                })
                print("❌ LIKELY FAILED - Contains failure indicators")
            else:
                print("✅ LIKELY PASSED - No obvious failure patterns")
                
        except Exception as e:
            failed_tests.append({
                "test": test['issue'], 
                "query": test['query'],
                "error": str(e)
            })
            print(f"❌ ERROR: {e}")
    
    # Summary
    print(f"\n{'='*60}")
    print(f"🏆 TEST SUMMARY")
    print(f"{'='*60}")
    print(f"Total Tests: {len(test_cases)}")
    print(f"Likely Failed: {len(failed_tests)}")
    print(f"Likely Passed: {len(test_cases) - len(failed_tests)}")
    
    if failed_tests:
        print(f"\n❌ FAILED TESTS:")
        for i, failure in enumerate(failed_tests, 1):
            print(f"{i}. {failure['test']}")
            print(f"   Query: {failure['query']}")
            if 'error' in failure:
                print(f"   Error: {failure['error']}")
            else:
                print(f"   Issue: {failure['response_preview']}...")
    
    return failed_tests

if __name__ == "__main__":
    failed = test_identified_issues()
    print(f"\n🎯 Ready to implement fixes for {len(failed)} identified issues!")
