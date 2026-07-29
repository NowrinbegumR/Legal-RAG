# 🏛️ JusticeBot - AI Legal Assistant

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)]()

A powerful AI-powered legal assistant built with FastAPI and modern web technologies. JusticeBot provides intelligent legal document analysis, real-time streaming responses, and context-aware legal advice using advanced RAG (Retrieval Augmented Generation) capabilities.

## 🌟 Features

### 🤖 AI-Powered Legal Analysis
- **Intelligent Legal Consultation**: Provides contextual legal advice and analysis
- **Document Understanding**: Advanced semantic search through legal documents
- **Real-time Streaming**: Live response generation with thinking process visualization
- **RAG Integration**: Combines retrieval and generation for accurate legal information

### 💻 Modern Web Interface
- **Responsive Design**: Clean, professional UI inspired by modern chat applications
- **Thinking Process Visualization**: OpenWebUI-style collapsible thinking containers
- **Real-time Streaming**: Smooth, flicker-free response streaming
- **Stop/Resume Controls**: Advanced generation control with proper state management

### 🔧 Technical Excellence
- **Production-Ready**: Robust error handling and graceful degradation
- **Vector Search**: Qdrant-powered semantic document retrieval
- **Concurrent Safety**: Single-message enforcement and race condition prevention
- **CORS Support**: Full cross-origin resource sharing configuration

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   FastAPI        │    │   AI Models     │
│   (HTML/CSS/JS) │◄──►│   Backend        │◄──►│   (Ollama)      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                         │
                       ┌────────▼────────┐    ┌───────────▼─────────┐
                       │   Qdrant        │    │   Sentence          │
                       │   Vector DB     │    │   Transformers      │
                       └─────────────────┘    └─────────────────────┘
```

## 📁 Project Structure

```
Legal-RAG/
├── 📄 app.py                 # Main FastAPI application
├── 📄 legal_assistant.py     # CLI legal assistant
├── 📄 Qdrant_embeding.py     # Vector database setup
├── 📁 Frontend/              # Web interface
│   ├── 🎨 samp.html          # Main HTML interface
│   ├── 🎨 style.css          # Styling and animations
│   └── ⚡ script.js          # Interactive functionality
├── 📁 EDA/                   # Exploratory Data Analysis & Processing
│   ├── 📄 pdf_extraction.py  # PDF text extraction & structuring
│   ├── 📁 LegalLawAI/        # Source legal documents (PDFs)
│   │   ├── 📄 BNS-1.pdf      # Bharatiya Nyaya Sanhita
│   │   ├── 📄 BNSS-1.pdf     # Bharatiya Nagarik Suraksha Sanhita
│   │   └── 📄 BSA-1.pdf      # Bharatiya Sakshya Adhiniyam
│   └── 📁 pdf_to_text/       # Processed legal text output
│       └── 📄 Laws_structured.json # Structured legal data
├── 📁 qdrant_storage/        # Vector database storage
├── 📁 legal/                 # Python virtual environment
├── 📄 req.txt               # Python dependencies
├── 📄 setup.bat             # Windows setup script
├── 📄 start_app.bat         # Application launcher
└── 📄 README.md             # Project documentation
```

## � EDA (Exploratory Data Analysis) Folder

The `EDA/` folder contains essential data processing and analysis components for the legal document pipeline:

### 🔍 Key Components

#### 📄 pdf_extraction.py
- **Purpose**: Intelligent PDF text extraction and legal document structuring
- **Features**:
  - Extracts raw text from legal PDF documents using PyMuPDF
  - Applies advanced text cleaning and stopword removal
  - Structures legal content into hierarchical JSON format (Laws → Chapters → Sections)
  - Handles multiple legal documents simultaneously
  - Preserves legal context and chapter organization

#### 📁 LegalLawAI/
Contains source legal documents in PDF format:
- **BNS-1.pdf**: Bharatiya Nyaya Sanhita (Indian Justice Code)
- **BNSS-1.pdf**: Bharatiya Nagarik Suraksha Sanhita (Indian Citizen Security Code)  
- **BSA-1.pdf**: Bharatiya Sakshya Adhiniyam (Indian Evidence Act)

#### 📁 pdf_to_text/
- **Laws_structured.json**: Processed and structured legal text data
- Ready-to-use format for vector embedding and AI model consumption
- Hierarchically organized legal content with proper chapter and section mapping

### 🔄 Data Processing Pipeline

1. **Raw PDF Input** → Extract text from legal PDFs
2. **Text Cleaning** → Remove stopwords, symbols, and noise
3. **Structure Parsing** → Organize into legal hierarchy (Laws/Chapters/Sections)
4. **JSON Output** → Generate structured data for AI processing
5. **Vector Embedding** → Feed into Qdrant for semantic search

### 📝 Usage Example

```python
# Run the PDF extraction pipeline
python EDA/pdf_extraction.py

# This will:
# 1. Process all PDFs in LegalLawAI/
# 2. Extract and clean text content
# 3. Structure data hierarchically
# 4. Save to pdf_to_text/Laws_structured.json
```

### 🎯 Benefits

- **Automated Processing**: No manual text extraction needed
- **Legal Context Preservation**: Maintains law structure and hierarchy
- **Clean Data Output**: Removes noise while preserving legal meaning
- **Scalable Pipeline**: Easy to add new legal documents
- **AI-Ready Format**: Optimized for vector embedding and retrieval

## �🚀 Quick Start

### Prerequisites

- **Python 3.11+** - [Download here](https://python.org)
- **Ollama** - [Download here](https://ollama.ai)
- **Git** - For cloning the repository

### 1️⃣ Clone Repository

```bash
git clone https://github.com/SyedAejazAhmed/Legal-RAG.git
cd Legal-RAG
```

### 2️⃣ Environment Setup

**Windows (Recommended):**
```bash
# Run the automated setup
setup.bat
```

**Manual Setup:**
```bash
# Create virtual environment
python -m venv legal

# Activate environment
# Windows:
legal\\Scripts\\activate
# Linux/Mac:
source legal/bin/activate

# Install dependencies
pip install -r req.txt
pip install fastapi uvicorn sentence-transformers qdrant-client
```

### 3️⃣ Setup AI Model

```bash
# Install and start Ollama
ollama serve

# Download DeepSeek-R1 model (in separate terminal)
ollama pull deepseek-r1:32b
```

### 4️⃣ Initialize Vector Database

```bash
# Populate Qdrant with legal documents
python Qdrant_embeding.py
```

### 5️⃣ Launch Application

**Easy Launch:**
```bash
setup.bat
```

**Manual Launch:**
```bash
# Activate environment and start
legal\\Scripts\\activate
python app.py
```

### 6️⃣ Access Application

Open your browser and navigate to:
```
http://127.0.0.1:8000
```

## 🛠️ Configuration

### Environment Variables

```bash
# Optional: Customize model settings
export OLLAMA_MODEL="deepseek-r1:32b"
export QDRANT_PATH="qdrant_storage"
export SERVER_PORT=8000
```

### Model Configuration

Edit `app.py` to modify AI behavior:

```python
# Model settings
model_name = "deepseek-r1:32b"
temperature = 0.2
max_tokens = 400

# Vector search settings
embedding_model = "intfloat/e5-small-v2"
search_limit = 2
```

## 📚 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Main web interface |
| `POST` | `/query_deepseek_r1/` | Streaming legal consultation |
| `GET` | `/api/status` | System health check |
| `POST` | `/api/test` | Frontend-backend connectivity test |

### Example API Usage

```python
import requests

# Legal consultation
response = requests.post("http://localhost:8000/query_deepseek_r1/", json={
    "query": "What are the legal requirements for starting a business?",
    "show_thinking": True
})

# Stream processing
for chunk in response.iter_content(chunk_size=1024):
    print(chunk.decode('utf-8'))
```

## 🎯 Usage Examples

### Legal Consultation
```
User: "What are the legal implications of breach of contract?"

JusticeBot: 
💭 Thinking: Analyzing contract law principles and breach remedies...

A breach of contract occurs when one party fails to fulfill their obligations. 
Legal remedies include:
- Damages (compensatory, punitive)
- Specific performance
- Contract rescission
- Injunctive relief
[Based on retrieved legal precedents and statutes]
```

### Document Analysis
```
User: "Explain the key clauses in a software licensing agreement"

JusticeBot: [Provides detailed analysis of licensing terms, restrictions, and obligations]
```

## 🧪 Testing

### Frontend Testing
```javascript
// Open browser console and run:
testButtonTransform()    // Test stop button functionality
testFullFlow()          // Test complete message flow  
testBackendConnection() // Test API connectivity
```

### Backend Testing
```bash
# Test API endpoints
curl -X POST "http://localhost:8000/api/test" \
     -H "Content-Type: application/json" \
     -d '{"test": "connectivity"}'

# Health check
curl "http://localhost:8000/api/status"
```

## 🔧 Troubleshooting

### Common Issues

**1. "ModuleNotFoundError: sentence_transformers"**
```bash
pip install sentence-transformers
```

**2. "Ollama server not responding"**
```bash
# Start Ollama service
ollama serve

# Verify model exists
ollama list
```

**3. "Qdrant storage locked"**
```bash
# Wait a few seconds and retry
# Or restart the application
```

**4. "Port 8000 already in use"**
```bash
# Kill existing processes
netstat -ano | findstr :8000
taskkill /PID <process_id> /F
```

### Performance Optimization

- **Memory Usage**: Use CPU-only models for development
- **Response Speed**: Adjust `max_tokens` and `temperature` settings
- **Vector Search**: Optimize embedding model and search parameters

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/AmazingFeature`)
3. **Commit** changes (`git commit -m 'Add AmazingFeature'`)
4. **Push** to branch (`git push origin feature/AmazingFeature`)
5. **Open** a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Use meaningful commit messages
- Add tests for new features
- Update documentation as needed

## 📋 Roadmap

- [ ] 🔐 User authentication and session management
- [ ] 📊 Advanced analytics and usage metrics
- [ ] 🌐 Multi-language support
- [ ] 📱 Mobile-responsive improvements
- [ ] 🔍 Enhanced document search capabilities
- [ ] ⚡ Performance optimizations
- [ ] 🧪 Comprehensive test suite
- [ ] 🐳 Docker containerization

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **FastAPI** - High-performance web framework
- **Qdrant** - Vector similarity search engine  
- **Ollama** - Local LLM inference engine
- **Sentence Transformers** - Text embedding models
- **OpenWebUI** - UI/UX inspiration for thinking containers

## 📞 Support

- 📧 **Email**: [Contact maintainers](mailto:syedaejazahmed@example.com)
- 🐛 **Issues**: [GitHub Issues](https://github.com/SyedAejazAhmed/Legal-RAG/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/SyedAejazAhmed/Legal-RAG/discussions)

## 📈 Statistics

![GitHub stars](https://img.shields.io/github/stars/SyedAejazAhmed/Legal-RAG)
![GitHub forks](https://img.shields.io/github/forks/SyedAejazAhmed/Legal-RAG)
![GitHub issues](https://img.shields.io/github/issues/SyedAejazAhmed/Legal-RAG)

## Collaborators

- [Syed Aejaz Ahmed](https://github.com/SyedAejazAhmed) (Owner)
- [Nowrin Begum R](https://github.com/NowrinbegumR) (Collaborator)
- [Reya Josephine](https://github.com/Reyajosephine) (Collaborator)
- [Subiksha P](https://github.com/Subikshaponraj) (Collaborator)

---

<div align="center">

**⚖️ Built with ❤️ for the Legal Community**

*Empowering legal professionals with AI-driven insights and analysis*

[⭐ Star this repository](https://github.com/SyedAejazAhmed/Legal-RAG) • [🐛 Report Bug](https://github.com/SyedAejazAhmed/Legal-RAG/issues) • [✨ Request Feature](https://github.com/SyedAejazAhmed/Legal-RAG/issues)

</div>
