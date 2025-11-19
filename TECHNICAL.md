# Technical Documentation: AI Chatbot Integration

This document provides detailed technical information about how the AI chatbot is integrated into the FastAPI + Streamlit application.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Backend Implementation](#backend-implementation)
3. [Frontend Implementation](#frontend-implementation)
4. [Ollama Integration](#ollama-integration)
5. [API Flow](#api-flow)
6. [Code Deep Dive](#code-deep-dive)
7. [Testing](#testing)
8. [Troubleshooting](#troubleshooting)
9. [Performance Optimization](#performance-optimization)

---

## Architecture Overview

### System Components

```
┌────────────────────────────────────────────────────────┐
│                    User Browser                        │
│                 http://localhost:8501                  │
└───────────────────────┬────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────┐
│              Streamlit Frontend (Python)               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Products   │  │   Product    │  │  AI Chatbot  │ │
│  │   Overview   │  │   Details    │  │     Page     │ │
│  └──────────────┘  └──────────────┘  └───────┬──────┘ │
│                                                │        │
│  Port: 8501                                    │        │
└────────────────────────────────────────────────┼────────┘
                        │                        │
                        │ HTTP GET               │ ollama.chat()
                        ▼                        ▼
        ┌───────────────────────┐    ┌─────────────────────┐
        │  FastAPI Backend      │    │   Ollama Server     │
        │                       │    │                     │
        │  Endpoints:           │    │  Model: llama3.2    │
        │  - /                  │    │  Port: 11434        │
        │  - /health            │    │                     │
        │  - /products          │    │  Runs locally       │
        │  - /products/{name}   │    │  No internet needed │
        │  - /products/full/all │    │                     │
        │                       │    │                     │
        │  Port: 8000           │    └─────────────────────┘
        └───────────────────────┘
                        │
                        ▼
        ┌───────────────────────┐
        │    Mock Data Store    │
        │  (Will be DynamoDB)   │
        └───────────────────────┘
```

### Technology Stack

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| Backend Framework | FastAPI | 0.115.0 | REST API server |
| Backend Server | Uvicorn | 0.32.0 | ASGI web server |
| Data Validation | Pydantic | 2.9.2 | Request/response models |
| Frontend Framework | Streamlit | 1.51.0 | Interactive web UI |
| HTTP Client | Requests | 2.32.5 | API communication |
| Data Processing | Pandas | 2.3.3 | Data manipulation |
| LLM Runtime | Ollama | - | Local LLM server |
| LLM Client | ollama-python | 0.4.4 | Python Ollama client |
| AI Model | Llama 3.2 | latest | Natural language processing |

---

## Backend Implementation

### File: `backend/main.py`

#### 1. FastAPI Application Setup

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Product Component API - Local Test")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Why CORS?**
- Streamlit runs on port 8501
- FastAPI runs on port 8000
- Different ports = different origins = CORS needed

#### 2. Data Models (Pydantic)

```python
class Component(BaseModel):
    name: str
    version: str
    last_updated: str

class Product(BaseModel):
    product_name: str
    version: str
    components: List[Component]

class ProductSummary(BaseModel):
    product_name: str
    version: str
    component_count: int
```

**Benefits**:
- Automatic validation
- Auto-generated API docs
- Type safety
- JSON serialization

#### 3. Mock Data Structure

```python
MOCK_DATA = {
    "products": [
        {
            "product_name": "ProductA",
            "version": "2.1.0",
            "components": [
                {"name": "ComponentX", "version": "1.5.0", "last_updated": "2024-11-15"},
                {"name": "ComponentY", "version": "2.0.1", "last_updated": "2024-11-10"}
            ]
        },
        # ... more products
    ]
}
```

**Future**: Replace with DynamoDB queries using boto3.

#### 4. API Endpoints

| Endpoint | Method | Response Model | Purpose |
|----------|--------|----------------|---------|
| `/` | GET | Dict | API information |
| `/health` | GET | Dict | Health check |
| `/products` | GET | List[ProductSummary] | Product list |
| `/products/{name}` | GET | Product | Product details |
| `/products/{name}/components` | GET | List[Component] | Product components |
| `/products/full/all` | GET | List[Product] | All data (for AI) |

**Special endpoint for AI**:
```python
@app.get("/products/full/all", response_model=List[Product])
async def get_all_products_full():
    """Get all products with complete component details"""
    return [Product(**p) for p in MOCK_DATA["products"]]
```

This endpoint provides the complete dataset that Ollama uses for context.

---

## Frontend Implementation

### File: `frontend/app.py`

#### 1. Imports and Configuration

```python
import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import ollama
import json

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Product Component Dashboard",
    page_icon="📦",
    layout="wide"
)
```

#### 2. API Helper Function

```python
def call_api(endpoint):
    try:
        response = requests.get(f"{API_URL}{endpoint}")
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.ConnectionError:
        return None, "Cannot connect to API"
    except requests.exceptions.HTTPError as e:
        return None, f"API Error: {e}"
    except Exception as e:
        return None, f"Error: {str(e)}"
```

**Error Handling**:
- Connection errors (API not running)
- HTTP errors (404, 500, etc.)
- Generic exceptions

#### 3. Navigation Structure

```python
page = st.sidebar.radio("Go to", [
    "Products Overview",
    "Product Details",
    "AI Chatbot",
    "API Health"
])
```

Uses Streamlit's built-in sidebar radio buttons for page navigation.

---

## Ollama Integration

### How It Works

#### 1. Chat Session Management

```python
# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []
```

**Session State**:
- Persists across Streamlit reruns
- Stores chat history
- Maintains conversation context

#### 2. User Input Handling

```python
if prompt := st.chat_input("Ask me anything about products..."):
    # Add to history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display in UI
    with st.chat_message("user"):
        st.markdown(prompt)
```

**Walrus Operator (`:=`)**:
- Assigns and checks in one line
- Python 3.8+ feature

#### 3. Data Fetching

```python
# Fetch all product data
products_data, error = call_api("/products/full/all")

if error:
    response = f"Sorry, I couldn't fetch the product data. Error: {error}"
    st.error(response)
```

**Why fetch all data?**
- Current dataset is small (3 products)
- Provides full context to AI
- Future: Use function calling for large datasets

#### 4. Context Building

```python
context = f"""You are a helpful assistant for a product management system.
Here is the current product data:

{json.dumps(products_data, indent=2)}

User question: {prompt}

Please provide a helpful, concise answer based on the data above.
If the question asks for specific products, components, or versions,
extract that information from the data.
Format your response in a clear, easy-to-read way."""
```

**Prompt Engineering**:
- Clear role definition
- Structured data in JSON format
- User question context
- Response formatting instructions

#### 5. Ollama API Call

```python
response_stream = ollama.chat(
    model='llama3.2',
    messages=[{
        'role': 'user',
        'content': context
    }],
    stream=True
)
```

**Parameters**:
- `model`: Which Ollama model to use
- `messages`: OpenAI-compatible message format
- `stream`: Enable streaming responses

#### 6. Response Streaming

```python
response = ""
response_placeholder = st.empty()

for chunk in response_stream:
    if 'message' in chunk and 'content' in chunk['message']:
        response += chunk['message']['content']
        response_placeholder.markdown(response + "▌")

response_placeholder.markdown(response)
```

**Streaming Benefits**:
- Real-time feedback
- Better UX (feels faster)
- Cursor animation (▌)

#### 7. Response Persistence

```python
st.session_state.messages.append({
    "role": "assistant",
    "content": response
})
```

Saves AI response to chat history for future reference.

---

## API Flow

### Complete Request Flow

```
1. User Types Question
   ↓
2. Streamlit Captures Input
   ↓
3. Add to Session State
   ↓
4. HTTP GET → FastAPI (/products/full/all)
   ↓
5. FastAPI Returns JSON Data
   ↓
6. Build Context String (Data + Question)
   ↓
7. ollama.chat() → Local Ollama Server
   ↓
8. Ollama Processes with llama3.2 Model
   ↓
9. Stream Chunks Back to Streamlit
   ↓
10. Display in UI (word-by-word)
   ↓
11. Save to Session State
```

### Sequence Diagram

```
User          Streamlit        FastAPI         Ollama
 │               │               │               │
 │───Question───▶│               │               │
 │               │               │               │
 │               │──GET /full───▶│               │
 │               │               │               │
 │               │◀──JSON Data───│               │
 │               │               │               │
 │               │──Context+Q───────────────────▶│
 │               │               │               │
 │               │◀─Stream Chunk─────────────────│
 │               │◀─Stream Chunk─────────────────│
 │               │◀─Stream Chunk─────────────────│
 │               │               │               │
 │◀──Response────│               │               │
 │               │               │               │
```

---

## Code Deep Dive

### AI Chatbot Page Implementation

#### Full Code with Annotations

```python
# Page: AI Chatbot
elif page == "AI Chatbot":
    # Header
    st.header("🤖 AI Product Assistant")
    st.markdown("Ask questions about products in natural language!")

    # Initialize chat history (runs once per session)
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display existing chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):  # "user" or "assistant"
            st.markdown(message["content"])

    # Chat input widget (bottom of page)
    if prompt := st.chat_input("Ask me anything about products..."):

        # 1. Save user message
        st.session_state.messages.append({"role": "user", "content": prompt})

        # 2. Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # 3. Generate AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):  # Loading indicator

                # Fetch data from API
                products_data, error = call_api("/products/full/all")

                if error:
                    response = f"Sorry, I couldn't fetch the product data. Error: {error}"
                    st.error(response)
                else:
                    # Build context for LLM
                    context = f"""You are a helpful assistant for a product management system.
Here is the current product data:

{json.dumps(products_data, indent=2)}

User question: {prompt}

Please provide a helpful, concise answer based on the data above."""

                    try:
                        # Call Ollama
                        response_stream = ollama.chat(
                            model='llama3.2',
                            messages=[{'role': 'user', 'content': context}],
                            stream=True
                        )

                        # Stream response
                        response = ""
                        response_placeholder = st.empty()

                        for chunk in response_stream:
                            if 'message' in chunk and 'content' in chunk['message']:
                                response += chunk['message']['content']
                                # Update UI with cursor
                                response_placeholder.markdown(response + "▌")

                        # Final display (no cursor)
                        response_placeholder.markdown(response)

                    except Exception as e:
                        response = f"Error with Ollama: {str(e)}"
                        st.error(response)

                # 4. Save assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response
                })

    # Clear chat button
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()  # Refresh UI

    # Example queries (collapsible)
    with st.expander("💡 Example Questions"):
        st.markdown("""
        - What products do we have?
        - Show me all components in ProductA
        - Which products have version greater than 2.0?
        - List all components updated in November 2024
        """)
```

---

## Testing

### 1. Test Backend API

```bash
# Terminal 1: Start backend
cd backend
source venv/bin/activate
python main.py

# Terminal 2: Test endpoints
curl http://localhost:8000/health
curl http://localhost:8000/products
curl http://localhost:8000/products/ProductA
curl http://localhost:8000/products/full/all
```

### 2. Test Ollama

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Test model directly
ollama run llama3.2 "List 3 products from this data: [...]"
```

### 3. Test Full Integration

```bash
# Terminal 1: Backend running on 8000
# Terminal 2: Ollama running (automatic)
# Terminal 3: Start frontend
cd frontend
source venv/bin/activate
streamlit run app.py

# Open browser: http://localhost:8501
# Navigate to "AI Chatbot"
# Ask: "What products do we have?"
```

### 4. Test Error Scenarios

| Scenario | Expected Behavior |
|----------|-------------------|
| Backend down | "Cannot connect to API" error |
| Ollama not running | "Error with Ollama" message |
| Invalid product name | 404 from FastAPI |
| Network issue | Connection error with retry suggestion |

---

## Troubleshooting

### Common Issues

#### 1. "Cannot connect to API"

**Cause**: FastAPI backend not running

**Solution**:
```bash
cd backend
source venv/bin/activate
python main.py
```

Verify: `curl http://localhost:8000/health`

#### 2. "Error with Ollama"

**Cause**: Ollama server not running

**Solution**:
Ollama should auto-start, but check:
```bash
curl http://localhost:11434/api/tags
```

If fails:
```bash
ollama serve
```

#### 3. "Module not found: ollama"

**Cause**: Package not installed

**Solution**:
```bash
cd frontend
source venv/bin/activate
pip install ollama==0.4.4
```

#### 4. Slow Responses

**Cause**: Large model or cold start

**Solutions**:
- First query is always slower (model loading)
- Use smaller model: `ollama pull llama3.2:1b`
- Ensure sufficient RAM (4GB+ free)

#### 5. Port Already in Use

**Cause**: Previous instance still running

**Solution**:
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 8501
lsof -ti:8501 | xargs kill -9
```

---

## Performance Optimization

### Current Performance (M1 MacBook Pro)

| Metric | Value |
|--------|-------|
| Backend startup | ~1 second |
| Frontend startup | ~2 seconds |
| First Ollama query | 3-5 seconds |
| Subsequent queries | 2-3 seconds |
| Model RAM usage | 2GB |

### Optimization Strategies

#### 1. For Large Datasets

**Problem**: Sending 10,000 products to Ollama will timeout

**Solution**: Implement function calling
```python
# Instead of sending all data, define functions
tools = [
    {
        "name": "get_product",
        "description": "Get specific product by name",
        "parameters": {"product_name": "string"}
    },
    {
        "name": "search_products",
        "description": "Search products by filter",
        "parameters": {"filter": "string"}
    }
]

# Let Ollama decide which function to call
# Only fetch what's needed
```

#### 2. Caching

```python
import functools

@functools.lru_cache(maxsize=128)
def call_api_cached(endpoint):
    """Cache API responses for 5 minutes"""
    return call_api(endpoint)
```

#### 3. Smaller Model

```bash
# Use 1B parameter model (faster, less RAM)
ollama pull llama3.2:1b

# Update code:
model='llama3.2:1b'
```

#### 4. Disable Streaming for Speed

```python
# Non-streaming is faster
response = ollama.chat(
    model='llama3.2',
    messages=[...],
    stream=False  # Faster, but no visual feedback
)
```

---

## Next Steps

### Production Readiness

1. **Database Integration**
   - Replace mock data with DynamoDB
   - Add boto3 to backend
   - Implement proper error handling

2. **Authentication**
   - Add JWT tokens
   - Secure API endpoints
   - User session management

3. **Dockerization**
   ```dockerfile
   # Dockerfile for backend
   FROM python:3.11-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY . .
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0"]
   ```

4. **Kubernetes Deployment**
   - Deploy to EKS
   - Use ConfigMaps for configuration
   - Add health checks and probes

5. **Monitoring**
   - Add Prometheus metrics
   - Log aggregation with ELK
   - Trace requests with OpenTelemetry

---

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Ollama Documentation](https://ollama.ai/docs)
- [Llama 3.2 Model Card](https://ollama.ai/library/llama3.2)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

**Last Updated**: 2025-11-19
**Version**: 1.0.0
**Author**: DevOps Engineer experimenting with local AI
