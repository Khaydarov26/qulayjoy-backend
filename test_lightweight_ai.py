#!/usr/bin/env python3
"""
Test script for lightweight AI search functionality
"""

import os
import sys
import django

# Add the project root to Python path
sys.path.append('/home/azizmurod/Projects/qulayjoy/qulayjoy')

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'renthub.settings')
django.setup()

from flats.services.lightweight_ai_search import lightweight_ai_service

def test_ai_search():
    """Test the lightweight AI search service"""
    
    print("🧪 Testing Lightweight AI Search Service")
    print("=" * 50)
    
    # Test queries
    test_queries = [
        "Studio apartment near metro, under 500 dollars",
        "Metro yaqinida studio kvartira, 500 dollardan kam",
        "Студия рядом с метро, до 500 долларов",
        "2-room apartment with parking and internet in Chilonzor district, under 600 dollars"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Test {i}: {query}")
        print("-" * 30)
        
        try:
            result = lightweight_ai_service.process_query_with_ai(query, 'auto')
            
            if result['success']:
                print("✅ Success!")
                print(f"Confidence: {result['query']['extracted_criteria']['confidence_score']}")
                print(f"Criteria: {result['query']['extracted_criteria']}")
                print(f"Suggestions: {result['query']['extracted_criteria']['suggestions']}")
            else:
                print("❌ Failed!")
                print(f"Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 AI Search testing completed!")

if __name__ == "__main__":
    test_ai_search()
