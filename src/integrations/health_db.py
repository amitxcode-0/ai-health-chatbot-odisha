"""
Health Database Integration Module
Integrates with Government of Odisha health databases for real-time health data
"""

import asyncio
import httpx
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from pydantic import BaseModel
from ..core.config import settings
from ..core.exceptions import HealthDataError

logger = logging.getLogger(__name__)


class DiseaseOutbreak(BaseModel):
    """Disease outbreak data model"""
    disease_name: str
    location: str
    district: str
    cases_count: int
    severity_level: str
    outbreak_date: datetime
    alert_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    prevention_measures: List[str]
    vaccination_required: bool


class VaccinationCenter(BaseModel):
    """Vaccination center data model"""
    center_id: str
    name: str
    location: str
    district: str
    available_vaccines: List[str]
    contact_number: str
    operating_hours: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class HealthAlert(BaseModel):
    """Health alert data model"""
    alert_id: str
    title: str
    description: str
    alert_type: str  # OUTBREAK, VACCINATION, EMERGENCY, SEASONAL
    location: Optional[str] = None
    priority: str  # LOW, MEDIUM, HIGH, CRITICAL
    valid_until: datetime
    action_required: List[str]


class HealthDatabaseClient:
    """Client for integrating with Government health databases"""
    
    def __init__(self):
        self.base_url = settings.HEALTH_DB_API_URL
        self.api_key = settings.HEALTH_DB_API_KEY
        self.client_id = settings.HEALTH_DB_CLIENT_ID
        self.client_secret = settings.HEALTH_DB_CLIENT_SECRET
        self.timeout = 30.0
        
    async def _get_headers(self) -> Dict[str, str]:
        """Generate authentication headers"""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "X-Client-ID": self.client_id,
            "Content-Type": "application/json",
            "User-Agent": "Odisha-Health-Chatbot/1.0"
        }
    
    async def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make authenticated API request"""
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = await self._get_headers()
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, headers=headers, params=params or {})
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"Health DB API error {e.response.status_code}: {e.response.text}")
            raise HealthDataError(f"API request failed: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Health DB connection error: {str(e)}")
            raise HealthDataError(f"Connection failed: {str(e)}")
    
    async def get_disease_outbreaks(self, location: Optional[str] = None, 
                                 district: Optional[str] = None) -> List[DiseaseOutbreak]:
        """Get current disease outbreaks"""
        params = {}
        if location:
            params["location"] = location
        if district:
            params["district"] = district
            
        try:
            data = await self._make_request("outbreaks/current", params)
            outbreaks = []
            
            for outbreak_data in data.get("outbreaks", []):
                outbreak = DiseaseOutbreak(
                    disease_name=outbreak_data["disease_name"],
                    location=outbreak_data["location"],
                    district=outbreak_data["district"],
                    cases_count=outbreak_data["cases_count"],
                    severity_level=outbreak_data["severity_level"],
                    outbreak_date=datetime.fromisoformat(outbreak_data["outbreak_date"]),
                    alert_level=outbreak_data["alert_level"],
                    prevention_measures=outbreak_data.get("prevention_measures", []),
                    vaccination_required=outbreak_data.get("vaccination_required", False)
                )
                outbreaks.append(outbreak)
                
            return outbreaks
        except Exception as e:
            logger.error(f"Error fetching outbreaks: {str(e)}")
            return []
    
    async def get_vaccination_centers(self, location: Optional[str] = None,
                                   vaccine_type: Optional[str] = None) -> List[VaccinationCenter]:
        """Get nearby vaccination centers"""
        params = {}
        if location:
            params["location"] = location
        if vaccine_type:
            params["vaccine_type"] = vaccine_type
            
        try:
            data = await self._make_request("vaccination/centers", params)
            centers = []
            
            for center_data in data.get("centers", []):
                center = VaccinationCenter(
                    center_id=center_data["center_id"],
                    name=center_data["name"],
                    location=center_data["location"],
                    district=center_data["district"],
                    available_vaccines=center_data["available_vaccines"],
                    contact_number=center_data["contact_number"],
                    operating_hours=center_data["operating_hours"],
                    latitude=center_data.get("latitude"),
                    longitude=center_data.get("longitude")
                )
                centers.append(center)
                
            return centers
        except Exception as e:
            logger.error(f"Error fetching vaccination centers: {str(e)}")
            return []
    
    async def get_health_alerts(self, location: Optional[str] = None) -> List[HealthAlert]:
        """Get current health alerts"""
        params = {}
        if location:
            params["location"] = location
            
        try:
            data = await self._make_request("alerts/current", params)
            alerts = []
            
            for alert_data in data.get("alerts", []):
                alert = HealthAlert(
                    alert_id=alert_data["alert_id"],
                    title=alert_data["title"],
                    description=alert_data["description"],
                    alert_type=alert_data["alert_type"],
                    location=alert_data.get("location"),
                    priority=alert_data["priority"],
                    valid_until=datetime.fromisoformat(alert_data["valid_until"]),
                    action_required=alert_data.get("action_required", [])
                )
                alerts.append(alert)
                
            return alerts
        except Exception as e:
            logger.error(f"Error fetching health alerts: {str(e)}")
            return []
    
    async def get_disease_info(self, disease_name: str, language: str = "english") -> Dict[str, Any]:
        """Get detailed disease information"""
        params = {
            "disease": disease_name,
            "language": language
        }
        
        try:
            data = await self._make_request("diseases/info", params)
            return data.get("disease_info", {})
        except Exception as e:
            logger.error(f"Error fetching disease info for {disease_name}: {str(e)}")
            return {}
    
    async def get_vaccination_schedule(self, age: Optional[str] = None,
                                    location: Optional[str] = None) -> Dict[str, Any]:
        """Get vaccination schedule based on age"""
        params = {}
        if age:
            params["age"] = age
        if location:
            params["location"] = location
            
        try:
            data = await self._make_request("vaccination/schedule", params)
            return data.get("schedule", {})
        except Exception as e:
            logger.error(f"Error fetching vaccination schedule: {str(e)}")
            return {}
    
    async def report_symptom_data(self, symptoms: List[str], location: str,
                                age: Optional[str] = None, severity: Optional[str] = None) -> bool:
        """Report anonymized symptom data for surveillance"""
        payload = {
            "symptoms": symptoms,
            "location": location,
            "timestamp": datetime.now().isoformat(),
            "age_group": age,
            "severity": severity
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                headers = await self._get_headers()
                response = await client.post(
                    f"{self.base_url}/surveillance/report",
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                return True
        except Exception as e:
            logger.error(f"Error reporting symptom data: {str(e)}")
            return False
    
    async def get_emergency_contacts(self, location: str) -> Dict[str, Any]:
        """Get emergency contact numbers for location"""
        params = {"location": location}
        
        try:
            data = await self._make_request("emergency/contacts", params)
            return data.get("contacts", {})
        except Exception as e:
            logger.error(f"Error fetching emergency contacts: {str(e)}")
            return {
                "ambulance": "108",
                "police": "100",
                "fire": "101",
                "health_helpline": "104"
            }


# Singleton instance
health_db_client = HealthDatabaseClient()