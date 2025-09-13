# AI-Driven Public Health Chatbot for Odisha

**Problem Statement ID:** 25049  
**Organization:** Government of Odisha - Electronics & IT Department  
**Category:** MedTech/BioTech/HealthTech

## Overview

A multilingual AI chatbot designed to educate rural and semi-urban populations in Odisha about preventive healthcare, disease symptoms, and vaccination schedules. The system integrates with government health databases and provides real-time alerts for disease outbreaks.

## Key Features

- **Multilingual Support**: Supports Odia, Hindi, and English for maximum accessibility
- **WhatsApp & SMS Integration**: Reaches users through familiar messaging platforms
- **Real-time Health Alerts**: Government database integration for outbreak notifications
- **Preventive Healthcare Education**: Interactive content on disease prevention
- **Vaccination Scheduling**: Personalized vaccination reminders and schedules
- **Symptom Assessment**: AI-powered preliminary health assessments

## Expected Outcomes

- 80% accuracy in answering health queries
- 20% increase in health awareness in target communities
- Wide reach through WhatsApp and SMS channels
- Integration with government health databases

## Technical Architecture

### Core Components

1. **NLP Engine**: Rasa-based conversational AI
2. **Language Processing**: Multi-language intent recognition and response generation
3. **Health Data Integration**: APIs for government health databases
4. **Messaging Platforms**: WhatsApp Business API and SMS gateway integration
5. **Alert System**: Real-time outbreak notification system
6. **Analytics Dashboard**: Usage tracking and health impact metrics

### Tech Stack

- **NLP Framework**: Rasa Open Source
- **Backend**: Python/FastAPI
- **Database**: PostgreSQL with Redis caching
- **Message Queue**: Celery with Redis
- **Deployment**: Docker containers on cloud platforms
- **Monitoring**: Prometheus + Grafana

## Project Structure

```
├── src/
│   ├── core/           # Core chatbot logic
│   ├── nlp/            # NLP models and processing
│   ├── integrations/   # External API integrations
│   └── api/            # REST API endpoints
├── data/
│   ├── training/       # Training data for NLP models
│   └── health_db/      # Health database schemas
├── models/
│   └── trained/        # Trained ML models
├── config/
│   └── languages/      # Language-specific configurations
├── tests/              # Test suites
├── docs/               # Documentation
├── scripts/            # Utility scripts
└── deployment/         # Deployment configurations
```

## Getting Started

### Prerequisites

- Python 3.8+
- Docker & Docker Compose
- Access to government health databases
- WhatsApp Business API credentials

### Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure environment variables
4. Train initial NLP models: `python scripts/train_models.py`
5. Start the application: `docker-compose up`

## Development Roadmap

### Phase 1: Core Development
- [x] Project setup and structure
- [ ] Basic NLP model implementation
- [ ] Health database integration
- [ ] WhatsApp/SMS integration

### Phase 2: AI Enhancement
- [ ] Advanced symptom assessment
- [ ] Personalized health recommendations
- [ ] Multi-language model training
- [ ] Real-time alert system

### Phase 3: Deployment & Scaling
- [ ] Cloud deployment
- [ ] Performance optimization
- [ ] User analytics dashboard
- [ ] Community feedback integration

## Contributing

This project is developed for the Government of Odisha's public health initiative. For contributions, please follow the established coding standards and submit pull requests for review.

## License

Government of Odisha - Electronics & IT Department

## Contact

For technical queries and project support, please contact the project team.