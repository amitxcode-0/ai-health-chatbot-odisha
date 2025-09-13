"""
SMS Integration for AI Health Chatbot
Provides SMS-based healthcare communication for areas with limited smartphone access
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from twilio.rest import Client as TwilioClient
from twilio.base.exceptions import TwilioException
import vonage
from ..core.config import settings
from ..core.exceptions import SMSError

logger = logging.getLogger(__name__)


class SMSMessage:
    """SMS message structure"""
    
    def __init__(self, phone_number: str, content: str, message_type: str = "text"):
        self.phone_number = phone_number
        self.content = content
        self.message_type = message_type
        self.timestamp = datetime.now()


class TwilioSMSClient:
    """Twilio SMS client for health notifications"""
    
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.phone_number = settings.TWILIO_PHONE_NUMBER
        self.client = None
        
        if self.account_sid and self.auth_token:
            self.client = TwilioClient(self.account_sid, self.auth_token)
    
    async def send_sms(self, to_number: str, message: str) -> bool:
        """Send SMS message"""
        if not self.client:
            logger.error("Twilio client not initialized")
            return False
        
        try:
            # Clean phone number format
            if not to_number.startswith('+'):
                to_number = '+91' + to_number  # Indian country code
            
            message_obj = self.client.messages.create(
                body=message,
                from_=self.phone_number,
                to=to_number
            )
            
            logger.info(f"SMS sent successfully to {to_number}, SID: {message_obj.sid}")
            return True
            
        except TwilioException as e:
            logger.error(f"Twilio SMS error: {str(e)}")
            raise SMSError(f"Twilio SMS failed: {str(e)}")
        except Exception as e:
            logger.error(f"SMS sending error: {str(e)}")
            raise SMSError(f"SMS failed: {str(e)}")


class VonageSMSClient:
    """Vonage (formerly Nexmo) SMS client as alternative"""
    
    def __init__(self):
        self.api_key = getattr(settings, 'VONAGE_API_KEY', None)
        self.api_secret = getattr(settings, 'VONAGE_API_SECRET', None)
        self.client = None
        
        if self.api_key and self.api_secret:
            self.client = vonage.Client(key=self.api_key, secret=self.api_secret)
    
    async def send_sms(self, to_number: str, message: str) -> bool:
        """Send SMS via Vonage"""
        if not self.client:
            logger.error("Vonage client not initialized")
            return False
        
        try:
            # Clean phone number format
            if not to_number.startswith('91'):
                to_number = '91' + to_number.lstrip('+')
            
            sms = vonage.Sms(self.client)
            response = sms.send_message({
                "from": "Odisha Health",
                "to": to_number,
                "text": message,
            })
            
            if response["messages"][0]["status"] == "0":
                logger.info(f"Vonage SMS sent successfully to {to_number}")
                return True
            else:
                logger.error(f"Vonage SMS failed: {response['messages'][0]['error-text']}")
                return False
                
        except Exception as e:
            logger.error(f"Vonage SMS error: {str(e)}")
            raise SMSError(f"Vonage SMS failed: {str(e)}")


class SMSHealthBot:
    """Health-specific SMS bot functionality"""
    
    def __init__(self):
        self.provider = settings.SMS_PROVIDER.lower()
        
        if self.provider == "twilio":
            self.sms_client = TwilioSMSClient()
        elif self.provider == "vonage":
            self.sms_client = VonageSMSClient()
        else:
            logger.warning(f"Unknown SMS provider: {self.provider}, defaulting to Twilio")
            self.sms_client = TwilioSMSClient()
    
    async def send_health_alert(self, phone_number: str, alert_type: str, 
                              message: str, language: str = "en") -> bool:
        """Send health alert via SMS"""
        # Format alert message
        alert_prefixes = {
            "en": {
                "outbreak": "HEALTH ALERT: Disease Outbreak",
                "vaccination": "VACCINATION REMINDER",
                "emergency": "EMERGENCY HEALTH NOTICE",
                "seasonal": "SEASONAL HEALTH ADVISORY",
                "prevention": "HEALTH PREVENTION TIPS"
            },
            "hi": {
                "outbreak": "स्वास्थ्य चेतावनी: बीमारी का प्रकोप",
                "vaccination": "टीकाकरण अनुस्मारक", 
                "emergency": "आपातकालीन स्वास्थ्य सूचना",
                "seasonal": "मौसमी स्वास्थ्य सलाह",
                "prevention": "स्वास्थ्य बचाव युक्तियाँ"
            },
            "or": {
                "outbreak": "ସ୍ୱାସ୍ଥ୍ୟ ସତର୍କତା: ରୋଗ ବିସ୍ତାର",
                "vaccination": "ଟିକାକରଣ ମନେରଖିବା",
                "emergency": "ଜରୁରୀକାଳୀନ ସ୍ୱାସ୍ଥ୍ୟ ସୂଚନା",
                "seasonal": "ଋତୁ ସ୍ୱାସ୍ଥ୍ୟ ପରାମର୍ଶ", 
                "prevention": "ସ୍ୱାସ୍ଥ୍ୟ ରକ୍ଷା ପରାମର୍ଶ"
            }
        }
        
        prefix = alert_prefixes.get(language, alert_prefixes["en"]).get(alert_type, "HEALTH NOTICE")
        formatted_message = f"{prefix}\n\n{message}\n\nOdisha Health Dept"
        
        # Limit SMS to 160 characters for basic SMS
        if len(formatted_message) > 160:
            formatted_message = formatted_message[:157] + "..."
        
        return await self.sms_client.send_sms(phone_number, formatted_message)
    
    async def send_symptom_checker_response(self, phone_number: str, 
                                          assessment: Dict[str, Any]) -> bool:
        """Send simplified symptom assessment via SMS"""
        severity = assessment.get("severity", "mild")
        
        if severity == "emergency":
            message = "MEDICAL EMERGENCY! Call 108 immediately or visit nearest hospital. Odisha Health"
        elif severity == "severe":
            message = "Severe symptoms detected. Please consult doctor immediately. Emergency: 108. Odisha Health"
        elif severity == "moderate":
            message = "Moderate symptoms. Recommend medical consultation. Monitor symptoms closely. Odisha Health"
        else:
            message = "Mild symptoms. Rest, hydrate, monitor. Consult doctor if worsens. Emergency: 108. Odisha Health"
        
        return await self.sms_client.send_sms(phone_number, message)
    
    async def send_vaccination_reminder(self, phone_number: str, 
                                      vaccination_data: Dict[str, Any]) -> bool:
        """Send vaccination reminder via SMS"""
        vaccine_name = vaccination_data.get("vaccine_name", "")
        due_date = vaccination_data.get("due_date", "")
        center_name = vaccination_data.get("center_name", "")
        
        message = f"VACCINATION REMINDER\n"
        message += f"Vaccine: {vaccine_name}\n"
        if due_date:
            message += f"Due: {due_date}\n"
        if center_name:
            message += f"Center: {center_name}\n"
        message += "Odisha Health Dept"
        
        return await self.sms_client.send_sms(phone_number, message)
    
    async def send_outbreak_notification(self, phone_number: str, 
                                       outbreak_data: Dict[str, Any]) -> bool:
        """Send disease outbreak notification"""
        disease_name = outbreak_data.get("disease_name", "")
        location = outbreak_data.get("location", "")
        alert_level = outbreak_data.get("alert_level", "")
        
        message = f"OUTBREAK ALERT - {alert_level}\n"
        message += f"Disease: {disease_name}\n"
        message += f"Location: {location}\n"
        message += "Take preventive measures. Emergency: 108\n"
        message += "Odisha Health"
        
        return await self.sms_client.send_sms(phone_number, message)
    
    async def send_prevention_tips(self, phone_number: str, tips: List[str], 
                                 language: str = "en") -> bool:
        """Send prevention tips via SMS"""
        prevention_headers = {
            "en": "HEALTH PREVENTION TIPS",
            "hi": "स्वास्थ्य बचाव युक्तियाँ",
            "or": "ସ୍ୱାସ୍ଥ୍ୟ ରକ୍ଷା ପରାମର୍ଶ"
        }
        
        header = prevention_headers.get(language, prevention_headers["en"])
        message = f"{header}\n"
        
        # Include top 3 tips to fit SMS limit
        for i, tip in enumerate(tips[:3], 1):
            message += f"{i}. {tip}\n"
        
        message += "Odisha Health Dept"
        
        # Ensure SMS length
        if len(message) > 160:
            message = message[:157] + "..."
        
        return await self.sms_client.send_sms(phone_number, message)
    
    async def send_emergency_contacts(self, phone_number: str, 
                                    contacts: Dict[str, str]) -> bool:
        """Send emergency contact numbers"""
        message = "EMERGENCY CONTACTS\n"
        message += f"Ambulance: {contacts.get('ambulance', '108')}\n"
        message += f"Police: {contacts.get('police', '100')}\n"
        message += f"Health Helpline: {contacts.get('health_helpline', '104')}\n"
        message += "Save these numbers!"
        
        return await self.sms_client.send_sms(phone_number, message)
    
    async def send_bulk_sms(self, phone_numbers: List[str], message: str) -> Dict[str, bool]:
        """Send bulk SMS to multiple recipients"""
        results = {}
        
        for phone_number in phone_numbers:
            try:
                success = await self.sms_client.send_sms(phone_number, message)
                results[phone_number] = success
                
                # Add small delay to avoid rate limiting
                await asyncio.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Bulk SMS failed for {phone_number}: {str(e)}")
                results[phone_number] = False
        
        return results
    
    async def send_language_selection_sms(self, phone_number: str) -> bool:
        """Send language selection options via SMS"""
        message = "Odisha Health Assistant\n"
        message += "Select Language:\n"
        message += "Reply: 1=English, 2=Hindi, 3=Odia\n"
        message += "ଭାଷା ବାଛନ୍ତୁ: ୧=ଇଂରାଜୀ, ୨=ହିନ୍ଦୀ, ୩=ଓଡ଼ିଆ"
        
        return await self.sms_client.send_sms(phone_number, message)


class SMSWebhookHandler:
    """Handle incoming SMS messages"""
    
    def __init__(self, sms_health_bot: SMSHealthBot):
        self.health_bot = sms_health_bot
    
    def parse_twilio_webhook(self, form_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse incoming Twilio SMS webhook"""
        try:
            return {
                "message_sid": form_data.get("MessageSid"),
                "from": form_data.get("From"),
                "to": form_data.get("To"),
                "body": form_data.get("Body", "").strip(),
                "timestamp": datetime.now()
            }
        except Exception as e:
            logger.error(f"Failed to parse Twilio webhook: {str(e)}")
            return None
    
    def parse_vonage_webhook(self, json_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse incoming Vonage SMS webhook"""
        try:
            return {
                "message_id": json_data.get("messageId"),
                "from": json_data.get("msisdn"),
                "to": json_data.get("to"),
                "body": json_data.get("text", "").strip(),
                "timestamp": datetime.now()
            }
        except Exception as e:
            logger.error(f"Failed to parse Vonage webhook: {str(e)}")
            return None
    
    async def process_incoming_sms(self, sms_data: Dict[str, Any]) -> Optional[str]:
        """Process incoming SMS and generate response"""
        body = sms_data.get("body", "").lower().strip()
        phone_number = sms_data.get("from", "")
        
        # Simple keyword-based responses for SMS
        if any(word in body for word in ["help", "start", "menu"]):
            response = "Odisha Health Assistant\nReply:\nSYMPTOMS - Report symptoms\nVACCINE - Vaccination info\nALERTS - Health alerts\nEMERGENCY - Emergency help"
            
        elif "emergency" in body:
            response = "EMERGENCY NUMBERS\nAmbulance: 108\nPolice: 100\nHealth Helpline: 104\nFire: 101\nWomen Helpline: 181"
            
        elif "symptom" in body:
            response = "Describe your symptoms in detail. Include:\n- What symptoms?\n- How long?\n- Severity (mild/severe)?\n- Your location?\nWe'll assess and advise."
            
        elif "vaccine" in body or "vaccination" in body:
            response = "For vaccination info, please provide:\n- Your age\n- Location (district/city)\n- Vaccine type needed\nWe'll find nearest centers."
            
        elif "alert" in body:
            response = "Current health alerts for your area will be sent. Please share your location (district/city) for specific alerts."
            
        elif any(lang in body for lang in ["1", "english"]):
            response = "Language set to English. How can I help you today? Reply HELP for options."
            
        elif any(lang in body for lang in ["2", "hindi", "हिंदी"]):
            response = "भाषा हिंदी सेट की गई। आज मैं आपकी कैसे मदद कर सकता हूं? विकल्पों के लिए HELP भेजें।"
            
        elif any(lang in body for lang in ["3", "odia", "ଓଡ଼ିଆ"]):
            response = "ଭାଷା ଓଡ଼ିଆରେ ସେଟ କରାଗଲା | ଆଜି ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାୟ୍ୟ କରିପାରିବି? ବିକଳ୍ପ ପାଇଁ HELP ପଠାନ୍ତୁ |"
            
        else:
            response = "Thank you for contacting Odisha Health Assistant. Reply HELP for options or describe your health concern."
        
        return response


# Global SMS instances
sms_health_bot = SMSHealthBot()
sms_webhook_handler = SMSWebhookHandler(sms_health_bot)