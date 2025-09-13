"""
Multilingual Support Framework for AI Health Chatbot
Handles translation between Odia, Hindi, and English for rural/semi-urban populations
"""

import asyncio
import logging
from typing import Dict, List, Optional, Tuple
from googletrans import Translator
from langdetect import detect, DetectorFactory
import httpx
from ..core.config import settings
from ..core.exceptions import TranslationError

# Set seed for consistent language detection
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)


class LanguageDetector:
    """Language detection for user inputs"""
    
    SUPPORTED_LANGUAGES = {
        'or': 'odia',      # Odia
        'hi': 'hindi',     # Hindi
        'en': 'english',   # English
        'bn': 'bengali'    # Bengali (additional regional support)
    }
    
    @classmethod
    def detect_language(cls, text: str) -> str:
        """Detect language of input text"""
        try:
            detected = detect(text)
            return cls.SUPPORTED_LANGUAGES.get(detected, 'english')
        except Exception as e:
            logger.warning(f"Language detection failed for '{text}': {str(e)}")
            return settings.DEFAULT_LANGUAGE


class MultilingualTranslator:
    """Handles translation between supported languages"""
    
    def __init__(self):
        self.translator = Translator()
        self.language_codes = {
            'odia': 'or',
            'hindi': 'hi', 
            'english': 'en',
            'bengali': 'bn'
        }
        
        # Health-specific term mappings for better translation
        self.health_terms = self._load_health_terms()
        
    def _load_health_terms(self) -> Dict[str, Dict[str, str]]:
        """Load health-specific terminology translations"""
        return {
            'symptoms': {
                'english': ['fever', 'cough', 'cold', 'headache', 'nausea', 'vomiting', 'diarrhea', 'fatigue'],
                'hindi': ['बुखार', 'खांसी', 'जुकाम', 'सिरदर्द', 'मतली', 'उल्टी', 'दस्त', 'थकान'],
                'odia': ['ଜର', 'କାଶ', 'ଥଣ୍ଡା', 'ମୁଣ୍ଡବିନ୍ଧା', 'ବାନ୍ତି ଲାଗିବା', 'ବାନ୍ତି', 'ତରଳ ମଳ', 'କ୍ଳାନ୍ତି']
            },
            'diseases': {
                'english': ['malaria', 'dengue', 'typhoid', 'cholera', 'tuberculosis', 'diabetes', 'hypertension'],
                'hindi': ['मलेरिया', 'डेंगू', 'टाइफाइड', 'हैजा', 'तपेदिक', 'मधुमेह', 'उच्च रक्तचाप'],
                'odia': ['ମ୍ୟାଲେରିଆ', 'ଡେଙ୍ଗୁ', 'ଟାଇଫଏଡ', 'କଲେରା', 'ଯକ୍ଷ୍ମା', 'ମଧୁମେହ', 'ଉଚ୍ଚ ରକ୍ତଚାପ']
            },
            'body_parts': {
                'english': ['head', 'chest', 'stomach', 'throat', 'back', 'leg', 'arm', 'eye'],
                'hindi': ['सिर', 'छाती', 'पेट', 'गला', 'पीठ', 'पैर', 'बांह', 'आंख'],
                'odia': ['ମୁଣ୍ଡ', 'ଛାତି', 'ପେଟ', 'ଗଳା', 'ପିଠି', 'ଗୋଡ଼', 'ହାତ', 'ଆଖି']
            },
            'medications': {
                'english': ['paracetamol', 'aspirin', 'antibiotic', 'insulin', 'antacid'],
                'hindi': ['पैरासिटामोल', 'एस्पिरिन', 'एंटीबायोटिक', 'इंसुलिन', 'एंटासिड'],
                'odia': ['ପାରାସେଟାମଲ', 'ଆସ୍ପିରିନ', 'ଆଣ୍ଟିବାୟୋଟିକ', 'ଇନସୁଲିନ', 'ଆଣ୍ଟାସିଡ']
            }
        }
    
    async def translate_text(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text between languages"""
        if source_lang == target_lang:
            return text
            
        try:
            # Convert language names to codes
            source_code = self.language_codes.get(source_lang, source_lang)
            target_code = self.language_codes.get(target_lang, target_lang)
            
            # First check if it's a health term that needs special handling
            translated_health_term = self._translate_health_term(text, source_lang, target_lang)
            if translated_health_term:
                return translated_health_term
            
            # Use Google Translate API
            result = self.translator.translate(text, src=source_code, dest=target_code)
            return result.text
            
        except Exception as e:
            logger.error(f"Translation failed from {source_lang} to {target_lang}: {str(e)}")
            raise TranslationError(f"Translation failed: {str(e)}")
    
    def _translate_health_term(self, text: str, source_lang: str, target_lang: str) -> Optional[str]:
        """Translate health-specific terms using predefined mappings"""
        text_lower = text.lower().strip()
        
        for category, terms in self.health_terms.items():
            if source_lang in terms:
                try:
                    source_index = terms[source_lang].index(text_lower)
                    if target_lang in terms and source_index < len(terms[target_lang]):
                        return terms[target_lang][source_index]
                except (ValueError, IndexError):
                    continue
        return None
    
    async def batch_translate(self, texts: List[str], source_lang: str, target_lang: str) -> List[str]:
        """Translate multiple texts efficiently"""
        if source_lang == target_lang:
            return texts
            
        translations = []
        for text in texts:
            try:
                translated = await self.translate_text(text, source_lang, target_lang)
                translations.append(translated)
            except Exception as e:
                logger.warning(f"Failed to translate '{text}': {str(e)}")
                translations.append(text)  # Return original if translation fails
                
        return translations


class ResponseLocalizer:
    """Localizes chatbot responses based on user's preferred language"""
    
    def __init__(self, translator: MultilingualTranslator):
        self.translator = translator
        self.response_templates = self._load_response_templates()
    
    def _load_response_templates(self) -> Dict[str, Dict[str, str]]:
        """Load pre-translated response templates"""
        return {
            'greetings': {
                'english': "Hello! I'm your health assistant. How can I help you today?",
                'hindi': "नमस्ते! मैं आपका स्वास्थ्य सहायक हूं। आज मैं आपकी कैसे मदद कर सकता हूं?",
                'odia': "ନମସ୍କାର! ମୁଁ ଆପଣଙ୍କର ସ୍ୱାସ୍ଥ୍ୟ ସହାୟକ | ଆଜି ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାୟ୍ୟ କରିପାରିବି?"
            },
            'emergency': {
                'english': "⚠️ This seems like a medical emergency! Please contact 108 immediately or visit the nearest hospital.",
                'hindi': "⚠️ यह एक मेडिकल इमरजेंसी लगती है! कृपया तुरंत 108 पर संपर्क करें या निकटतम अस्पताल जाएं।",
                'odia': "⚠️ ଏହା ଏକ ଡାକ୍ତରୀ ଜରୁରୀକାଳୀନ ପରିସ୍ଥିତି ଲାଗୁଛି! ଦୟାକରି ତୁରନ୍ତ ୧୦୮ରେ ଯୋଗାଯୋଗ କରନ୍ତୁ କିମ୍ବା ନିକଟତମ ଡାକ୍ତରଖାନାକୁ ଯାଆନ୍ତୁ |"
            },
            'prevention_tips': {
                'english': "Prevention tips: 1) Wash hands frequently 2) Drink clean water 3) Eat nutritious food 4) Get adequate sleep 5) Exercise regularly",
                'hindi': "बचाव के उपाय: 1) बार-बार हाथ धोएं 2) साफ पानी पिएं 3) पौष्टिक भोजन करें 4) पर्याप्त नींद लें 5) नियमित व्यायाम करें",
                'odia': "ସତର୍କତା ଉପାୟ: ୧) ବାରମ୍ବାର ହାତ ଧୋଇବା ୨) ନିର୍ମଳ ପାଣି ପିଇବା ୩) ପୁଷ୍ଟିକର ଖାଦ୍ୟ ଖାଇବା ୪) ପର୍ଯ୍ୟାପ୍ତ ଶୋଇବା ୫) ନିୟମିତ ବ୍ୟାୟାମ କରିବା"
            },
            'vaccination_info': {
                'english': "For vaccination information, please provide your age and location. I can help you find the nearest vaccination center.",
                'hindi': "टीकाकरण की जानकारी के लिए, कृपया अपनी उम्र और स्थान बताएं। मैं आपको निकटतम टीकाकरण केंद्र खोजने में मदद कर सकता हूं।",
                'odia': "ଟିକାକରଣ ସୂଚନା ପାଇଁ, ଦୟାକରି ଆପଣଙ୍କ ବୟସ ଏବଂ ସ୍ଥାନ ପ୍ରଦାନ କରନ୍ତୁ | ମୁଁ ଆପଣଙ୍କୁ ନିକଟତମ ଟିକାକରଣ କେନ୍ଦ୍ର ଖୋଜିବାରେ ସାହାୟ୍ୟ କରିପାରିବି |"
            },
            'goodbye': {
                'english': "Goodbye! Take care of your health. Feel free to ask me anytime!",
                'hindi': "अलविदा! अपने स्वास्थ्य का ख्याल रखें। कभी भी मुझसे पूछने में झिझक न करें!",
                'odia': "ବିଦାୟ! ଆପଣଙ୍କ ସ୍ୱାସ୍ଥ୍ୟର ଯତ୍ନ ନିଅନ୍ତୁ | ଯେକୌଣସି ସମୟରେ ମୋତେ ପଚାରିବାକୁ ଦ୍ୱିଧା କରନ୍ତୁ ନାହିଁ!"
            }
        }
    
    async def get_localized_response(self, response_key: str, language: str, 
                                   custom_text: Optional[str] = None) -> str:
        """Get localized response for given key and language"""
        # First try pre-translated templates
        if response_key in self.response_templates:
            templates = self.response_templates[response_key]
            if language in templates:
                return templates[language]
        
        # If custom text provided, translate it
        if custom_text:
            try:
                return await self.translator.translate_text(custom_text, 'english', language)
            except Exception as e:
                logger.warning(f"Failed to translate custom response: {str(e)}")
                return custom_text
        
        # Fallback to English if available
        if response_key in self.response_templates and 'english' in self.response_templates[response_key]:
            english_response = self.response_templates[response_key]['english']
            try:
                return await self.translator.translate_text(english_response, 'english', language)
            except Exception as e:
                logger.warning(f"Failed to translate fallback response: {str(e)}")
                return english_response
        
        # Last resort - return empty or default message
        return "I'm sorry, I couldn't process your request in your preferred language."


class LanguageManager:
    """Main language management class"""
    
    def __init__(self):
        self.detector = LanguageDetector()
        self.translator = MultilingualTranslator()
        self.localizer = ResponseLocalizer(self.translator)
    
    async def process_user_input(self, text: str, user_language: Optional[str] = None) -> Tuple[str, str]:
        """Process user input and return detected language and potentially translated text"""
        # Detect language if not provided
        detected_language = user_language or self.detector.detect_language(text)
        
        # If user's language is not English, translate to English for NLP processing
        if detected_language != 'english':
            try:
                english_text = await self.translator.translate_text(text, detected_language, 'english')
                return detected_language, english_text
            except Exception as e:
                logger.warning(f"Failed to translate input to English: {str(e)}")
                return detected_language, text
        
        return detected_language, text
    
    async def localize_response(self, response: str, target_language: str, response_key: Optional[str] = None) -> str:
        """Localize response to target language"""
        if target_language == 'english':
            return response
            
        return await self.localizer.get_localized_response(
            response_key or 'custom', 
            target_language, 
            custom_text=response
        )


# Global language manager instance
language_manager = LanguageManager()