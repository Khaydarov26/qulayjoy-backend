import os
import json
import logging
from typing import Dict, List, Any, Optional
from django.conf import settings
from django.core.cache import cache
from openai import OpenAI

logger = logging.getLogger(__name__)

class LightweightAISearchService:
    """
    Lightweight AI search service using only OpenAI API for query understanding.
    No heavy ML frameworks - just GPT for natural language processing.
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = os.getenv('AI_MODEL', 'gpt-4')
        self.cache_ttl = int(os.getenv('AI_CACHE_TTL', '3600'))  # 1 hour default
        
    def process_query_with_ai(self, query: str, language: str = 'auto') -> Dict[str, Any]:
        """
        Process natural language query using OpenAI GPT and return structured search criteria.
        """
        try:
            # Check cache first
            cache_key = f"ai_query_{hash(query)}_{language}"
            cached_result = cache.get(cache_key)
            if cached_result:
                logger.info(f"Returning cached AI result for query: {query[:50]}...")
                return cached_result
            
            # Prepare the prompt for GPT
            prompt = self._create_search_prompt(query, language)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self._get_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            # Parse the response
            ai_response = response.choices[0].message.content.strip()
            parsed_criteria = self._parse_ai_response(ai_response)
            
            # Prepare result
            result = {
                'success': True,
                'query': {
                    'original': query,
                    'detected_language': language,
                    'processed_language': language,
                    'extracted_criteria': parsed_criteria
                },
                'results': {
                    'apartments': [],
                    'count': 0,
                    'filters_applied': parsed_criteria
                },
                'suggestions': parsed_criteria.get('suggestions', []),
                'metadata': {
                    'ai_model': self.model,
                    'confidence_score': parsed_criteria.get('confidence_score', 0.8),
                    'processing_time': '< 2s',
                    'language_detection': language,
                    'features': [
                        'Natural Language Processing',
                        'OpenAI GPT Query Understanding',
                        'Structured Criteria Extraction',
                        'Multi-language Support'
                    ]
                }
            }
            
            # Cache the result
            cache.set(cache_key, result, self.cache_ttl)
            
            return result
            
        except Exception as e:
            logger.error(f"AI processing error: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'AI processing failed. Please try again.'
            }
    
    def _create_search_prompt(self, query: str, language: str) -> str:
        """Create a prompt for GPT to understand the search query."""
        return f"""
        Analyze this apartment search query and extract structured search criteria.
        
        Query: "{query}"
        Language: {language}
        
        Extract the following information and return as JSON:
        - rooms: number of rooms (1, 2, 3, etc.)
        - price_min: minimum price in USD
        - price_max: maximum price in USD
        - metro_preference: true if user wants near metro
        - district: specific district name if mentioned
        - amenities: list of amenities mentioned (parking, internet, balcony, etc.)
        - categories: apartment types mentioned (studio, apartment, etc.)
        - confidence_score: how confident you are in the extraction (0.0-1.0)
        - suggestions: helpful suggestions for the user
        
        Return only valid JSON, no additional text.
        """
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for GPT."""
        return """
        You are an expert apartment search assistant for QulayJoy, a student rental platform in Uzbekistan.
        
        You understand queries in Uzbek, Russian, and English. Extract structured search criteria from natural language queries.
        
        Common terms:
        - Uzbek: "kvartira" (apartment), "metro yaqinida" (near metro), "parkovka" (parking)
        - Russian: "квартира" (apartment), "рядом с метро" (near metro), "парковка" (parking)
        - English: "apartment", "near metro", "parking"
        
        Always return valid JSON with the requested fields.
        """
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse GPT response and extract structured criteria."""
        try:
            # Try to parse as JSON
            criteria = json.loads(response)
            
            # Ensure required fields exist
            default_criteria = {
                'rooms': None,
                'price_min': None,
                'price_max': None,
                'metro_preference': False,
                'district': None,
                'amenities': [],
                'categories': [],
                'confidence_score': 0.8,
                'suggestions': []
            }
            
            # Merge with defaults
            for key, default_value in default_criteria.items():
                if key not in criteria:
                    criteria[key] = default_value
            
            return criteria
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            logger.error(f"Response was: {response}")
            
            # Return fallback criteria
            return {
                'rooms': None,
                'price_min': None,
                'price_max': None,
                'metro_preference': False,
                'district': None,
                'amenities': [],
                'categories': [],
                'confidence_score': 0.5,
                'suggestions': ['Could not parse query. Please try rephrasing your search.']
            }
    
    def apply_criteria_to_queryset(self, queryset, criteria: Dict[str, Any]):
        """
        Apply extracted criteria to Django queryset.
        This is where you would filter the apartment queryset based on AI-extracted criteria.
        """
        try:
            # Apply room filter
            if criteria.get('rooms'):
                queryset = queryset.filter(rooms=criteria['rooms'])
            
            # Apply price filters
            if criteria.get('price_min'):
                queryset = queryset.filter(price__gte=criteria['price_min'])
            if criteria.get('price_max'):
                queryset = queryset.filter(price__lte=criteria['price_max'])
            
            # Apply metro preference
            if criteria.get('metro_preference'):
                # This would need to be implemented based on your metro distance logic
                pass
            
            # Apply district filter
            if criteria.get('district'):
                queryset = queryset.filter(district__name__icontains=criteria['district'])
            
            # Apply amenities filter
            if criteria.get('amenities'):
                for amenity in criteria['amenities']:
                    queryset = queryset.filter(amenities__name__icontains=amenity)
            
            # Apply categories filter
            if criteria.get('categories'):
                for category in criteria['categories']:
                    queryset = queryset.filter(categories__slug__icontains=category)
            
            return queryset
            
        except Exception as e:
            logger.error(f"Error applying criteria to queryset: {e}")
            return queryset

# Create singleton instance
lightweight_ai_service = LightweightAISearchService()
