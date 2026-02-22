import os
import json
import logging
from typing import Dict, List, Any, Optional
from django.conf import settings
from django.core.cache import cache
import google.generativeai as genai

logger = logging.getLogger(__name__)

class GeminiAISearchService:
    """
    Lightweight AI search service using Google Gemini API for query understanding.
    Free tier available - perfect for apartment search tasks.
    """
    
    def __init__(self):
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            logger.warning("GEMINI_API_KEY not found. AI search will return mock responses.")
            self.model = None
            self.api_key = None
        else:
            genai.configure(api_key=api_key)
            # Use the correct model name for the current API version
            self.model = genai.GenerativeModel('gemini-2.0-flash-lite')
            self.api_key = api_key
        
        self.cache_ttl = int(os.getenv('AI_CACHE_TTL', '3600'))  # 1 hour default
        
    def process_query_with_ai(self, query: str, language: str = 'auto') -> Dict[str, Any]:
        """
        Process natural language query using Google Gemini and return structured search criteria.
        """
        try:
            # Check if API key is available
            if not self.api_key:
                return self._get_mock_response(query, language)
            
            # Check cache first
            cache_key = f"gemini_query_{hash(query)}_{language}"
            cached_result = cache.get(cache_key)
            if cached_result:
                logger.info(f"Returning cached Gemini result for query: {query[:50]}...")
                return cached_result
            
            # Prepare the prompt for Gemini
            prompt = self._create_search_prompt(query, language)
            
            # Call Gemini API
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=500,
                )
            )
            
            # Parse the response
            ai_response = response.text.strip()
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
                    'ai_model': 'Google Gemini 1.5 Flash',
                    'confidence_score': parsed_criteria.get('confidence_score', 0.8),
                    'processing_time': '< 2s',
                    'language_detection': language,
                    'features': [
                        'Natural Language Processing',
                        'Google Gemini Query Understanding',
                        'Structured Criteria Extraction',
                        'Multi-language Support',
                        'Free Tier Available'
                    ]
                }
            }
            
            # Cache the result
            cache.set(cache_key, result, self.cache_ttl)
            
            return result
            
        except Exception as e:
            logger.error(f"Gemini processing error: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'AI processing failed. Please try again.'
            }
    
    def _create_search_prompt(self, query: str, language: str) -> str:
        """Create a prompt for Gemini to understand the search query."""
        return f"""
        You are an expert apartment search assistant for QulayJoy, a student rental platform in Uzbekistan.
        
        Analyze this apartment search query and extract structured search criteria.
        
        Query: "{query}"
        Language: {language}
        
        Extract the following information and return as JSON:
        - rooms: number of rooms (1, 2, 3, etc.) or "studio" for studio apartments
        - price_min: minimum price in USD
        - price_max: maximum price in USD
        - metro_preference: true if user wants near metro station (any metro-related query)
        - metro_station_name: specific metro station name if mentioned
        - walking_distance_minutes: preferred walking time to metro (5, 10, 15, etc.)
        - district: specific district name if mentioned
        - amenities: list of amenities mentioned (parking, internet, balcony, wifi, ac, etc.)
        - categories: apartment types mentioned (studio, apartment, etc.)
        - confidence_score: how confident you are in the extraction (0.0-1.0)
        - suggestions: helpful suggestions for the user
        - search_intent: main intent (metro_nearby, budget_search, room_preference, etc.)
        
        IMPORTANT METRO DETECTION RULES:
        - If query mentions "metro", "метро", "yaqinida", "рядом", "near", "close to" → set metro_preference: true
        - If query mentions specific station names → extract metro_station_name
        - If query mentions walking time → extract walking_distance_minutes
        - Metro-related queries should prioritize apartments within 15 minutes walking distance
        
        Common terms by language:
        - Uzbek: "kvartira" (apartment), "metro yaqinida" (near metro), "parkovka" (parking), "internet" (wifi), "konditsioner" (ac)
        - Russian: "квартира" (apartment), "рядом с метро" (near metro), "парковка" (parking), "интернет" (wifi), "кондиционер" (ac)
        - English: "apartment", "near metro", "parking", "wifi", "air conditioning", "walking distance"
        
        AVAILABLE DATA IN THE SYSTEM:
        
        DISTRICTS (12 total):
        - Uzbek: Olmazor, Bektemir, Mirobod, Mirzo Ulug'bek, Sirg'ali, Uchtepa, Chilonzor, Shayxontohur, Yunusobod, Yakkasaroy, Yangihayot, Yashnobod
        - Russian: Алмазарский, Бектемирский, Мирабадский, Мирзо-Улугбекский, Сергелийский, Учтепинский, Чиланзарский, Шайхантахурский, Юнусабадский, Яккасарайский, Янгихаётский, Яшнабадский
        
        METRO STATIONS (50 total):
        - Uzbek: Chinor, Yangihayot, Sergeli, O'zgarish, Choshtepa, Olmazor, Chilonzor, Mirzo Ulug'bek, Novza, Milliy bog', Xalqlar do'stligi, Paxtakor, Mustaqillik maydoni, Amir Temur xiyoboni, Hamid Olimjon, Pushkin, Buyuk Ipak yo'li, Beruniy, Tinchlik, Chorsu, G'afur G'ulom, Alisher Navoiy, O'zbekiston, Kosmonavtlar, Oybek, Toshkent, Mashinasozlar, Do'stlik, Turkiston, Yunusobod, Shahriston, Bodomzor, Minor, Abdulla Qodiriy, Yunus Rajabiy, Ming o'rik, Do'stlik-2, Texnopark, Yashnobod, Tuzel, Olmos, Rohat, Yangiobod, Qo'yliq, Matonat, Qiyot, Tolariq, Xonobod, Quruvchilar, Qipchoq
        - Russian: Чинор, Янгихаёт, Сергели, Узгариш, Чоштепа, Алмазар, Чиланзар, Мирзо Улугбек, Новза, Миллий бог, Халклар Дустлиги, Пахтакор, Мустакиллик майдони, Амир Темур хиёбони, Хамид Алимджан, Пушкинская, Буюк Ипак Йули, Беруни, Тинчлик, Чорсу, Гафура Гуляма, Алишера Навои, Узбекистан, Космонавтов, Айбек, Ташкент, Машинасозлар, Дустлик, Туркистон, Юнусабад, Шахристан, Бадамзар, Минор, Абдуллы Кадыри, Юнуса Раджаби, Минг Урик, Дружба-2, Технопарк, Яшнабад, Тузель, Олмос, Рохат, Янгиабад, Куйлюк, Матонат, Киёт, Толарик, Ханабад, Курувчилар, Кипчак
        
        APARTMENT CATEGORIES (5 total):
        - Uzbek: Erkaklar uchun, Qizlar uchun, Hamkorlik, Oila uchun, Chet elliklar uchun
        - Russian: Для парней, Для девушек, Партнерство, Для семьи, Для иностранцев
        
        IMPORTANT CATEGORY DETECTION RULES:
        
        MALE CATEGORIES (boys):
        - Uzbek: "erkaklar uchun", "erkaklarga", "bolalarga", "o'g'il bolalar uchun", "o'g'il bolalarga", "erkak bolalar uchun", "erkak bolalarga"
        - Russian: "для парней", "для мальчиков", "для мужчин"
        - English: "boys", "male", "males"
        → set categories: ["boys"]
        
        FEMALE CATEGORIES (girls):
        - Uzbek: "qizlar uchun", "qizlarga", "ayollarga", "qiz bolalar uchun", "qiz bolalarga", "ayollar uchun"
        - Russian: "для девушек", "для девочек", "для женщин"
        - English: "girls", "female", "females"
        → set categories: ["girls"]
        
        OTHER CATEGORIES:
        - If query mentions "hamkorlik", "партнерство", "partnership" → set categories: ["partnership"]
        - If query mentions "oila uchun", "семья", "для семьи", "family" → set categories: ["family"]
        - If query mentions "chet elliklar uchun", "иностранцы", "для иностранцев", "foreigners" → set categories: ["foreigners"]
        
        AMENITIES (49 total):
        - Basic: Wi-Fi, Konditsioner, Isitish, Issiq suv, Kir yuvish mashinasi, Sovutgich, Mikroto'lqinli pech, Idish yuvish mashinasi, Televizor, Kabel TV
        - Kitchen: Gaz plitasi, Elektr plitasi, Pech, Kofe mashinasi, Choynak, Toster, Blender
        - Bathroom: Vanna, Dush, Soch quritgich, Hammomda kir yuvish mashinasi
        - Furniture: Karavot, Shkaf, Divan, Stol, Stullar, Yozuv stoli, Kitob javoni
        - Security: Xavfsizlik tizimi, Domofon, Qo'riqchi, Kamera nazorati, O't o'chirgich, Tutun detektori
        - Building: Lift, Yuk lifti, Balkon, Loggiya, Terrasa, Avtoturargoh, Garaj
        - Facilities: Fitnes zal, Basseyn, Sauna, Bolalar maydonchasi, Bog', Tomga chiqish, Saqlash xonasi, Kir yuvish xonasi
        
        Return only valid JSON, no additional text.
        """
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse Gemini response and extract structured criteria."""
        try:
            # Clean the response - remove any markdown formatting
            cleaned_response = response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            
            # Try to parse as JSON
            criteria = json.loads(cleaned_response.strip())
            
            # Ensure required fields exist
            default_criteria = {
                'rooms': None,
                'price_min': None,
                'price_max': None,
                'metro_preference': False,
                'metro_station_name': None,
                'walking_distance_minutes': None,
                'district': None,
                'amenities': [],
                'categories': [],
                'confidence_score': 0.8,
                'suggestions': [],
                'search_intent': 'general_search'
            }
            
            # Merge with defaults
            for key, default_value in default_criteria.items():
                if key not in criteria:
                    criteria[key] = default_value
            
            return criteria
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {e}")
            logger.error(f"Response was: {response}")
            
            # Return fallback criteria
            return {
                'rooms': None,
                'price_min': None,
                'price_max': None,
                'metro_preference': False,
                'metro_station_name': None,
                'walking_distance_minutes': None,
                'district': None,
                'amenities': [],
                'categories': [],
                'confidence_score': 0.5,
                'suggestions': ['Could not parse query. Please try rephrasing your search.'],
                'search_intent': 'general_search'
            }
    
    def apply_criteria_to_queryset(self, queryset, criteria: Dict[str, Any]):
        """
        Apply extracted criteria to Django queryset with enhanced metro station filtering.
        """
        try:
            # Apply room filter
            if criteria.get('rooms'):
                if criteria['rooms'] == 'studio':
                    queryset = queryset.filter(rooms='studio')
                else:
                    queryset = queryset.filter(rooms=str(criteria['rooms']))
            
            # Apply price filters
            if criteria.get('price_min'):
                queryset = queryset.filter(price__gte=criteria['price_min'])
            if criteria.get('price_max'):
                queryset = queryset.filter(price__lte=criteria['price_max'])
            
            # Enhanced metro preference filtering
            if criteria.get('metro_preference'):
                # Filter apartments that are within 15 minutes walking distance to metro
                queryset = queryset.filter(within_15min_metro=True)
                
                # If specific metro station is mentioned, prioritize apartments near that station
                if criteria.get('metro_station_name'):
                    from django.db.models import Q
                    station_name = criteria['metro_station_name']
                    # Search by both Uzbek and Russian names
                    queryset = queryset.filter(
                        Q(nearest_metro__name_uz__icontains=station_name) |
                        Q(nearest_metro__name_ru__icontains=station_name)
                    )
                
                # If specific walking distance is mentioned, apply that filter
                if criteria.get('walking_distance_minutes'):
                    max_minutes = criteria['walking_distance_minutes']
                    queryset = queryset.filter(
                        nearest_metro_walking_min__lte=max_minutes
                    )
            
            # Apply district filter
            if criteria.get('district'):
                from django.db.models import Q
                district_name = criteria['district']
                queryset = queryset.filter(
                    Q(district__name_uz__icontains=district_name) |
                    Q(district__name_ru__icontains=district_name)
                )
            
            # Apply amenities filter
            if criteria.get('amenities'):
                for amenity in criteria['amenities']:
                    from django.db.models import Q
                    queryset = queryset.filter(
                        Q(amenities__name_uz__icontains=amenity) |
                        Q(amenities__name_ru__icontains=amenity)
                    )
            
            # Apply categories filter
            if criteria.get('categories'):
                # Map category names to slugs
                category_name_to_slug = {
                    # Male categories (boys)
                    'erkaklar uchun': 'boys',
                    'erkaklarga': 'boys',
                    'bolalarga': 'boys',
                    'o\'g\'il bolalar uchun': 'boys',
                    'o\'g\'il bolalarga': 'boys',
                    'erkak bolalar uchun': 'boys',
                    'erkak bolalarga': 'boys',
                    'для парней': 'boys',
                    'для мальчиков': 'boys',
                    'для мужчин': 'boys',
                    'boys': 'boys',
                    'male': 'boys',
                    'males': 'boys',
                    
                    # Female categories (girls)
                    'qizlar uchun': 'girls',
                    'qizlarga': 'girls',
                    'ayollarga': 'girls',
                    'qiz bolalar uchun': 'girls',
                    'qiz bolalarga': 'girls',
                    'ayollar uchun': 'girls',
                    'для девушек': 'girls',
                    'для девочек': 'girls',
                    'для женщин': 'girls',
                    'girls': 'girls',
                    'female': 'girls',
                    'females': 'girls',
                    
                    # Partnership
                    'hamkorlik': 'partnership',
                    'партнерство': 'partnership', 
                    'partnership': 'partnership',
                    
                    # Family
                    'oila uchun': 'family',
                    'семья': 'family',
                    'для семьи': 'family',
                    'family': 'family',
                    
                    # Foreigners
                    'chet elliklar uchun': 'foreigners',
                    'иностранцы': 'foreigners',
                    'для иностранцев': 'foreigners',
                    'foreigners': 'foreigners'
                }
                
                category_slugs = []
                for category in criteria['categories']:
                    category_lower = category.lower().strip()
                    if category_lower in category_name_to_slug:
                        category_slugs.append(category_name_to_slug[category_lower])
                
                if category_slugs:
                    queryset = queryset.filter(categories__slug__in=category_slugs)
            
            # Order results based on search intent
            if criteria.get('search_intent') == 'metro_nearby':
                # Order by walking time to metro (ascending) and then by price
                queryset = queryset.order_by('nearest_metro_walking_min', 'price')
            elif criteria.get('search_intent') == 'budget_search':
                # Order by price ascending
                queryset = queryset.order_by('price')
            else:
                # Default ordering
                queryset = queryset.order_by('-created_at')
            
            return queryset
            
        except Exception as e:
            logger.error(f"Error applying criteria to queryset: {e}")
            return queryset
    
    def _get_mock_response(self, query: str, language: str) -> Dict[str, Any]:
        """Return a mock response when API key is not available."""
        logger.info(f"Returning mock response for query: {query[:50]}...")
        
        # Simple keyword-based extraction for demo purposes
        criteria = {
            'rooms': None,
            'price_min': None,
            'price_max': None,
            'metro_preference': False,
            'metro_station_name': None,
            'walking_distance_minutes': None,
            'district': None,
            'amenities': [],
            'categories': [],
            'confidence_score': 0.3,
            'suggestions': ['Add your Gemini API key to enable full AI search capabilities'],
            'search_intent': 'general_search'
        }
        
        # Basic keyword detection
        query_lower = query.lower()
        
        # Detect rooms
        if 'studio' in query_lower:
            criteria['categories'] = ['studio']
            criteria['rooms'] = 'studio'
        elif '1' in query_lower and ('room' in query_lower or 'xonali' in query_lower):
            criteria['rooms'] = 1
        elif '2' in query_lower and ('room' in query_lower or 'xonali' in query_lower):
            criteria['rooms'] = 2
        
        # Enhanced metro detection
        metro_keywords = ['metro', 'yaqinida', 'рядом', 'near', 'close to', 'метро', 'walking distance']
        if any(word in query_lower for word in metro_keywords):
            criteria['metro_preference'] = True
            criteria['search_intent'] = 'metro_nearby'
            criteria['walking_distance_minutes'] = 15  # Default to 15 minutes
            criteria['suggestions'].append('Showing apartments within 15 minutes walking distance to metro stations')
        
        # Detect specific metro stations (actual data from database)
        metro_stations = [
            'chinor', 'yangihayot', 'sergeli', 'ozgarish', 'choshtepa', 'olmazor', 'chilonzor',
            'mirzo ulugbek', 'novza', 'milliy bog', 'xalqlar dostligi', 'paxtakor', 'mustaqillik maydoni',
            'amir temur xiyoboni', 'hamid olimjon', 'pushkin', 'buyuk ipak yoli', 'beruniy', 'tinchlik',
            'chorsu', 'gafur gulom', 'alisher navoiy', 'ozbekiston', 'kosmonavtlar', 'oybek', 'toshkent',
            'mashinasozlar', 'dostlik', 'turkiston', 'yunusobod', 'shahriston', 'bodomzor', 'minor',
            'abdulla qodiriy', 'yunus rajabiy', 'ming orik', 'dostlik-2', 'texnopark', 'yashnobod',
            'tuzel', 'olmos', 'rohat', 'yangiobod', 'qoyliq', 'matonat', 'qiyot', 'tolariq',
            'xonobod', 'quruvchilar', 'qipchoq'
        ]
        
        # Detect districts (actual data from database)
        districts = [
            'olmazor', 'bektemir', 'mirobod', 'mirzo ulugbek', 'sirgali', 'uchtepa', 'chilonzor',
            'shayxontohur', 'yunusobod', 'yakkasaroy', 'yangihayot', 'yashnobod'
        ]
        
        # Detect apartment categories (actual data from database)
        categories = [
            # Male categories
            'erkaklar uchun', 'erkaklarga', 'bolalarga', 'o\'g\'il bolalar uchun', 'o\'g\'il bolalarga', 
            'erkak bolalar uchun', 'erkak bolalarga', 'для парней', 'для мальчиков', 'для мужчин',
            # Female categories  
            'qizlar uchun', 'qizlarga', 'ayollarga', 'qiz bolalar uchun', 'qiz bolalarga', 'ayollar uchun',
            'для девушек', 'для девочек', 'для женщин',
            # Other categories
            'hamkorlik', 'oila uchun', 'chet elliklar uchun', 'партнерство', 'для семьи', 'для иностранцев'
        ]
        
        # Category name to slug mapping
        category_name_to_slug = {
            # Male categories (boys)
            'erkaklar uchun': 'boys',
            'erkaklarga': 'boys',
            'bolalarga': 'boys',
            'o\'g\'il bolalar uchun': 'boys',
            'o\'g\'il bolalarga': 'boys',
            'erkak bolalar uchun': 'boys',
            'erkak bolalarga': 'boys',
            'для парней': 'boys',
            'для мальчиков': 'boys',
            'для мужчин': 'boys',
            'boys': 'boys',
            'male': 'boys',
            'males': 'boys',
            
            # Female categories (girls)
            'qizlar uchun': 'girls',
            'qizlarga': 'girls',
            'ayollarga': 'girls',
            'qiz bolalar uchun': 'girls',
            'qiz bolalarga': 'girls',
            'ayollar uchun': 'girls',
            'для девушек': 'girls',
            'для девочек': 'girls',
            'для женщин': 'girls',
            'girls': 'girls',
            'female': 'girls',
            'females': 'girls',
            
            # Partnership
            'hamkorlik': 'partnership',
            'партнерство': 'partnership', 
            'partnership': 'partnership',
            
            # Family
            'oila uchun': 'family',
            'семья': 'family',
            'для семьи': 'family',
            'family': 'family',
            
            # Foreigners
            'chet elliklar uchun': 'foreigners',
            'иностранцы': 'foreigners',
            'для иностранцев': 'foreigners',
            'foreigners': 'foreigners'
        }
        
        # Detect amenities (actual data from database)
        amenities = [
            'wi-fi', 'konditsioner', 'isitish', 'issiq suv', 'kir yuvish mashinasi', 'sovutgich',
            'mikrotolqinli pech', 'idish yuvish mashinasi', 'televizor', 'kabel tv', 'gaz plitasi',
            'elektr plitasi', 'pech', 'kofe mashinasi', 'choynak', 'toster', 'blender', 'vanna',
            'dush', 'soch quritgich', 'karavot', 'shkaf', 'divan', 'stol', 'stullar', 'lift',
            'balkon', 'loggiya', 'terrasa', 'avtoturargoh', 'garaj', 'fitnes zal', 'basseyn',
            'sauna', 'bolalar maydonchasi', 'bog', 'parkovka', 'internet', 'mebel'
        ]
        
        for station in metro_stations:
            if station in query_lower:
                criteria['metro_station_name'] = station.title()
                break
        
        # Detect districts
        for district in districts:
            if district in query_lower:
                criteria['district'] = district.title()
                break
        
        # Detect apartment categories
        detected_categories = []
        for category in categories:
            if category in query_lower:
                detected_categories.append(category)
                break
        
        # Map detected category names to slugs
        if detected_categories:
            criteria['categories'] = []
            for category_name in detected_categories:
                if category_name in category_name_to_slug:
                    criteria['categories'].append(category_name_to_slug[category_name])
        
        # Detect amenities
        detected_amenities = []
        for amenity in amenities:
            if amenity in query_lower:
                detected_amenities.append(amenity)
        if detected_amenities:
            criteria['amenities'] = detected_amenities
        
        # Detect walking distance
        import re
        walking_match = re.search(r'(\d+)\s*(?:minute|min|минут)', query_lower)
        if walking_match:
            criteria['walking_distance_minutes'] = int(walking_match.group(1))
        
        # Detect price
        if 'under' in query_lower or 'kam' in query_lower or 'до' in query_lower:
            # Extract number after these words
            price_match = re.search(r'(?:under|kam|до)\s*(\d+)', query_lower)
            if price_match:
                criteria['price_max'] = int(price_match.group(1))
                criteria['search_intent'] = 'budget_search'
        else:
            # Try to extract any price number
            price_match = re.search(r'(\d+)\s*(?:dollars?|dollar)', query_lower)
            if price_match:
                criteria['price_max'] = int(price_match.group(1))
                criteria['search_intent'] = 'budget_search'
        
        return {
            'success': True,
            'query': {
                'original': query,
                'detected_language': language,
                'processed_language': language,
                'extracted_criteria': criteria
            },
            'results': {
                'apartments': [],
                'count': 0,
                'filters_applied': criteria
            },
            'suggestions': criteria['suggestions'],
            'metadata': {
                'ai_model': 'Mock Response (API Key Required)',
                'confidence_score': criteria['confidence_score'],
                'processing_time': '< 0.1s',
                'language_detection': language,
                'features': [
                    'Basic Keyword Detection',
                    'Mock Response Mode',
                    'Add Gemini API Key for Full AI'
                ]
            }
        }

# Create singleton instance
gemini_ai_service = GeminiAISearchService()
