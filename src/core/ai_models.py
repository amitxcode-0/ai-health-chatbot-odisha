"""
Core AI Models for Health Query Processing
Implements symptom checking, disease classification, and health assessment
"""

import asyncio
import logging
import re
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
import spacy
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from .config import settings

logger = logging.getLogger(__name__)


class SymptomExtractor:
    """Extract symptoms from natural language text"""
    
    def __init__(self):
        # Load spaCy model for NER
        try:
            self.nlp = spacy.load("en_core_web_md")
        except OSError:
            logger.warning("spaCy model not found, using basic extraction")
            self.nlp = None
        
        # Common health symptoms database
        self.symptom_patterns = {
            'fever': ['fever', 'high temperature', 'burning', 'hot', 'ଜର', 'बुखार'],
            'cough': ['cough', 'coughing', 'କାଶ', 'खांसी'],
            'headache': ['headache', 'head pain', 'head ache', 'ମୁଣ୍ଡବିନ୍ଧା', 'सिरदर्द'],
            'sore_throat': ['sore throat', 'throat pain', 'ଗଳା ଯନ୍ତ୍ରଣା', 'गले में दर्द'],
            'nausea': ['nausea', 'feeling sick', 'vomiting', 'ବାନ୍ତି', 'मतली'],
            'diarrhea': ['diarrhea', 'loose motions', 'upset stomach', 'ତରଳ ମଳ', 'दस्त'],
            'fatigue': ['tired', 'weakness', 'fatigue', 'exhausted', 'କ୍ଳାନ୍ତି', 'थकान'],
            'body_ache': ['body ache', 'muscle pain', 'joint pain', 'ଶରୀର ଯନ୍ତ୍ରଣା', 'शरीर में दर्द'],
            'breathing_difficulty': ['breathing problem', 'shortness of breath', 'difficulty breathing', 'ନିଶ୍ୱାସ ସମସ୍ୟା', 'सांस लेने में तकलीफ'],
            'chest_pain': ['chest pain', 'heart pain', 'ଛାତି ଯନ୍ତ୍ରଣା', 'छाती में दर्द'],
            'dizziness': ['dizzy', 'dizziness', 'vertigo', 'ମୁଣ୍ଡ ଘୂରିବା', 'चक्कर आना'],
            'skin_rash': ['rash', 'skin problem', 'itching', 'ଚର୍ମ ସମସ୍ୟା', 'चकत्ते']
        }
    
    async def extract_symptoms(self, text: str) -> List[str]:
        """Extract symptoms from user input"""
        text = text.lower()
        extracted_symptoms = []
        
        # Pattern-based extraction
        for symptom, patterns in self.symptom_patterns.items():
            for pattern in patterns:
                if pattern.lower() in text:
                    extracted_symptoms.append(symptom)
                    break
        
        # NER-based extraction if spaCy is available
        if self.nlp:
            try:
                doc = self.nlp(text)
                for ent in doc.ents:
                    if ent.label_ in ['SYMPTOM', 'DISEASE', 'PERSON']:
                        # Map to known symptoms
                        mapped_symptom = self._map_entity_to_symptom(ent.text)
                        if mapped_symptom and mapped_symptom not in extracted_symptoms:
                            extracted_symptoms.append(mapped_symptom)
            except Exception as e:
                logger.warning(f"NER extraction failed: {str(e)}")
        
        return list(set(extracted_symptoms))  # Remove duplicates
    
    def _map_entity_to_symptom(self, entity_text: str) -> Optional[str]:
        """Map extracted entities to known symptoms"""
        entity_lower = entity_text.lower()
        
        for symptom, patterns in self.symptom_patterns.items():
            if any(pattern in entity_lower for pattern in patterns):
                return symptom
        
        return None


class SymptomChecker:
    """AI-powered symptom assessment"""
    
    def __init__(self):
        self.symptom_extractor = SymptomExtractor()
        
        # Severity classification rules
        self.emergency_symptoms = {
            'chest_pain', 'breathing_difficulty', 'severe_bleeding', 
            'unconsciousness', 'severe_burns', 'severe_injury'
        }
        
        self.severe_symptoms = {
            'high_fever', 'persistent_vomiting', 'severe_diarrhea',
            'severe_headache', 'severe_abdominal_pain'
        }
        
        # Disease-symptom mappings
        self.disease_patterns = {
            'malaria': ['fever', 'headache', 'body_ache', 'nausea'],
            'dengue': ['fever', 'headache', 'body_ache', 'skin_rash', 'fatigue'],
            'typhoid': ['fever', 'headache', 'abdominal_pain', 'weakness'],
            'covid19': ['fever', 'cough', 'sore_throat', 'fatigue', 'breathing_difficulty'],
            'common_cold': ['cough', 'sore_throat', 'runny_nose', 'mild_headache'],
            'flu': ['fever', 'body_ache', 'headache', 'fatigue', 'cough']
        }
    
    async def extract_symptoms(self, text: str) -> List[str]:
        """Extract symptoms from user message"""
        return await self.symptom_extractor.extract_symptoms(text)
    
    async def assess_symptoms(self, symptoms: List[str], age: Optional[str] = None,
                            location: Optional[str] = None, language: str = "english") -> Dict[str, Any]:
        """Assess symptoms and provide recommendations"""
        
        if not symptoms:
            return {
                "severity": "unknown",
                "emergency": False,
                "recommendations": ["Please describe your symptoms in detail for better assessment"],
                "possible_conditions": []
            }
        
        # Check for emergency symptoms
        emergency = any(symptom in self.emergency_symptoms for symptom in symptoms)
        
        # Assess severity
        severity = self._assess_severity(symptoms, age)
        
        # Get possible conditions
        possible_conditions = self._match_conditions(symptoms)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(
            symptoms, severity, age, location, language
        )
        
        return {
            "severity": severity,
            "emergency": emergency,
            "symptoms": symptoms,
            "possible_conditions": possible_conditions,
            "recommendations": recommendations,
            "assessment_time": datetime.now().isoformat()
        }
    
    def _assess_severity(self, symptoms: List[str], age: Optional[str] = None) -> str:
        """Assess symptom severity"""
        
        # Emergency check
        if any(symptom in self.emergency_symptoms for symptom in symptoms):
            return "emergency"
        
        # Severe symptoms check
        severe_count = sum(1 for symptom in symptoms if symptom in self.severe_symptoms)
        total_symptoms = len(symptoms)
        
        # Age-based severity adjustment
        age_factor = 1.0
        if age:
            try:
                age_num = int(age)
                if age_num > 60 or age_num < 5:
                    age_factor = 1.5  # Higher risk for elderly and children
            except ValueError:
                pass
        
        # Calculate severity score
        severity_score = (severe_count + total_symptoms * 0.5) * age_factor
        
        if severity_score >= 4:
            return "severe"
        elif severity_score >= 2:
            return "moderate"
        else:
            return "mild"
    
    def _match_conditions(self, symptoms: List[str]) -> List[Dict[str, Any]]:
        """Match symptoms to possible conditions"""
        condition_scores = {}
        
        for condition, condition_symptoms in self.disease_patterns.items():
            # Calculate match score
            matched_symptoms = set(symptoms) & set(condition_symptoms)
            if matched_symptoms:
                score = len(matched_symptoms) / len(condition_symptoms)
                condition_scores[condition] = {
                    "score": score,
                    "matched_symptoms": list(matched_symptoms),
                    "total_symptoms": len(condition_symptoms)
                }
        
        # Sort by score
        sorted_conditions = sorted(
            condition_scores.items(),
            key=lambda x: x[1]["score"],
            reverse=True
        )
        
        return [
            {
                "condition": condition,
                "confidence": data["score"],
                "matched_symptoms": data["matched_symptoms"]
            }
            for condition, data in sorted_conditions[:3]  # Top 3 matches
        ]
    
    async def _generate_recommendations(self, symptoms: List[str], severity: str,
                                       age: Optional[str], location: Optional[str],
                                       language: str) -> List[str]:
        """Generate personalized health recommendations"""
        recommendations = []
        
        if severity == "emergency":
            if language == "odia":
                recommendations.extend([
                    "ତୁରନ୍ତ ୧୦୮ରେ ଯୋଗାଯୋଗ କରନ୍ତୁ",
                    "ନିକଟତମ ଡାକ୍ତରଖାନାକୁ ଯାଆନ୍ତୁ",
                    "କାହାରି ସାହାୟ୍ୟ ନିଅନ୍ତୁ"
                ])
            elif language == "hindi":
                recommendations.extend([
                    "तुरंत 108 पर कॉल करें",
                    "निकटतम अस्पताल जाएं",
                    "किसी की मदद लें"
                ])
            else:
                recommendations.extend([
                    "Call emergency services (108) immediately",
                    "Go to nearest hospital",
                    "Seek immediate help"
                ])
        
        elif severity == "severe":
            if language == "odia":
                recommendations.extend([
                    "ଡାକ୍ତରଙ୍କ ସହିତ ତୁରନ୍ତ ପରାମର୍ଶ କରନ୍ତୁ",
                    "ବିଶ୍ରାମ ନିଅନ୍ତୁ",
                    "ଅଧିକ ପାଣି ପିଅନ୍ତୁ"
                ])
            elif language == "hindi":
                recommendations.extend([
                    "तुरंत डॉक्टर से सलाह लें",
                    "आराम करें",
                    "अधिक पानी पिएं"
                ])
            else:
                recommendations.extend([
                    "Consult a doctor immediately",
                    "Take adequate rest",
                    "Drink plenty of fluids"
                ])
        
        elif severity == "moderate":
            if language == "odia":
                recommendations.extend([
                    "ଯଦି ଲକ୍ଷଣ ଅବିରତ ରହେ ତେବେ ଡାକ୍ତର ଦେଖାନ୍ତୁ",
                    "ବିଶ୍ରାମ ଏବଂ ପାଣି ପିଅନ୍ତୁ",
                    "ଲକ୍ଷଣ ଉପରେ ନଜର ରଖନ୍ତୁ"
                ])
            elif language == "hindi":
                recommendations.extend([
                    "लक्षण बने रहने पर डॉक्टर से मिलें",
                    "आराम करें और पानी पिएं",
                    "लक्षणों पर नजर रखें"
                ])
            else:
                recommendations.extend([
                    "See a doctor if symptoms persist",
                    "Rest and stay hydrated",
                    "Monitor your symptoms"
                ])
        
        else:  # mild
            if language == "odia":
                recommendations.extend([
                    "ପର୍ଯ୍ୟାପ୍ତ ବିଶ୍ରାମ ନିଅନ୍ତୁ",
                    "ଗରମ ପାଣି ଏବଂ ଲୁଣ ଗାର୍ଗଲ କରନ୍ତୁ",
                    "ପୁଷ୍ଟିକର ଖାଦ୍ୟ ଖାଆନ୍ତୁ"
                ])
            elif language == "hindi":
                recommendations.extend([
                    "पर्याप्त आराम करें",
                    "गुनगुने पानी से गरारा करें",
                    "पौष्टिक आहार लें"
                ])
            else:
                recommendations.extend([
                    "Get adequate rest",
                    "Gargle with warm salt water",
                    "Eat nutritious food"
                ])
        
        # Add symptom-specific recommendations
        if 'fever' in symptoms:
            if language == "odia":
                recommendations.append("ଜର କମାଇବା ପାଇଁ ଦବା ନିଅନ୍ତୁ")
            elif language == "hindi":
                recommendations.append("बुखार कम करने की दवा लें")
            else:
                recommendations.append("Take fever-reducing medication")
        
        if 'cough' in symptoms:
            if language == "odia":
                recommendations.append("ମହୁ ଏବଂ ଅଦା ଚା ପିଅନ୍ତୁ")
            elif language == "hindi":
                recommendations.append("शहद और अदरक की चाय पिएं")
            else:
                recommendations.append("Drink honey and ginger tea")
        
        return recommendations[:5]  # Limit to top 5 recommendations


class DiseaseClassifier:
    """Classify diseases based on symptoms and context"""
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.is_trained = False
        
        # Disease database
        self.disease_info = {
            'malaria': {
                'symptoms': ['fever', 'headache', 'body_ache', 'nausea', 'chills'],
                'severity': 'high',
                'contagious': False,
                'treatment': 'Antimalarial medications',
                'prevention': ['Use mosquito nets', 'Eliminate stagnant water', 'Use repellents']
            },
            'dengue': {
                'symptoms': ['fever', 'headache', 'body_ache', 'skin_rash', 'nausea'],
                'severity': 'high',
                'contagious': False,
                'treatment': 'Supportive care, paracetamol',
                'prevention': ['Remove water breeding sites', 'Use mosquito control']
            },
            'covid19': {
                'symptoms': ['fever', 'cough', 'breathing_difficulty', 'fatigue', 'sore_throat'],
                'severity': 'variable',
                'contagious': True,
                'treatment': 'Supportive care, vaccination',
                'prevention': ['Wear masks', 'Social distancing', 'Vaccination', 'Hand hygiene']
            }
        }
    
    async def classify_condition(self, symptoms: List[str], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Classify possible condition based on symptoms"""
        if not symptoms:
            return {"error": "No symptoms provided"}
        
        # Simple rule-based classification
        matches = []
        
        for disease, info in self.disease_info.items():
            disease_symptoms = set(info['symptoms'])
            user_symptoms = set(symptoms)
            
            # Calculate Jaccard similarity
            intersection = disease_symptoms & user_symptoms
            union = disease_symptoms | user_symptoms
            
            if intersection:
                similarity = len(intersection) / len(union)
                matches.append({
                    'disease': disease,
                    'confidence': similarity,
                    'matched_symptoms': list(intersection),
                    'info': info
                })
        
        # Sort by confidence
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        
        return {
            'matches': matches[:3],  # Top 3 matches
            'input_symptoms': symptoms,
            'recommendation': 'Please consult a healthcare provider for accurate diagnosis'
        }
    
    def get_disease_info(self, disease_name: str) -> Dict[str, Any]:
        """Get detailed information about a specific disease"""
        return self.disease_info.get(disease_name.lower(), {})


class HealthRiskAssessor:
    """Assess health risks based on location, season, and demographics"""
    
    def __init__(self):
        # Seasonal disease risks for Odisha
        self.seasonal_risks = {
            'monsoon': ['malaria', 'dengue', 'chikungunya', 'typhoid', 'cholera'],
            'winter': ['flu', 'pneumonia', 'common_cold'],
            'summer': ['heat_stroke', 'dehydration', 'food_poisoning']
        }
        
        # Location-specific risks
        self.location_risks = {
            'coastal': ['cyclone_health_risks', 'water_contamination'],
            'tribal': ['malnutrition', 'anemia', 'limited_healthcare_access'],
            'urban': ['air_pollution', 'lifestyle_diseases', 'stress']
        }
    
    async def assess_risk(self, location: str, age: Optional[str] = None,
                         season: Optional[str] = None) -> Dict[str, Any]:
        """Assess health risks for given parameters"""
        risks = []
        recommendations = []
        
        # Seasonal risks
        current_season = season or self._get_current_season()
        if current_season in self.seasonal_risks:
            seasonal_diseases = self.seasonal_risks[current_season]
            risks.extend(seasonal_diseases)
            
            if current_season == 'monsoon':
                recommendations.extend([
                    "Use mosquito nets",
                    "Drink boiled water",
                    "Maintain hygiene"
                ])
        
        # Age-based risks
        if age:
            try:
                age_num = int(age)
                if age_num > 60:
                    risks.extend(['diabetes', 'hypertension', 'heart_disease'])
                    recommendations.append("Regular health checkups recommended")
                elif age_num < 5:
                    risks.extend(['vaccination_due', 'nutrition_monitoring'])
                    recommendations.append("Follow vaccination schedule")
            except ValueError:
                pass
        
        return {
            'location': location,
            'season': current_season,
            'age_group': age,
            'identified_risks': list(set(risks)),
            'recommendations': recommendations,
            'assessment_date': datetime.now().isoformat()
        }
    
    def _get_current_season(self) -> str:
        """Determine current season based on date"""
        month = datetime.now().month
        
        if month in [6, 7, 8, 9]:  # June to September
            return 'monsoon'
        elif month in [12, 1, 2]:  # December to February
            return 'winter'
        else:
            return 'summer'


# Global model instances
symptom_checker = SymptomChecker()
disease_classifier = DiseaseClassifier()
health_risk_assessor = HealthRiskAssessor()