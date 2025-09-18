/*==================== HEALTH CHATBOT FRONTEND JS ====================*/

// Configuration
const CONFIG = {
    RASA_SERVER_URL: 'http://localhost:5005',
    DEFAULT_LANGUAGE: 'en',
    SUPPORTED_LANGUAGES: {
        'en': 'English',
        'hi': 'हिंदी',
        'or': 'ଓଡ଼ିଆ'
    },
    USER_ID: 'frontend_user_' + Date.now(),
    QUICK_ACTIONS: {
        'symptoms': 'I have some symptoms I want to check',
        'tips': 'Give me some health tips',
        'medicine': 'I need information about medicines'
    }
};

// Global state
let currentLanguage = CONFIG.DEFAULT_LANGUAGE;
let chatModal = null;
let isVoiceRecording = false;

/*==================== DOM CONTENT LOADED ====================*/
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/*==================== INITIALIZATION ====================*/
function initializeApp() {
    // Initialize navigation
    initializeNavigation();
    
    // Initialize chat functionality
    initializeChat();
    
    // Initialize language selector
    initializeLanguageSelector();
    
    // Initialize quick action buttons
    initializeQuickActions();
    
    // Initialize voice input
    initializeVoiceInput();
    
    // Initialize smooth scrolling
    initializeSmoothScrolling();
    
    // Initialize animations
    initializeAnimations();
    
    console.log('Health Chatbot Frontend Initialized');
}

/*==================== NAVIGATION ====================*/
function initializeNavigation() {
    const navMenu = document.getElementById('nav-menu');
    const navToggle = document.getElementById('nav-toggle');
    const navClose = document.getElementById('nav-close');
    const navLinks = document.querySelectorAll('.nav__link');

    // Show menu
    if (navToggle) {
        navToggle.addEventListener('click', () => {
            navMenu.classList.add('show-menu');
        });
    }

    // Hide menu
    if (navClose) {
        navClose.addEventListener('click', () => {
            navMenu.classList.remove('show-menu');
        });
    }

    // Hide menu when clicking nav links
    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            navMenu.classList.remove('show-menu');
            
            // Update active link
            navLinks.forEach(l => l.classList.remove('active-link'));
            link.classList.add('active-link');
        });
    });

    // Change header background on scroll
    window.addEventListener('scroll', () => {
        const header = document.querySelector('.header');
        if (window.scrollY >= 50) {
            header.style.background = 'rgba(255, 255, 255, 0.98)';
            header.style.boxShadow = '0 2px 20px rgba(76, 175, 80, 0.15)';
        } else {
            header.style.background = 'rgba(255, 255, 255, 0.95)';
            header.style.boxShadow = '0 2px 12px rgba(76, 175, 80, 0.1)';
        }
    });
}

/*==================== CHAT FUNCTIONALITY ====================*/
function initializeChat() {
    chatModal = document.getElementById('chatModal');
    const chatInput = document.getElementById('chatInput');
    const sendBtn = document.getElementById('sendBtn');
    const chatModalClose = document.getElementById('chatModalClose');
    const chatModalInput = document.getElementById('chatModalInput');
    const chatModalSend = document.getElementById('chatModalSend');

    // Main chat input event listeners
    if (chatInput) {
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                handleMainChatInput(chatInput.value);
            }
        });
    }

    if (sendBtn) {
        sendBtn.addEventListener('click', () => {
            handleMainChatInput(chatInput.value);
        });
    }

    // Modal chat event listeners
    if (chatModalClose) {
        chatModalClose.addEventListener('click', closeChatModal);
    }

    if (chatModal) {
        chatModal.addEventListener('click', (e) => {
            if (e.target === chatModal) {
                closeChatModal();
            }
        });
    }

    if (chatModalInput) {
        chatModalInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                handleModalChatInput(chatModalInput.value);
            }
        });
    }

    if (chatModalSend) {
        chatModalSend.addEventListener('click', () => {
            handleModalChatInput(chatModalInput.value);
        });
    }
}

function handleMainChatInput(message) {
    if (message.trim() === '') return;
    
    // Clear input
    const chatInput = document.getElementById('chatInput');
    if (chatInput) chatInput.value = '';
    
    // Open chat modal and start conversation
    openChatModal();
    addUserMessage(message);
    sendMessageToBot(message);
}

function handleModalChatInput(message) {
    if (message.trim() === '') return;
    
    // Clear input
    const chatModalInput = document.getElementById('chatModalInput');
    if (chatModalInput) chatModalInput.value = '';
    
    // Add user message and send to bot
    addUserMessage(message);
    sendMessageToBot(message);
}

function openChatModal() {
    if (chatModal) {
        chatModal.classList.add('active');
        document.body.style.overflow = 'hidden';
        
        // Focus on input
        const chatModalInput = document.getElementById('chatModalInput');
        if (chatModalInput) {
            setTimeout(() => chatModalInput.focus(), 100);
        }
    }
}

function closeChatModal() {
    if (chatModal) {
        chatModal.classList.remove('active');
        document.body.style.overflow = 'auto';
    }
}

function addUserMessage(message) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;

    const messageElement = createMessageElement(message, 'user');
    chatMessages.appendChild(messageElement);
    scrollToBottom(chatMessages);
}

function addBotMessage(message) {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;

    const messageElement = createMessageElement(message, 'bot');
    chatMessages.appendChild(messageElement);
    scrollToBottom(chatMessages);
}

function createMessageElement(message, sender) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${sender}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = sender === 'bot' ? '<i class="fas fa-robot"></i>' : '<i class="fas fa-user"></i>';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    content.innerHTML = `<p>${message}</p>`;
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    
    return messageDiv;
}

function scrollToBottom(element) {
    element.scrollTop = element.scrollHeight;
}

/*==================== BOT COMMUNICATION ====================*/
async function sendMessageToBot(message) {
    try {
        showTypingIndicator();
        
        // Simulate API call to Rasa server
        const response = await mockBotResponse(message);
        
        hideTypingIndicator();
        addBotMessage(response);
        
    } catch (error) {
        console.error('Error sending message to bot:', error);
        hideTypingIndicator();
        addBotMessage(getLocalizedText('error_message'));
    }
}

// Mock bot response for demonstration (replace with actual Rasa API call)
async function mockBotResponse(message) {
    // Simulate network delay
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    const lowerMessage = message.toLowerCase();
    
    // Health-specific responses based on keywords
    if (lowerMessage.includes('fever') || lowerMessage.includes('ଜର') || lowerMessage.includes('बुखार')) {
        return getLocalizedText('fever_response');
    }
    
    if (lowerMessage.includes('headache') || lowerMessage.includes('ମୁଣ୍ଡବିନ୍ଧା') || lowerMessage.includes('सिरदर्द')) {
        return getLocalizedText('headache_response');
    }
    
    if (lowerMessage.includes('vaccine') || lowerMessage.includes('ଟିକା') || lowerMessage.includes('टीका')) {
        return getLocalizedText('vaccine_response');
    }
    
    if (lowerMessage.includes('emergency') || lowerMessage.includes('ଜରୁରୀ') || lowerMessage.includes('आपातकाल')) {
        return getLocalizedText('emergency_response');
    }
    
    if (lowerMessage.includes('symptoms') || lowerMessage.includes('ଲକ୍ଷଣ') || lowerMessage.includes('लक्षण')) {
        return getLocalizedText('symptoms_response');
    }
    
    // Default response
    return getLocalizedText('default_response');
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    if (!chatMessages) return;
    
    const typingDiv = document.createElement('div');
    typingDiv.id = 'typing-indicator';
    typingDiv.className = 'chat-message bot-message';
    typingDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <p>Typing...</p>
        </div>
    `;
    
    chatMessages.appendChild(typingDiv);
    scrollToBottom(chatMessages);
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

/*==================== LANGUAGE FUNCTIONALITY ====================*/
function initializeLanguageSelector() {
    const langBtns = document.querySelectorAll('.lang-btn');
    
    langBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const lang = btn.dataset.lang;
            switchLanguage(lang);
            
            // Update active button
            langBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
        });
    });
}

function switchLanguage(lang) {
    currentLanguage = lang;
    updateUILanguage();
    
    // Show language change message in chat if open
    if (chatModal && chatModal.classList.contains('active')) {
        addBotMessage(getLocalizedText('language_changed'));
    }
}

function updateUILanguage() {
    // Update placeholders and text content based on current language
    const elements = {
        'chatInput': 'chat_placeholder',
        'chatModalInput': 'chat_placeholder'
    };
    
    Object.keys(elements).forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.placeholder = getLocalizedText(elements[id]);
        }
    });
}

function getLocalizedText(key) {
    const translations = {
        'en': {
            'chat_placeholder': 'Ask about symptoms, medicines, vaccination...',
            'error_message': 'Sorry, I encountered an error. Please try again.',
            'fever_response': '🌡️ Fever can be a sign of infection. Rest, stay hydrated, and monitor your temperature. If fever persists or is very high, consult a doctor immediately. Emergency: Call 108',
            'headache_response': '🤕 For headaches, try rest in a dark room, stay hydrated, and avoid stress. If severe or persistent, please consult a healthcare provider.',
            'vaccine_response': '💉 For vaccination information, please provide your age and location. I can help you find nearby vaccination centers and schedules.',
            'emergency_response': '🚨 This seems urgent! Please call emergency services: 108 (Ambulance) or 104 (Health Helpline) immediately.',
            'symptoms_response': 'Please describe your symptoms in detail including when they started and their severity. I can help assess them.',
            'default_response': 'Thank you for your question. I can help with symptoms, disease prevention, vaccination schedules, and health tips. How can I assist you?',
            'language_changed': 'Language changed to English. How can I help you today?'
        },
        'hi': {
            'chat_placeholder': 'लक्षणों, दवाओं, टीकाकरण के बारे में पूछें...',
            'error_message': 'माफ करें, मुझे एक त्रुटि का सामना करना पड़ा। कृपया पुनः प्रयास करें।',
            'fever_response': '🌡️ बुखार संक्रमण का संकेत हो सकता है। आराम करें, हाइड्रेटेड रहें और अपना तापमान देखते रहें। यदि बुखार बना रहता है या बहुत तेज है, तुरंत डॉक्टर से सलाह लें। आपातकाल: 108 कॉल करें',
            'headache_response': '🤕 सिरदर्द के लिए, अंधेरे कमरे में आराम करने की कोशिश करें, हाइड्रेटेड रहें और तनाव से बचें। यदि गंभीर या लगातार हो तो कृपया स्वास्थ्य सेवा प्रदाता से सलाह लें।',
            'vaccine_response': '💉 टीकाकरण की जानकारी के लिए कृपया अपनी उम्र और स्थान बताएं। मैं आपको नजदीकी टीकाकरण केंद्र और कार्यक्रम खोजने में मदद कर सकता हूं।',
            'emergency_response': '🚨 यह अत्यावश्यक लगता है! कृपया तुरंत आपातकालीन सेवाओं को कॉल करें: 108 (एम्बुलेंस) या 104 (स्वास्थ्य हेल्पलाइन)।',
            'symptoms_response': 'कृपया अपने लक्षणों का विस्तार से वर्णन करें कि वे कब शुरू हुए और उनकी गंभीरता क्या है। मैं उनका आकलन करने में मदद कर सकता हूं।',
            'default_response': 'आपके प्रश्न के लिए धन्यवाद। मैं लक्षणों, बीमारी की रोकथाम, टीकाकरण कार्यक्रम और स्वास्थ्य सुझावों में मदद कर सकता हूं। मैं आपकी कैसे सहायता कर सकता हूं?',
            'language_changed': 'भाषा हिंदी में बदल दी गई। आज मैं आपकी कैसे मदद कर सकता हूं?'
        },
        'or': {
            'chat_placeholder': 'ଲକ୍ଷଣ, ଔଷଧ, ଟିକାକରଣ ବିଷୟରେ ପଚାରନ୍ତୁ...',
            'error_message': 'ମୁଁ ଦୁଃଖିତ, ମୋର ଏକ ତ୍ରୁଟି ସାମ୍ନାକୁ ଆସିଲା | ଦୟାକରି ପୁନଃ ଚେଷ୍ଟା କରନ୍ତୁ |',
            'fever_response': '🌡️ ଜର ସଂକ୍ରମଣର ଲକ୍ଷଣ ହୋଇପାରେ। ବିଶ୍ରାମ ନିଅନ୍ତୁ, ଜଳ ପିଅନ୍ତୁ ଏବଂ ତାପମାତ୍ରା ଦେଖନ୍ତୁ। ଯଦି ଜର ରହିଥାଏ କିମ୍ବା ଅଧିକ ହୁଏ, ତୁରନ୍ତ ଡାକ୍ତରଙ୍କ ସହିତ ପରାମର୍ଶ କରନ୍ତୁ। ଜରୁରୀକାଳୀନ: 108 କଲ୍ କରନ୍ତୁ',
            'headache_response': '🤕 ମୁଣ୍ଡବିନ୍ଧା ପାଇଁ, ଅନ୍ଧାର କୋଠରୀରେ ବିଶ୍ରାମ ନିଅନ୍ତୁ, ଜଳ ପିଅନ୍ତୁ ଏବଂ ଚାପରୁ ଦୂରେ ରୁହନ୍ତୁ। ଯଦି ଗମ୍ଭୀର କିମ୍ବା ନିରନ୍ତର ହୁଏ ତେବେ ଦୟାକରି ସ୍ୱାସ୍ଥ୍ୟ ସେବା ପ୍ରଦାନକାରୀଙ୍କ ସହିତ ପରାମର୍ଶ କରନ୍ତୁ।',
            'vaccine_response': '💉 ଟିକାକରଣ ସୂଚନା ପାଇଁ ଦୟାକରି ଆପଣଙ୍କର ବୟସ ଏବଂ ସ୍ଥାନ ପ୍ରଦାନ କରନ୍ତୁ। ମୁଁ ଆପଣଙ୍କୁ ନିକଟସ୍ଥ ଟିକାକରଣ କେନ୍ଦ୍ର ଏବଂ କାର୍ଯ୍ୟସୂଚୀ ଖୋଜିବାରେ ସାହାଯ୍ୟ କରିପାରିବି।',
            'emergency_response': '🚨 ଏହା ଜରୁରୀ ଲାଗୁଛି! ଦୟାକରି ତୁରନ୍ତ ଜରୁରୀକାଳୀନ ସେବାକୁ କଲ୍ କରନ୍ତୁ: 108 (ଆମ୍ବୁଲାନ୍ସ) କିମ୍ବା 104 (ସ୍ୱାସ୍ଥ୍ୟ ହେଲ୍ପଲାଇନ)।',
            'symptoms_response': 'ଦୟାକରି ଆପଣଙ୍କ ଲକ୍ଷଣଗୁଡ଼ିକର ବିସ୍ତୃତ ବର୍ଣ୍ଣନା କରନ୍ତୁ ଯେ ସେଗୁଡ଼ିକ କେବେ ଆରମ୍ଭ ହେଲା ଏବଂ ସେଗୁଡ଼ିକର ଗମ୍ଭୀରତା କ'ଣ। ମୁଁ ସେଗୁଡ଼ିକର ମୂଲ୍ୟାଙ୍କନରେ ସାହାଯ୍ୟ କରିପାରିବି।',
            'default_response': 'ଆପଣଙ୍କ ପ୍ରଶ୍ନ ପାଇଁ ଧନ୍ୟବାଦ। ମୁଁ ଲକ୍ଷଣ, ରୋଗ ପ୍ରତିରୋଧ, ଟିକାକରଣ କାର୍ଯ୍ୟସୂଚୀ ଏବଂ ସ୍ୱାସ୍ଥ୍ୟ ପରାମର୍ଶରେ ସାହାଯ୍ୟ କରିପାରିବି। ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାଯ୍ୟ କରିପାରିବି?',
            'language_changed': 'ଭାଷା ଓଡ଼ିଆରେ ପରିବର୍ତ୍ତନ କରାଯାଇଛି। ଆଜି ମୁଁ ଆପଣଙ୍କୁ କିପରି ସାହାଯ୍ୟ କରିପାରିବି?'
        }
    };
    
    return translations[currentLanguage]?.[key] || translations['en'][key] || key;
}

/*==================== QUICK ACTIONS ====================*/
function initializeQuickActions() {
    const quickActionBtns = document.querySelectorAll('[data-action]');
    
    quickActionBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const action = btn.dataset.action;
            const message = CONFIG.QUICK_ACTIONS[action];
            
            if (message) {
                openChatModal();
                addUserMessage(message);
                sendMessageToBot(message);
            }
        });
    });
}

/*==================== VOICE INPUT ====================*/
function initializeVoiceInput() {
    const voiceBtn = document.getElementById('voiceBtn');
    
    if (voiceBtn) {
        voiceBtn.addEventListener('click', toggleVoiceInput);
    }
    
    // Check if browser supports speech recognition
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        setupSpeechRecognition();
    } else {
        console.log('Speech recognition not supported in this browser');
    }
}

function setupSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = getLanguageCode(currentLanguage);
    
    recognition.onstart = function() {
        isVoiceRecording = true;
        updateVoiceButton(true);
    };
    
    recognition.onresult = function(event) {
        const transcript = event.results[0][0].transcript;
        const chatInput = document.getElementById('chatInput');
        if (chatInput) {
            chatInput.value = transcript;
        }
    };
    
    recognition.onend = function() {
        isVoiceRecording = false;
        updateVoiceButton(false);
    };
    
    recognition.onerror = function(event) {
        console.error('Speech recognition error:', event.error);
        isVoiceRecording = false;
        updateVoiceButton(false);
    };
    
    window.speechRecognition = recognition;
}

function toggleVoiceInput() {
    if (!window.speechRecognition) return;
    
    if (isVoiceRecording) {
        window.speechRecognition.stop();
    } else {
        window.speechRecognition.start();
    }
}

function updateVoiceButton(isRecording) {
    const voiceBtn = document.getElementById('voiceBtn');
    if (!voiceBtn) return;
    
    const icon = voiceBtn.querySelector('i');
    if (isRecording) {
        icon.className = 'fas fa-stop';
        voiceBtn.style.color = '#FF7043';
    } else {
        icon.className = 'fas fa-microphone';
        voiceBtn.style.color = '';
    }
}

function getLanguageCode(lang) {
    const codes = {
        'en': 'en-US',
        'hi': 'hi-IN',
        'or': 'or-IN'
    };
    return codes[lang] || 'en-US';
}

/*==================== SMOOTH SCROLLING ====================*/
function initializeSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
}

/*==================== ANIMATIONS ====================*/
function initializeAnimations() {
    // Intersection Observer for fade-in animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    document.querySelectorAll('.feature__card, .stat, .about__description').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(el);
    });
}

/*==================== UTILITY FUNCTIONS ====================*/
function debounce(func, wait, immediate) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            timeout = null;
            if (!immediate) func(...args);
        };
        const callNow = immediate && !timeout;
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
        if (callNow) func(...args);
    };
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification--${type}`;
    notification.innerHTML = `
        <div class="notification__content">
            <i class="fas fa-${type === 'error' ? 'exclamation-triangle' : 'info-circle'}"></i>
            <span>${message}</span>
        </div>
        <button class="notification__close">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: white;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        z-index: 3000;
        max-width: 400px;
        border-left: 4px solid ${type === 'error' ? '#FF7043' : '#4CAF50'};
        transform: translateX(100%);
        transition: transform 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => {
        notification.style.transform = 'translateX(0)';
    }, 100);
    
    // Auto remove
    setTimeout(() => {
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
    
    // Close button
    notification.querySelector('.notification__close').addEventListener('click', () => {
        notification.style.transform = 'translateX(100%)';
        setTimeout(() => notification.remove(), 300);
    });
}

// Health emergency keywords checker
function checkForEmergencyKeywords(message) {
    const emergencyKeywords = [
        'emergency', 'urgent', 'help', 'critical', 'severe pain',
        'can\'t breathe', 'chest pain', 'heart attack', 'stroke',
        'bleeding', 'unconscious', 'collapse', 'overdose'
    ];
    
    const lowerMessage = message.toLowerCase();
    return emergencyKeywords.some(keyword => lowerMessage.includes(keyword));
}

// Export for use in other modules if needed
window.HealthChatbot = {
    CONFIG,
    sendMessageToBot,
    switchLanguage,
    showNotification,
    checkForEmergencyKeywords
};

console.log('Health Chatbot JS Loaded Successfully');