"""
Custom exceptions for AI Health Chatbot
"""


class HealthChatbotException(Exception):
    """Base exception for health chatbot"""
    pass


class HealthDataError(HealthChatbotException):
    """Exception for health database integration errors"""
    pass


class TranslationError(HealthChatbotException):
    """Exception for language translation errors"""
    pass


class WhatsAppError(HealthChatbotException):
    """Exception for WhatsApp integration errors"""
    pass


class SMSError(HealthChatbotException):
    """Exception for SMS integration errors"""
    pass


class RasaError(HealthChatbotException):
    """Exception for Rasa NLP errors"""
    pass


class ValidationError(HealthChatbotException):
    """Exception for data validation errors"""
    pass


class AuthenticationError(HealthChatbotException):
    """Exception for authentication errors"""
    pass