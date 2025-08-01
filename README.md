# Quran Multi-Agent AI System 🕌

A sophisticated multi-agent AI system for Islamic knowledge, guidance, and daily religious practices. Built with LangGraph, GROQ LLM, and modern APIs for accurate Islamic content delivery.

## 🌟 Features

### 🤖 Multi-Agent Architecture
- **Islamic Scholar Agent**: Comprehensive Islamic knowledge via Hadith API
- **Prayer Assistant Agent**: Real-time prayer times via Aladhan API  
- **Verse Finder Agent**: Complete Quran search via Al-Quran Cloud API
- **Dua Helper Agent**: Authentic supplications from verified sources

### 🔧 Technical Stack
- **AI Framework**: LangGraph + LangChain
- **LLM Provider**: GROQ API (Llama models)
- **Web Interface**: Streamlit + FastAPI
- **Package Manager**: UV (modern Python packaging)
- **APIs**: Aladhan, Al-Quran Cloud, Sunnah.com, authentic Islamic sources

### 📊 Data Sources
- **6,236 Quran verses** with translations
- **Authentic hadith collections** (Bukhari, Muslim, etc.)
- **260+ verified duas** with sources
- **Global prayer times** with multiple calculation methods

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- UV package manager (recommended) or pip

### Installation

#### Option 1: Using UV (Recommended)
```bash
# Clone the repository
git clone <repository-url>
cd QuranApp_MultiAgentic_AI_System

# Install UV if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync

# Set up environment variables
cp .env.example .env
# Edit .env with your GROQ API key
```

#### Option 2: Using pip
```bash
# Clone and navigate
git clone <repository-url>
cd QuranApp_MultiAgentic_AI_System

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
```

### Environment Setup
Create a `.env` file with your API keys:
```env
GROQ_API_KEY=your_groq_api_key_here
ENVIRONMENT=development
```

## 🖥️ Usage

### Console Application
```bash
# Run the command-line interface
uv run python main.py
# OR
python main.py
```

### Web Application (Streamlit)
```bash
# Launch web interface
uv run streamlit run app.py
# OR  
streamlit run app.py
```

Access at: `http://localhost:8501`

### API Server (FastAPI)
```bash
# Start API server
uv run uvicorn api:app --reload --port 8000
# OR
uvicorn api:app --reload --port 8000
```

API docs at: `http://localhost:8000/docs`

## 📱 Demo Questions

Try these questions to explore the system:

### Islamic Knowledge
- "What are the Five Pillars of Islam?"
- "Tell me about Prophet Muhammad (PBUH)"
- "Explain the concept of Zakat"

### Quran Verses
- "Show me Ayat al-Kursi"
- "Find verses about patience"
- "I need guidance verses"

### Prayer Times
- "When is the next prayer time?"
- "Show me today's prayer schedule"
- "What's the Qibla direction?"

### Duas & Supplications
- "What dua should I say before traveling?"
- "Show me morning remembrance"
- "I need a dua for forgiveness"

## 🏗️ Project Structure

```
QuranApp_MultiAgentic_AI_System/
├── agents/                 # Specialized AI agents
│   ├── islamic_scholar.py  # Islamic knowledge agent
│   ├── prayer_assistant.py # Prayer times & Qibla
│   ├── verse_finder.py     # Quran verse search
│   └── dua_helper.py       # Dua recommendations
├── core/                   # Core system components
│   ├── supervisor.py       # Main agent coordinator
│   ├── state_manager.py    # Session management
│   └── state.py           # State definitions
├── services/               # External API services
│   ├── prayer_service.py   # Aladhan API integration
│   ├── quran_service.py    # Al-Quran Cloud API
│   ├── hadith_service.py   # Hadith collections
│   └── dua_service.py      # Dua collections
├── main.py                 # Console application
├── demo.py                 # Demo script
├── app.py                  # Streamlit web app
├── pyproject.toml          # Python project config
├── requirements.txt        # Dependencies
└── .env                    # Environment variables
```
├── core/                   # Core system components
│   ├── supervisor.py       # Main orchestrator
│   ├── state.py           # State management
│   └── state_manager.py   # State utilities
├── services/              # External API integrations
│   ├── prayer_service.py  # Aladhan API client
│   ├── quran_service.py   # Al-Quran Cloud API
│   ├── hadith_service.py  # Hadith collections
│   └── dua_service.py     # Authentic duas service
├── main.py               # Console application
├── demo.py               # Demo script  
├── app.py                # Streamlit web app
├── requirements.txt      # Dependencies
├── pyproject.toml        # Python project config
└── README.md            # This file
```

## 🔧 Configuration

### API Settings
Configure via `.env` file:
- GROQ API key for LLM
- Prayer calculation methods
- Default translations
- Cache settings

### Environment Variables
- `GROQ_API_KEY`: Your GROQ API key (required)
- `ENVIRONMENT`: development/production
- `LOG_LEVEL`: DEBUG/INFO/WARNING/ERROR

## 🌐 API Integration

### External APIs Used
1. **Aladhan API** - Prayer times and Islamic calendar
2. **Al-Quran Cloud API** - Complete Quran with translations
3. **Sunnah.com API** - Authentic hadith collections
4. **GROQ API** - LLM inference for intelligent responses

### Rate Limits & Authentication
- Most Islamic APIs are free with rate limits
- GROQ API requires authentication
- Implement caching for better performance

##  Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Islamic APIs**: Aladhan, Al-Quran Cloud, Sunnah.com
- **AI Framework**: LangChain and LangGraph communities
- **LLM Provider**: GROQ for fast inference
- **Islamic Scholars**: For authentic content verification

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/QuranApp_MultiAgentic_AI_System/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/QuranApp_MultiAgentic_AI_System/discussions)
- **Email**: support@quranapp.ai

## 🔄 Changelog

### Version 2.0.0
- ✅ Complete API integration (no hardcoded data)
- ✅ Multi-agent LLM architecture
- ✅ Professional web interface

### Version 1.0.0
- ✅ Basic multi-agent system
- ✅ Hardcoded Islamic data
- ✅ Simple command-line interface

---
