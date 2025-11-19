# AI-Powered Product Dashboard

> FastAPI + Streamlit + Ollama: A complete stack for building an AI chatbot with local LLM

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.51.0-FF4B4B.svg)](https://streamlit.io/)
[![Ollama](https://img.shields.io/badge/Ollama-llama3.2-000000.svg)](https://ollama.ai/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A proof-of-concept dashboard that demonstrates how to integrate a **local AI chatbot** into a Python web application. Built by a DevOps engineer who wanted to add AI capabilities without relying on external APIs or cloud-based LLMs.

## Features

### 🎯 Core Functionality
- **FastAPI Backend** - RESTful API with auto-generated documentation
- **Streamlit Frontend** - Interactive dashboard with multiple pages
- **Local AI Chatbot** - Natural language queries powered by Ollama
- **Zero External APIs** - Everything runs on localhost

### 🤖 AI Chatbot Capabilities
- Ask questions in natural language
- Get intelligent responses based on your product data
- Streaming responses (like ChatGPT)
- Conversation history
- Completely private (no data leaves your machine)

### 📊 Dashboard Pages
1. **Products Overview** - View all products with statistics
2. **Product Details** - Drill down into individual products
3. **AI Chatbot** - Ask questions about your products
4. **API Health** - Monitor backend connectivity

---

## Quick Start

### Prerequisites

- Python 3.9+
- 4GB+ free RAM (for Ollama)
- macOS, Linux, or Windows

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/fastapi-streamlit-ollama-chatbot.git
cd fastapi-streamlit-ollama-chatbot
```

### 2. Install Ollama

**macOS/Linux:**
```bash
# Download from https://ollama.ai
# Or use Homebrew
brew install ollama
```

**Windows:**
- Download from https://ollama.ai

**Pull the AI model:**
```bash
ollama pull llama3.2
```

**Verify installation:**
```bash
ollama list
# Should show: llama3.2:latest
```

### 3. Start the Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Backend runs at: **http://localhost:8000**

### 4. Start the Frontend

In a new terminal:

```bash
cd frontend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Frontend runs at: **http://localhost:8501**

### 5. Try the Chatbot!

1. Open http://localhost:8501
2. Navigate to **"AI Chatbot"** in the sidebar
3. Ask questions like:
   - "What products do we have?"
   - "Show me all components in ProductA"
   - "Which products have version greater than 2.0?"

---

## Project Structure

```
fastapi-streamlit-ollama-chatbot/
├── backend/
│   ├── main.py              # FastAPI application
│   └── requirements.txt     # Backend dependencies
├── frontend/
│   ├── app.py              # Streamlit UI + AI chatbot
│   └── requirements.txt    # Frontend dependencies
├── screenshots/            # Demo screenshots
├── .env                   # Configuration
├── .gitignore
├── README.md              # This file
├── TECHNICAL.md           # Technical deep dive
└── GITHUB_SETUP.md        # GitHub publishing guide
```

---

## How It Works

```
┌─────────────────────────────────────────┐
│  User asks: "What products do we have?" │
└────────────────┬────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────┐
│         Streamlit Frontend              │
│  1. Capture user question               │
│  2. Fetch data from FastAPI             │
│  3. Send to Ollama with context         │
└────────────┬────────────────────────────┘
             │                      │
             │ HTTP GET             │ ollama.chat()
             ▼                      ▼
┌──────────────────┐    ┌─────────────────────┐
│  FastAPI Backend │    │  Ollama (llama3.2)  │
│  Returns JSON    │    │  Generates response │
└──────────────────┘    └──────────┬──────────┘
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │  Stream response back    │
                    │  to user word-by-word    │
                    └──────────────────────────┘
```

**Read the full technical breakdown**: [TECHNICAL.md](TECHNICAL.md)

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information and available endpoints |
| GET | `/health` | Health check status |
| GET | `/products` | List all products (summary) |
| GET | `/products/{name}` | Get specific product with components |
| GET | `/products/{name}/components` | Get only components for a product |
| GET | `/products/full/all` | Get all products with full details (used by AI) |

**Interactive API docs**: http://localhost:8000/docs

---

## Example Chatbot Queries

### Basic Queries
```
Q: What products do we have?
A: We have three products:
   1. ProductA (v2.1.0) - 2 components
   2. ProductB (v3.0.0) - 2 components
   3. ProductC (v1.8.2) - 2 components
```

### Filtering
```
Q: Which products have version greater than 2.0?
A: Two products meet this criteria:
   - ProductA: v2.1.0
   - ProductB: v3.0.0
```

### Component Queries
```
Q: Show me components in ProductA updated after November 10, 2024
A: ProductA has one component updated after that date:
   - ComponentX v1.5.0 (updated on 2024-11-15)
```

---

## Configuration

Create a `.env` file to customize ports:

```env
# Backend Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# Frontend Configuration
FRONTEND_PORT=8501

# API Configuration
API_URL=http://localhost:8000
```

---

## Testing

### Test Backend
```bash
# Health check
curl http://localhost:8000/health

# Get all products
curl http://localhost:8000/products

# Get specific product
curl http://localhost:8000/products/ProductA
```

### Test Ollama
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Test model directly
ollama run llama3.2 "Hello, are you working?"
```

### Test Full Integration
1. Start backend (Terminal 1)
2. Start frontend (Terminal 2)
3. Open http://localhost:8501
4. Navigate to "AI Chatbot"
5. Ask: "What products do we have?"

---

## Troubleshooting

### Cannot connect to API
**Issue**: Frontend shows connection error

**Solution**:
```bash
# Check if backend is running
curl http://localhost:8000/health

# If not, start it
cd backend
source venv/bin/activate
python main.py
```

### Ollama error
**Issue**: "Error with Ollama" in chatbot

**Solution**:
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If fails, Ollama should auto-start, but you can manually run:
ollama serve
```

### Module not found
**Issue**: `ModuleNotFoundError: No module named 'ollama'`

**Solution**:
```bash
cd frontend
source venv/bin/activate
pip install -r requirements.txt
```

### Port already in use
**Issue**: Port 8000 or 8501 is busy

**Solution**:
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 8501
lsof -ti:8501 | xargs kill -9
```

**More solutions**: See [TECHNICAL.md](TECHNICAL.md#troubleshooting)

---

## Performance

Tested on MacBook Pro (M1):
- Backend startup: ~1 second
- Frontend startup: ~2 seconds
- First AI query: 3-5 seconds (model loading)
- Subsequent queries: 2-3 seconds
- Model RAM usage: 2GB

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Backend | FastAPI 0.115.0 | REST API framework |
| Frontend | Streamlit 1.51.0 | Interactive dashboard |
| LLM Server | Ollama | Local AI model runtime |
| AI Model | Llama 3.2 (2GB) | Natural language processing |
| Data Validation | Pydantic 2.9.2 | Request/response schemas |
| HTTP Client | Requests 2.32.5 | API communication |
| Data Processing | Pandas 2.3.3 | DataFrame operations |

---

## Why This Stack?

As a **DevOps engineer**, I chose Python throughout because:
- ✅ One language for backend, frontend, and AI
- ✅ Fast prototyping with FastAPI and Streamlit
- ✅ No JavaScript/HTML/CSS required
- ✅ Easy to containerize and deploy
- ✅ Great for internal tools and dashboards

Why **Ollama**?
- ✅ Runs completely locally (no API keys)
- ✅ Private and secure (company data stays local)
- ✅ No internet required after initial setup
- ✅ Easy model management (`ollama pull`, `ollama list`)
- ✅ Compatible with OpenAI API format

---

## Roadmap

### v1.1 (Planned)
- [ ] Connect to real DynamoDB
- [ ] Add function calling for large datasets
- [ ] Implement user authentication

### v2.0 (Future)
- [ ] Docker Compose setup
- [ ] Kubernetes deployment manifests
- [ ] PostgreSQL integration
- [ ] Multi-model support (switch between LLMs)
- [ ] Export chat history

---

## Contributing

This is a learning project, but contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## Resources

- **Medium Blog Post**: [Link to your Medium article]
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **Streamlit Documentation**: https://docs.streamlit.io/
- **Ollama Documentation**: https://ollama.ai/docs
- **Llama 3.2 Model**: https://ollama.ai/library/llama3.2

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- Built with assistance from **Claude Code** (AI pair programming)
- Inspired by the need for **private, local AI** in enterprise environments
- Thanks to the **FastAPI**, **Streamlit**, and **Ollama** communities

---

## Questions?

- Open an [Issue](https://github.com/YOUR_USERNAME/fastapi-streamlit-ollama-chatbot/issues)
- Read the [Technical Documentation](TECHNICAL.md)
- Check the [GitHub Setup Guide](GITHUB_SETUP.md)

---

**⭐ If this project helped you, give it a star!**

**📝 Read the full story**: [Medium Blog Post - Building an AI Chatbot with FastAPI, Streamlit, and Ollama]

---

*Built with ☕ and curiosity by a DevOps engineer exploring AI.*
*Last Updated: 2025-11-19*
