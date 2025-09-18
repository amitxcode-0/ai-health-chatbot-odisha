# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is an **AI-Driven Public Health Chatbot for Odisha** - a multilingual healthcare assistant designed to educate rural and semi-urban populations about preventive healthcare, disease symptoms, and vaccination schedules. The system integrates with government health databases and provides real-time disease outbreak alerts.

**Key Technologies:**
- **NLP Framework**: Rasa Open Source 3.6.13
- **Backend**: Python/FastAPI with PostgreSQL and Redis
- **Messaging**: WhatsApp Business API and SMS gateway integration
- **Deployment**: Docker containers with comprehensive monitoring stack
- **Languages Supported**: Odia, Hindi, English

## Development Commands

### Environment Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables (copy from .env.example)
cp .env.example .env

# Download required spaCy model
python -m spacy download en_core_web_md
```

### Rasa Development Commands
```bash
# Train the NLP model
python -m rasa train

# Start Rasa server for development
python -m rasa run --enable-api --cors "*" --debug

# Start Rasa action server
python -m rasa run actions

# Test conversations interactively
python -m rasa shell

# Validate training data and configuration
python -m rasa data validate

# Test NLU model
python -m rasa test nlu

# Test conversation stories
python -m rasa test
```

### Docker Development
```bash
# Build and start all services
docker-compose up --build

# Start services in background
docker-compose up -d

# View logs for specific service
docker-compose logs health-chatbot
docker-compose logs rasa-actions
docker-compose logs postgres

# Stop all services
docker-compose down

# Rebuild specific service
docker-compose up --build health-chatbot
```

### Database Operations
```bash
# Access PostgreSQL database
docker-compose exec postgres psql -U chatbot_user -d health_chatbot

# Run database migrations (if Alembic is set up)
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"
```

### Testing and Quality
```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=src --cov-report=html

# Code formatting
black src/
black actions.py

# Linting
flake8 src/
flake8 actions.py

# Type checking
mypy src/
```

### Development Servers and Monitoring
- **Rasa Server**: http://localhost:5005
- **Action Server**: http://localhost:5055  
- **API Server**: http://localhost:8000
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379
- **Grafana Dashboard**: http://localhost:3000
- **Prometheus**: http://localhost:9090

## Architecture Overview

### Core Components Architecture

1. **Rasa NLP Engine** (`config.yml`, `domain.yml`)
   - Handles intent recognition and entity extraction
   - Supports multilingual processing (Odia, Hindi, English)
   - Uses BERT-based multilingual models with spaCy integration

2. **Custom Actions Layer** (`actions.py`)
   - **ActionSymptomChecker**: AI-powered symptom assessment with severity classification
   - **ActionDiseaseInfo**: Disease information retrieval from health databases
   - **ActionOutbreakAlerts**: Real-time disease outbreak notifications
   - **ActionVaccinationSchedule**: Vaccination scheduling and center location
   - **ActionLanguageChange**: Dynamic language switching capability

3. **AI Models Module** (`src/core/ai_models.py`)
   - **SymptomExtractor**: Extracts symptoms from natural language using pattern matching and NER
   - **SymptomChecker**: Provides AI-powered health assessments with emergency detection
   - Disease-symptom pattern matching for conditions like malaria, dengue, COVID-19, etc.

4. **Integration Layer** (`src/integrations/`)
   - **health_db.py**: Government health database connectivity
   - **whatsapp.py**: WhatsApp Business API integration  
   - **sms.py**: SMS gateway integration (Twilio/Vonage)

5. **Language Processing** (`src/nlp/translator.py`)
   - Multilingual support with real-time translation
   - Localized response generation for health content

### Data Flow Architecture

```
User Input → Rasa NLP → Intent/Entity Recognition → Custom Actions → 
Health DB Query → AI Assessment → Localized Response → Messaging Platform
```

### Key Configuration Areas

- **Rasa Pipeline** (`config.yml`): BERT multilingual + spaCy + DIET classifier
- **Domain** (`domain.yml`): 30+ health-specific intents, multilingual responses
- **Training Data** (`data/nlu.yml`, `data/stories.yml`): Multilingual health examples
- **Environment** (`.env`): Database, API keys, government health system integration

## Development Guidelines

### Working with Health Data
- All symptom data is anonymized before storage for disease surveillance
- Emergency symptoms trigger immediate alert protocols (108 helpline)
- Age and location factors are considered for severity assessment
- Government health database integration requires proper API credentials

### Multilingual Development
- Always provide responses in user's preferred language (stored in `user_language` slot)
- Use `language_manager.localize_response()` for dynamic translation
- Test with Odia and Hindi text in addition to English
- Health terms should be culturally appropriate and medically accurate

### Testing Health Logic
- Test emergency symptom detection thoroughly
- Verify disease pattern matching accuracy
- Validate outbreak alert mechanisms
- Test vaccination schedule accuracy
- Ensure proper handling of critical health scenarios

### Adding New Health Features
1. Update `domain.yml` with new intents/entities
2. Add training examples to `data/nlu.yml` in all three languages
3. Create stories in `data/stories.yml` for conversation flows
4. Implement custom actions in `actions.py`
5. Update health pattern matching in `src/core/ai_models.py`
6. Test thoroughly with multilingual data

### Integration Points
- Government health databases expect specific data formats
- WhatsApp Business API has rate limiting considerations
- SMS gateway integration requires careful message formatting
- Disease surveillance reporting must maintain user privacy

### Monitoring and Analytics
- Health interaction patterns are tracked for public health insights
- Emergency response effectiveness is monitored
- Multilingual usage analytics help improve language support
- Disease outbreak correlation is analyzed for early warning systems

## Project-Specific Considerations

- This is a government health initiative requiring high reliability and accuracy
- User privacy and data security are paramount - all health data must be anonymized
- Emergency detection must be highly sensitive - false negatives are more dangerous than false positives
- The system serves rural populations, so simple language and robust error handling are essential
- Integration with government systems requires adherence to official health protocols and data formats