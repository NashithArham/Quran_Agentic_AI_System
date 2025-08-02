# Quran Multi-Agentic AI System

## 📁 Project Structure

```
QuranApp_MultiAgentic_AI_System/
├── 📋 README.md                    # Project documentation
├── 🚀 main.py                     # Main application entry point
├── 🌐 app.py                      # Alternative application interface
├── 🎬 demo.py                     # System demonstration
├── ⚙️  pyproject.toml             # Project configuration
├── 📝 requirements.txt            # Python dependencies
├── 🔒 uv.lock                     # Dependency lock file
├── 🔐 .env                        # Environment variables (private)
├── 📄 .env.example               # Environment template
├── 🧠 core/                       # Core system components
│   ├── __init__.py
│   ├── supervisor.py             # Main orchestration agent
│   ├── state_manager.py          # Application state management
│   └── state.py                  # State definitions
├── 🤖 agents/                     # AI Agent implementations
│   ├── __init__.py
│   ├── verse_finder.py           # Quranic verse search agent
│   ├── dua_helper.py             # Islamic supplication agent
│   ├── prayer_assistant.py       # Prayer times & Qibla agent
│   └── islamic_scholar.py        # Islamic knowledge agent
├── 🔌 services/                   # External API integrations
│   ├── __init__.py
│   ├── quran_service.py          # Al-Quran Cloud API
│   ├── dua_service.py            # Dynamic dua search service
│   ├── prayer_service.py         # Aladhan prayer times API
│   └── hadith_service.py         # Sunnah.com hadith API
├── 📊 config/                     # Configuration files
├── 💾 data/                       # Data storage
├── 📚 docs/                       # Documentation
├── 🧪 tests/                      # Test files
└── 📋 logs/                       # Application logs
```

## 🏗️ Architecture Overview

### 🎯 Multi-Agent System
- **Supervisor Agent**: Routes requests to appropriate specialized agents
- **4 Specialized Agents**: Each handles specific Islamic content domains
- **Dynamic Search Logic**: Intelligent keyword mapping and fallback strategies
- **Authentic Sources Only**: All content from verified Islamic APIs

### 🔗 API Integrations
- **Al-Quran Cloud API**: Quranic verses and search
- **Aladhan API**: Prayer times and Qibla direction
- **Sunnah.com API**: Authentic hadith collections
- **GROQ API**: LLM processing for contextual responses

### ✨ Key Features
- 🎯 Dynamic search with related term mapping
- 📖 Authentic Arabic text + translations
- 🌍 Multi-language support
- 🛡️ Graceful error handling
- 📚 Source attribution and verification
- 🤲 Islamic formatting and blessings

## 🚀 Usage

### Quick Start
```bash
python main.py
```

### Demo Mode
```bash
python demo.py
```

### Web Interface
```bash
python app.py
```

## 🔧 Technical Implementation

### Enhanced Search Logic
The system uses dynamic search patterns with:
- **Primary Search**: Direct keyword/category lookup
- **Related Terms**: Contextually relevant synonyms
- **Fallback Strategy**: Broader Islamic concepts
- **Graceful Failure**: Helpful guidance when content unavailable

### Example: DuaService Enhancement
```python
# Before: Hardcoded mappings
duas = {"travel": "predefined_verse"}

# After: Dynamic API search
search_terms = ["travel", "journey", "path", "protection"]
for term in search_terms:
    result = api.search(term)
    if result.success: return result
```

## 📈 Recent Enhancements

### ✅ Completed
- 🎯 Fixed unstructured LLM responses
- 📖 Implemented dynamic dua search system
- 🔍 Enhanced Verse Finder for Surah requests
- 🩺 Added health category support (headache → healing)
- 🔄 Applied dynamic search pattern across agents
- 📚 Verified authentic API sources only

### 🔮 Future Improvements
- 🕌 Prayer Assistant enhancement with smart location parsing
- 📚 Islamic Scholar with topic clustering
- 🌐 Multi-language interface support
- 📱 Mobile application development

## 🤝 Contributing

This is a professional Islamic AI system focused on authentic content delivery through verified APIs. All enhancements should maintain:
- 📚 Source authenticity verification
- 🔄 Dynamic search capabilities
- 🛡️ Graceful error handling
- 🤲 Respectful Islamic formatting

---

**Built with authentic Islamic APIs and modern AI technology** 🌟
