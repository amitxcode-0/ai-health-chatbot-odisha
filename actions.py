"""
Rasa Custom Actions for AI Health Chatbot
Implements health-specific actions for symptom checking, disease info, vaccination, etc.
"""

import asyncio
import logging
from typing import Any, Text, Dict, List, Optional
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet, FollowupAction, Restarted
from rasa_sdk.forms import FormValidationAction

from src.integrations.health_db import health_db_client
from src.integrations.whatsapp import whatsapp_health_bot
from src.integrations.sms import sms_health_bot
from src.nlp.translator import language_manager
from src.core.ai_models import SymptomChecker, DiseaseClassifier

logger = logging.getLogger(__name__)


class ActionSymptomChecker(Action):
    """Custom action for symptom assessment"""

    def name(self) -> Text:
        return "action_symptom_checker"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            # Get user information
            user_language = tracker.get_slot("user_language") or "english"
            user_location = tracker.get_slot("user_location")
            user_age = tracker.get_slot("user_age")
            reported_symptoms = tracker.get_slot("reported_symptoms") or []
            
            # Get latest message
            latest_message = tracker.latest_message.get('text', '')
            
            # Initialize symptom checker
            symptom_checker = SymptomChecker()
            
            # Extract symptoms from message if not in slots
            if not reported_symptoms:
                reported_symptoms = await symptom_checker.extract_symptoms(latest_message)
            
            if not reported_symptoms:
                response = await language_manager.localize_response(
                    "Please describe your symptoms in detail so I can help assess them better.",
                    user_language,
                    "symptom_request"
                )
                dispatcher.utter_message(text=response)
                return []
            
            # Perform symptom assessment
            assessment = await symptom_checker.assess_symptoms(
                symptoms=reported_symptoms,
                age=user_age,
                location=user_location,
                language=user_language
            )
            
            severity = assessment.get("severity", "mild")
            recommendations = assessment.get("recommendations", [])
            emergency = assessment.get("emergency", False)
            
            # Handle emergency cases
            if emergency or severity == "emergency":
                emergency_response = await language_manager.localize_response(
                    "⚠️ This seems like a medical emergency! Please contact emergency services immediately at 108 or visit the nearest hospital.",
                    user_language,
                    "emergency"
                )
                dispatcher.utter_message(text=emergency_response)
                
                # Get emergency contacts
                emergency_contacts = await health_db_client.get_emergency_contacts(user_location or "Bhubaneswar")
                
                contact_info = f"\n\n🚨 Emergency Contacts:\n"
                contact_info += f"Ambulance: {emergency_contacts.get('ambulance', '108')}\n"
                contact_info += f"Health Helpline: {emergency_contacts.get('health_helpline', '104')}"
                
                dispatcher.utter_message(text=contact_info)
                
                # Report anonymized data for surveillance
                await health_db_client.report_symptom_data(
                    symptoms=reported_symptoms,
                    location=user_location or "Unknown",
                    age=user_age,
                    severity="emergency"
                )
                
                return [SlotSet("last_assessment_severity", "emergency")]
            
            # Generate localized response
            response = await self._generate_assessment_response(
                assessment, user_language, recommendations
            )
            
            dispatcher.utter_message(text=response)
            
            # Report symptom data for surveillance (anonymized)
            await health_db_client.report_symptom_data(
                symptoms=reported_symptoms,
                location=user_location or "Unknown",
                age=user_age,
                severity=severity
            )
            
            return [
                SlotSet("last_assessment_severity", severity),
                SlotSet("reported_symptoms", reported_symptoms)
            ]
            
        except Exception as e:
            logger.error(f"Symptom checker error: {str(e)}")
            error_response = await language_manager.localize_response(
                "I'm sorry, I encountered an error while assessing your symptoms. Please try again or contact a healthcare provider directly.",
                user_language or "english"
            )
            dispatcher.utter_message(text=error_response)
            return []

    async def _generate_assessment_response(self, assessment: Dict[str, Any], 
                                          language: str, recommendations: List[str]) -> str:
        """Generate localized symptom assessment response"""
        severity = assessment.get("severity", "mild")
        
        if language == "odia":
            if severity == "severe":
                response = "🏥 ଗମ୍ଭୀର ଲକ୍ଷଣ ଚିହ୍ନଟ ହୋଇଛି। ଦୟାକରି ତୁରନ୍ତ ଡାକ୍ତରଙ୍କ ସହ ପରାମର୍ଶ କରନ୍ତୁ।"
            elif severity == "moderate":
                response = "⚠️ ମଧ୍ୟମ ଲକ୍ଷଣ। ଡାକ୍ତରୀ ପରାମର୍ଶ ପାଇଁ ସୁପାରିଶ କରାଯାଇଛି।"
            else:
                response = "😊 ସାମାନ୍ୟ ଲକ୍ଷଣ। ବିଶ୍ରାମ ନିଅନ୍ତୁ ଏବଂ ଲକ୍ଷଣଗୁଡ଼ିକ ଉପରେ ନଜର ରଖନ୍ତୁ।"
        elif language == "hindi":
            if severity == "severe":
                response = "🏥 गंभीर लक्षण का पता चला है। कृपया तुरंत डॉक्टर से सलाह लें।"
            elif severity == "moderate":
                response = "⚠️ मध्यम लक्षण। चिकित्सा सलाह की सिफारिश की गई है।"
            else:
                response = "😊 हल्के लक्षण। आराम करें और लक्षणों पर नजर रखें।"
        else:  # English
            if severity == "severe":
                response = "🏥 Severe symptoms detected. Please consult a doctor immediately."
            elif severity == "moderate":
                response = "⚠️ Moderate symptoms. Medical consultation is recommended."
            else:
                response = "😊 Mild symptoms detected. Rest and monitor your symptoms."
        
        # Add recommendations
        if recommendations:
            if language == "odia":
                response += "\n\n📋 ସୁପାରିଶ:"
            elif language == "hindi":
                response += "\n\n📋 सिफारिशें:"
            else:
                response += "\n\n📋 Recommendations:"
            
            for i, rec in enumerate(recommendations[:5], 1):
                response += f"\n{i}. {rec}"
        
        return response


class ActionDiseaseInfo(Action):
    """Provide disease information"""

    def name(self) -> Text:
        return "action_disease_info"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            user_language = tracker.get_slot("user_language") or "english"
            
            # Extract disease name from entities
            entities = tracker.latest_message.get('entities', [])
            disease_name = None
            
            for entity in entities:
                if entity['entity'] == 'disease':
                    disease_name = entity['value']
                    break
            
            if not disease_name:
                response = await language_manager.localize_response(
                    "Please tell me which disease you'd like to know about.",
                    user_language
                )
                dispatcher.utter_message(text=response)
                return []
            
            # Get disease information from health database
            disease_info = await health_db_client.get_disease_info(disease_name, user_language)
            
            if disease_info:
                response = await self._format_disease_info(disease_info, user_language)
                dispatcher.utter_message(text=response)
            else:
                response = await language_manager.localize_response(
                    f"I don't have information about {disease_name} in my database. Please consult a healthcare provider for accurate information.",
                    user_language
                )
                dispatcher.utter_message(text=response)
            
            return [SlotSet("last_queried_disease", disease_name)]
            
        except Exception as e:
            logger.error(f"Disease info error: {str(e)}")
            error_response = await language_manager.localize_response(
                "I'm sorry, I couldn't retrieve disease information right now. Please try again later.",
                user_language or "english"
            )
            dispatcher.utter_message(text=error_response)
            return []

    async def _format_disease_info(self, disease_info: Dict[str, Any], language: str) -> str:
        """Format disease information response"""
        name = disease_info.get("name", "")
        description = disease_info.get("description", "")
        symptoms = disease_info.get("symptoms", [])
        prevention = disease_info.get("prevention", [])
        treatment = disease_info.get("treatment", "")
        
        if language == "odia":
            response = f"🦠 *{name}*\n\n📝 ବର୍ଣ୍ଣନା:\n{description}"
        elif language == "hindi":
            response = f"🦠 *{name}*\n\n📝 विवरण:\n{description}"
        else:
            response = f"🦠 *{name}*\n\n📝 Description:\n{description}"
        
        if symptoms:
            if language == "odia":
                response += "\n\n🔸 ଲକ୍ଷଣ:"
            elif language == "hindi":
                response += "\n\n🔸 लक्षण:"
            else:
                response += "\n\n🔸 Symptoms:"
            
            for symptom in symptoms[:5]:
                response += f"\n• {symptom}"
        
        if prevention:
            if language == "odia":
                response += "\n\n🛡️ ରୋକଥାମ:"
            elif language == "hindi":
                response += "\n\n🛡️ रोकथाम:"
            else:
                response += "\n\n🛡️ Prevention:"
            
            for prev in prevention[:5]:
                response += f"\n• {prev}"
        
        if treatment:
            if language == "odia":
                response += f"\n\n💊 ଚିକିତ୍ସା:\n{treatment}"
            elif language == "hindi":
                response += f"\n\n💊 उपचार:\n{treatment}"
            else:
                response += f"\n\n💊 Treatment:\n{treatment}"
        
        return response


class ActionOutbreakAlerts(Action):
    """Get current disease outbreaks and alerts"""

    def name(self) -> Text:
        return "action_outbreak_alerts"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            user_language = tracker.get_slot("user_language") or "english"
            user_location = tracker.get_slot("user_location")
            
            # Extract location from entities if not in slots
            if not user_location:
                entities = tracker.latest_message.get('entities', [])
                for entity in entities:
                    if entity['entity'] == 'location':
                        user_location = entity['value']
                        break
            
            # Get outbreak alerts
            outbreaks = await health_db_client.get_disease_outbreaks(
                location=user_location
            )
            
            health_alerts = await health_db_client.get_health_alerts(
                location=user_location
            )
            
            if not outbreaks and not health_alerts:
                response = await language_manager.localize_response(
                    "Good news! There are currently no major disease outbreaks reported in your area. Stay healthy and follow preventive measures.",
                    user_language,
                    "no_alerts"
                )
                dispatcher.utter_message(text=response)
                return []
            
            response = await self._format_alert_response(outbreaks, health_alerts, user_language)
            dispatcher.utter_message(text=response)
            
            return [SlotSet("user_location", user_location)]
            
        except Exception as e:
            logger.error(f"Outbreak alerts error: {str(e)}")
            error_response = await language_manager.localize_response(
                "I'm sorry, I couldn't retrieve outbreak information right now. Please check official health department announcements.",
                user_language or "english"
            )
            dispatcher.utter_message(text=error_response)
            return []

    async def _format_alert_response(self, outbreaks: List, alerts: List, language: str) -> str:
        """Format outbreak and alert response"""
        if language == "odia":
            response = "🚨 *ସ୍ୱାସ୍ଥ୍ୟ ସତର୍କତା*\n\n"
        elif language == "hindi":
            response = "🚨 *स्वास्थ्य चेतावनी*\n\n"
        else:
            response = "🚨 *Health Alerts*\n\n"
        
        # Add outbreak information
        if outbreaks:
            if language == "odia":
                response += "📍 *ରୋଗ ବିସ୍ତାର:*\n"
            elif language == "hindi":
                response += "📍 *रोग प्रकोप:*\n"
            else:
                response += "📍 *Disease Outbreaks:*\n"
            
            for outbreak in outbreaks[:3]:
                response += f"• {outbreak.disease_name} in {outbreak.location}\n"
                response += f"  Alert Level: {outbreak.alert_level}\n"
                response += f"  Cases: {outbreak.cases_count}\n\n"
        
        # Add health alerts
        if alerts:
            if language == "odia":
                response += "⚠️ *ସ୍ୱାସ୍ଥ୍ୟ ସୂଚନା:*\n"
            elif language == "hindi":
                response += "⚠️ *स्वास्थ्य सूचना:*\n"
            else:
                response += "⚠️ *Health Advisories:*\n"
            
            for alert in alerts[:3]:
                response += f"• {alert.title}\n"
                response += f"  Priority: {alert.priority}\n\n"
        
        if language == "odia":
            response += "🛡️ ସତର୍କତା ଅବଲମ୍ବନ କରନ୍ତୁ ଏବଂ ସ୍ୱାସ୍ଥ୍ୟବିଧି ମାନନ୍ତୁ।"
        elif language == "hindi":
            response += "🛡️ सावधानी बरतें और स्वास्थ्य दिशा-निर्देशों का पालन करें।"
        else:
            response += "🛡️ Please take preventive measures and follow health guidelines."
        
        return response


class ActionVaccinationSchedule(Action):
    """Provide vaccination information and schedule"""

    def name(self) -> Text:
        return "action_vaccination_schedule"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            user_language = tracker.get_slot("user_language") or "english"
            user_location = tracker.get_slot("user_location")
            user_age = tracker.get_slot("user_age")
            
            # Get vaccination schedule and centers
            schedule = await health_db_client.get_vaccination_schedule(
                age=user_age,
                location=user_location
            )
            
            centers = await health_db_client.get_vaccination_centers(
                location=user_location
            )
            
            response = await self._format_vaccination_response(
                schedule, centers, user_language
            )
            
            dispatcher.utter_message(text=response)
            
            return []
            
        except Exception as e:
            logger.error(f"Vaccination schedule error: {str(e)}")
            error_response = await language_manager.localize_response(
                "I'm sorry, I couldn't retrieve vaccination information right now. Please contact your nearest health center.",
                user_language or "english"
            )
            dispatcher.utter_message(text=error_response)
            return []

    async def _format_vaccination_response(self, schedule: Dict, centers: List, language: str) -> str:
        """Format vaccination response"""
        if language == "odia":
            response = "💉 *ଟିକାକରଣ ସୂଚନା*\n\n"
        elif language == "hindi":
            response = "💉 *टीकाकरण जानकारी*\n\n"
        else:
            response = "💉 *Vaccination Information*\n\n"
        
        if schedule:
            if language == "odia":
                response += "📅 *ଆପଣଙ୍କ ଟିକାକରଣ କାର୍ଯ୍ୟସୂଚୀ:*\n"
            elif language == "hindi":
                response += "📅 *आपका टीकाकरण कार्यक्रम:*\n"
            else:
                response += "📅 *Your Vaccination Schedule:*\n"
            
            for vaccine, date in schedule.items():
                response += f"• {vaccine}: {date}\n"
            response += "\n"
        
        if centers:
            if language == "odia":
                response += "🏥 *ନିକଟତମ ଟିକାକରଣ କେନ୍ଦ୍ର:*\n"
            elif language == "hindi":
                response += "🏥 *निकटतम टीकाकरण केंद्र:*\n"
            else:
                response += "🏥 *Nearby Vaccination Centers:*\n"
            
            for center in centers[:3]:
                response += f"📍 {center.name}\n"
                response += f"   {center.location}\n"
                response += f"   📞 {center.contact_number}\n"
                response += f"   ⏰ {center.operating_hours}\n\n"
        
        return response


class ActionLanguageChange(Action):
    """Change user's preferred language"""

    def name(self) -> Text:
        return "action_language_change"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            # Extract language preference from entities
            entities = tracker.latest_message.get('entities', [])
            new_language = None
            
            for entity in entities:
                if entity['entity'] == 'language_preference':
                    new_language = entity['value']
                    break
            
            if not new_language:
                # Default to English if no language specified
                new_language = "english"
            
            # Send confirmation in the new language
            responses = {
                "odia": "ଭାଷା ଓଡ଼ିଆରେ ପରିବର୍ତ୍ତିତ ହେଲା। ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାୟ୍ୟ କରିପାରିବି?",
                "hindi": "भाषा हिंदी में बदल दी गई। मैं आपकी कैसे मदद कर सकता हूं?",
                "english": "Language changed to English. How can I help you today?"
            }
            
            response = responses.get(new_language, responses["english"])
            dispatcher.utter_message(text=response)
            
            return [SlotSet("user_language", new_language)]
            
        except Exception as e:
            logger.error(f"Language change error: {str(e)}")
            dispatcher.utter_message(text="Language updated. How can I help you?")
            return [SlotSet("user_language", "english")]


class ActionDefaultFallback(Action):
    """Default fallback action"""

    def name(self) -> Text:
        return "action_default_fallback"

    async def run(self, dispatcher: CollectingDispatcher,
                  tracker: Tracker,
                  domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        user_language = tracker.get_slot("user_language") or "english"
        
        fallback_responses = {
            "english": "I'm sorry, I didn't understand that. I can help you with health symptoms, disease information, vaccination schedules, and outbreak alerts. What would you like to know?",
            "hindi": "माफ करें, मैं समझ नहीं पाया। मैं स्वास्थ्य लक्षणों, बीमारी की जानकारी, टीकाकरण कार्यक्रम और प्रकोप अलर्ट के साथ आपकी मदद कर सकता हूं। आप क्या जानना चाहते हैं?",
            "odia": "ମୁଁ ଦୁଃଖିତ, ମୁଁ ତାହା ବୁଝିପାରିଲି ନାହିଁ। ମୁଁ ଆପଣଙ୍କୁ ସ୍ୱାସ୍ଥ୍ୟ ଲକ୍ଷଣ, ରୋଗ ସୂଚନା, ଟିକାକରଣ କାର୍ଯ୍ୟସୂଚୀ ଏବଂ ବିସ୍ତାର ସତର୍କତା ସହିତ ସାହାୟ୍ୟ କରିପାରିବି। ଆପଣ କଣ ଜାଣିବାକୁ ଚାହାଁନ୍ତି?"
        }
        
        response = fallback_responses.get(user_language, fallback_responses["english"])
        dispatcher.utter_message(text=response)
        
        return []