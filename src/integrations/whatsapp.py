"""
WhatsApp Business API Integration for AI Health Chatbot
Enables healthcare communication through WhatsApp for rural/semi-urban populations
"""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any
import httpx
from datetime import datetime
from ..core.config import settings
from ..core.exceptions import WhatsAppError

logger = logging.getLogger(__name__)


class WhatsAppMessage:
    """WhatsApp message structure"""
    
    def __init__(self, phone_number: str, message_type: str = "text", 
                 content: str = "", media_url: Optional[str] = None):
        self.phone_number = phone_number
        self.message_type = message_type
        self.content = content
        self.media_url = media_url
        self.timestamp = datetime.now()


class WhatsAppClient:
    """WhatsApp Business API client for health chatbot"""
    
    def __init__(self):
        self.access_token = settings.WHATSAPP_ACCESS_TOKEN
        self.phone_number_id = settings.WHATSAPP_PHONE_NUMBER_ID
        self.verify_token = settings.WHATSAPP_VERIFY_TOKEN
        self.base_url = "https://graph.facebook.com/v18.0"
        self.timeout = 30.0
    
    def _get_headers(self) -> Dict[str, str]:
        """Get authentication headers"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    async def send_text_message(self, phone_number: str, text: str) -> bool:
        """Send text message via WhatsApp"""
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        headers = self._get_headers()
        
        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "text",
            "text": {
                "body": text
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                
                result = response.json()
                if result.get("messages"):
                    logger.info(f"WhatsApp message sent to {phone_number}")
                    return True
                else:
                    logger.error(f"Failed to send WhatsApp message: {result}")
                    return False
                    
        except httpx.HTTPStatusError as e:
            logger.error(f"WhatsApp API error {e.response.status_code}: {e.response.text}")
            raise WhatsAppError(f"WhatsApp API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"WhatsApp connection error: {str(e)}")
            raise WhatsAppError(f"WhatsApp connection failed: {str(e)}")
    
    async def send_template_message(self, phone_number: str, template_name: str, 
                                  language_code: str = "en", 
                                  parameters: Optional[List[str]] = None) -> bool:
        """Send template message for health alerts"""
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        headers = self._get_headers()
        
        template_components = []
        if parameters:
            template_components.append({
                "type": "body",
                "parameters": [{"type": "text", "text": param} for param in parameters]
            })
        
        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": language_code
                },
                "components": template_components
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                
                result = response.json()
                logger.info(f"WhatsApp template message sent to {phone_number}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to send WhatsApp template: {str(e)}")
            raise WhatsAppError(f"Template message failed: {str(e)}")
    
    async def send_interactive_message(self, phone_number: str, header_text: str,
                                     body_text: str, buttons: List[Dict[str, str]]) -> bool:
        """Send interactive message with buttons"""
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        headers = self._get_headers()
        
        interactive_buttons = []
        for i, button in enumerate(buttons[:3]):  # WhatsApp allows max 3 buttons
            interactive_buttons.append({
                "type": "reply",
                "reply": {
                    "id": f"btn_{i}_{button.get('id', i)}",
                    "title": button["title"]
                }
            })
        
        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "interactive",
            "interactive": {
                "type": "button",
                "header": {
                    "type": "text",
                    "text": header_text
                },
                "body": {
                    "text": body_text
                },
                "action": {
                    "buttons": interactive_buttons
                }
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                logger.info(f"WhatsApp interactive message sent to {phone_number}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to send WhatsApp interactive message: {str(e)}")
            return False
    
    async def send_location_message(self, phone_number: str, latitude: float, 
                                  longitude: float, name: str, address: str) -> bool:
        """Send location message for healthcare facilities"""
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        headers = self._get_headers()
        
        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "location",
            "location": {
                "latitude": latitude,
                "longitude": longitude,
                "name": name,
                "address": address
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                logger.info(f"WhatsApp location sent to {phone_number}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to send WhatsApp location: {str(e)}")
            return False
    
    async def mark_message_as_read(self, message_id: str) -> bool:
        """Mark incoming message as read"""
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        headers = self._get_headers()
        
        payload = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                return True
                
        except Exception as e:
            logger.error(f"Failed to mark message as read: {str(e)}")
            return False
    
    def verify_webhook(self, mode: str, token: str, challenge: str) -> Optional[str]:
        """Verify webhook for WhatsApp integration"""
        if mode == "subscribe" and token == self.verify_token:
            logger.info("WhatsApp webhook verified successfully")
            return challenge
        else:
            logger.warning("WhatsApp webhook verification failed")
            return None
    
    def parse_webhook_payload(self, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse incoming WhatsApp webhook payload"""
        try:
            entry = payload.get("entry", [])
            if not entry:
                return None
                
            changes = entry[0].get("changes", [])
            if not changes:
                return None
                
            value = changes[0].get("value", {})
            messages = value.get("messages", [])
            
            if messages:
                message = messages[0]
                return {
                    "message_id": message.get("id"),
                    "from": message.get("from"),
                    "timestamp": message.get("timestamp"),
                    "type": message.get("type"),
                    "text": message.get("text", {}).get("body", ""),
                    "button_reply": message.get("interactive", {}).get("button_reply", {}),
                    "location": message.get("location", {}),
                    "contacts": value.get("contacts", [])
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to parse WhatsApp webhook: {str(e)}")
            return None


class WhatsAppHealthBot:
    """Health-specific WhatsApp bot functionality"""
    
    def __init__(self, whatsapp_client: WhatsAppClient):
        self.client = whatsapp_client
    
    async def send_health_alert(self, phone_number: str, alert_type: str, 
                              message: str, language: str = "en") -> bool:
        """Send health alert notification"""
        # Add alert emoji based on type
        alert_emojis = {
            "outbreak": "🚨",
            "vaccination": "💉", 
            "emergency": "⚠️",
            "seasonal": "🌡️",
            "prevention": "🛡️"
        }
        
        emoji = alert_emojis.get(alert_type, "📢")
        formatted_message = f"{emoji} *Health Alert*\n\n{message}"
        
        return await self.client.send_text_message(phone_number, formatted_message)
    
    async def send_symptom_checker_response(self, phone_number: str, 
                                          assessment: Dict[str, Any]) -> bool:
        """Send symptom assessment response"""
        severity = assessment.get("severity", "mild")
        recommendations = assessment.get("recommendations", [])
        
        if severity == "emergency":
            message = "🚨 *MEDICAL EMERGENCY DETECTED*\n\n"
            message += "Please contact emergency services immediately:\n"
            message += "📞 Ambulance: 108\n"
            message += "🏥 Visit nearest hospital immediately"
        else:
            message = f"🏥 *Health Assessment*\n\n"
            message += f"Severity: {severity.title()}\n\n"
            message += "Recommendations:\n"
            for i, rec in enumerate(recommendations[:5], 1):
                message += f"{i}. {rec}\n"
            
            if severity != "mild":
                message += "\n⚠️ Please consult a healthcare provider"
        
        return await self.client.send_text_message(phone_number, message)
    
    async def send_vaccination_info(self, phone_number: str, 
                                  vaccination_data: Dict[str, Any]) -> bool:
        """Send vaccination information and center locations"""
        centers = vaccination_data.get("centers", [])
        schedule = vaccination_data.get("schedule", {})
        
        message = "💉 *Vaccination Information*\n\n"
        
        if schedule:
            message += "*Your Vaccination Schedule:*\n"
            for vaccine, date in schedule.items():
                message += f"• {vaccine}: {date}\n"
            message += "\n"
        
        if centers:
            message += "*Nearby Vaccination Centers:*\n"
            for center in centers[:3]:  # Show top 3 centers
                message += f"🏥 {center.get('name', '')}\n"
                message += f"📍 {center.get('location', '')}\n"
                message += f"📞 {center.get('contact', '')}\n"
                message += f"🕒 {center.get('hours', '')}\n\n"
        
        await self.client.send_text_message(phone_number, message)
        
        # Send location for the nearest center if available
        if centers and centers[0].get("latitude") and centers[0].get("longitude"):
            nearest = centers[0]
            await self.client.send_location_message(
                phone_number,
                float(nearest["latitude"]),
                float(nearest["longitude"]), 
                nearest.get("name", "Vaccination Center"),
                nearest.get("location", "")
            )
        
        return True
    
    async def send_language_selection(self, phone_number: str) -> bool:
        """Send language selection interactive message"""
        buttons = [
            {"id": "lang_odia", "title": "ଓଡ଼ିଆ (Odia)"},
            {"id": "lang_hindi", "title": "हिंदी (Hindi)"},
            {"id": "lang_english", "title": "English"}
        ]
        
        return await self.client.send_interactive_message(
            phone_number,
            "Language Selection",
            "Please select your preferred language:\nଦୟାକରି ଆପଣଙ୍କ ପସନ୍ଦ ଭାଷା ବାଛନ୍ତୁ:\nकृपया अपनी पसंदीदा भाषा चुनें:",
            buttons
        )
    
    async def send_menu_options(self, phone_number: str, language: str = "en") -> bool:
        """Send main menu options"""
        menu_texts = {
            "en": {
                "header": "Health Assistant Menu",
                "body": "How can I help you today? Please select an option:",
                "buttons": [
                    {"id": "symptoms", "title": "🏥 Report Symptoms"},
                    {"id": "vaccination", "title": "💉 Vaccination Info"},
                    {"id": "alerts", "title": "🚨 Health Alerts"}
                ]
            },
            "hi": {
                "header": "स्वास्थ्य सहायक मेनू",
                "body": "आज मैं आपकी कैसे मदद कर सकता हूं? कृपया एक विकल्प चुनें:",
                "buttons": [
                    {"id": "symptoms", "title": "🏥 लक्षण बताएं"},
                    {"id": "vaccination", "title": "💉 टीकाकरण"},
                    {"id": "alerts", "title": "🚨 स्वास्थ्य अलर्ट"}
                ]
            },
            "or": {
                "header": "ସ୍ୱାସ୍ଥ୍ୟ ସହାୟକ ମେନୁ",
                "body": "ଆଜି ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାୟ୍ୟ କରିପାରିବି? ଦୟାକରି ଏକ ବିକଳ୍ପ ବାଛନ୍ତୁ:",
                "buttons": [
                    {"id": "symptoms", "title": "🏥 ଲକ୍ଷଣ ଜଣାନ୍ତୁ"},
                    {"id": "vaccination", "title": "💉 ଟିକାକରଣ"},
                    {"id": "alerts", "title": "🚨 ସ୍ୱାସ୍ଥ୍ୟ ସତର୍କତା"}
                ]
            }
        }
        
        menu = menu_texts.get(language, menu_texts["en"])
        
        return await self.client.send_interactive_message(
            phone_number,
            menu["header"],
            menu["body"],
            menu["buttons"]
        )


# Global WhatsApp client instances
whatsapp_client = WhatsAppClient()
whatsapp_health_bot = WhatsAppHealthBot(whatsapp_client)