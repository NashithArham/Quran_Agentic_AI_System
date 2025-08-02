# Quran Multi-Agentic AI System - Usage Guide

## 🚀 Getting Started

### 1. Installation
```bash
# Clone the repository
git clone <repository-url>
cd QuranApp_MultiAgentic_AI_System

# Install dependencies
pip install -r requirements.txt
# OR using uv
uv sync
```

### 2. Environment Setup
```bash
# Copy environment template
cp config/env_template.txt .env

# Edit .env and add your GROQ API key
GROQ_API_KEY=your_api_key_here
```

### 3. Run the Application
```bash
# Interactive CLI mode
python main.py

# Demo mode (shows system capabilities)
python demo.py

# Web interface (if available)
python app.py
```

## 💬 How to Use

### Verse Finder Agent
```
# Examples:
"Show me Ayatul Kursi"
"Give me the best verse from Surah Kahf"
"Verse about patience"
"Surah Mulk verse 2"
"18:10"
```

### Dua Helper Agent
```
# Examples:
"Dua for travel"
"Dua for headache"
"Morning dua"
"Protection dua"
"Dua for exam success"
```

### Prayer Assistant Agent
```
# Examples:
"Prayer times today"
"When is Maghrib?"
"Qibla direction"
"Prayer schedule for London"
```

### Islamic Scholar Agent
```
# Examples:
"What are the five pillars of Islam?"
"Tell me about Hajj"
"Hadith about patience"
"Islamic ruling on charity"
```

## 🎯 System Features

### ✨ Dynamic Search
- Intelligent keyword mapping
- Related term generation
- Multi-tier fallback strategies
- Authentic source verification

### 📚 Content Sources
- **Al-Quran Cloud API**: Complete Quran with search
- **Aladhan API**: Prayer times and Qibla
- **Sunnah.com API**: Authentic hadith collections
- **GROQ LLM**: Contextual response generation

### 🛡️ Error Handling
- Graceful failures with helpful suggestions
- Alternative search terms
- Educational guidance
- Source availability notifications

## 🔧 Technical Notes

### API Rate Limits
- All APIs used are public with reasonable limits
- Built-in timeout and retry mechanisms
- Error handling for network issues

### Content Authenticity
- Only verified Islamic sources
- No hardcoded religious content
- Source attribution for all responses
- Arabic text with reliable translations

### Privacy & Security
- No personal data storage
- API keys kept in environment variables
- Respectful Islamic formatting
- Educational and guidance focus

## 🤝 Support

For issues or questions:
1. Check the error messages for helpful guidance
2. Verify your internet connection
3. Ensure GROQ API key is valid
4. Try alternative search terms

---

**May Allah guide us through His words** 🤲
