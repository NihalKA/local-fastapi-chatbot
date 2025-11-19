# GitHub Repository Setup Guide

This guide helps you prepare and publish this project to GitHub.

---

## Prerequisites

- Git installed on your machine
- GitHub account created
- GitHub CLI (optional but recommended): `brew install gh`

---

## Step 1: Clean Up Project

### Remove Unnecessary Files

```bash
cd /Users/nihal/Documents/LLMOps/local-fastapi-test

# Remove virtual environments (don't commit these!)
rm -rf venv
rm -rf backend/venv
rm -rf frontend/venv

# Remove Python cache files
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
find . -type d -name "*.egg-info" -exec rm -rf {} +

# Remove old test files (optional)
rm -f test_api.py  # This was for local testing only

# Keep only essential files
```

### Files to Keep

```
local-fastapi-test/
├── backend/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── app.py
│   └── requirements.txt
├── .env
├── .gitignore          # Create this!
├── README.md
├── TECHNICAL.md
├── MEDIUM_BLOG.md      # Optional - for reference
├── claude_desktop.md   # Optional - for reference
└── GITHUB_SETUP.md     # This file
```

---

## Step 2: Create .gitignore

```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environments
venv/
ENV/
env/
.venv

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Environment
.env
*.env.local

# Logs
*.log

# Testing
.pytest_cache/
.coverage
htmlcov/

# Streamlit
.streamlit/

EOF
```

---

## Step 3: Initialize Git Repository

```bash
# Initialize git
git init

# Check what will be committed
git status

# Add all files
git add .

# Create first commit
git commit -m "Initial commit: FastAPI + Streamlit + Ollama chatbot integration"
```

---

## Step 4: Create GitHub Repository

### Option A: Using GitHub CLI (Recommended)

```bash
# Login to GitHub
gh auth login

# Create repository (public)
gh repo create fastapi-streamlit-ollama-chatbot \
  --public \
  --description "AI-powered product dashboard using FastAPI, Streamlit, and local Ollama LLM" \
  --source=. \
  --remote=origin \
  --push

# Done! Your code is now on GitHub
```

### Option B: Using GitHub Website

1. Go to https://github.com/new
2. Fill in details:
   - **Repository name**: `fastapi-streamlit-ollama-chatbot`
   - **Description**: `AI-powered product dashboard using FastAPI, Streamlit, and local Ollama LLM`
   - **Visibility**: Public
   - **Don't** initialize with README (we already have one)
3. Click "Create repository"
4. Follow the instructions:

```bash
git remote add origin https://github.com/YOUR_USERNAME/fastapi-streamlit-ollama-chatbot.git
git branch -M main
git push -u origin main
```

---

## Step 5: Add Screenshots to README

### Take Screenshots

1. **Dashboard Overview**:
   - Open http://localhost:8501
   - Navigate to "Products Overview"
   - Take screenshot
   - Save as `screenshots/products-overview.png`

2. **Product Details**:
   - Navigate to "Product Details"
   - Select a product
   - Take screenshot
   - Save as `screenshots/product-details.png`

3. **AI Chatbot**:
   - Navigate to "AI Chatbot"
   - Ask a question and show response
   - Take screenshot
   - Save as `screenshots/ai-chatbot.png`

4. **API Health**:
   - Navigate to "API Health"
   - Take screenshot
   - Save as `screenshots/api-health.png`

### Add Screenshots to GitHub

```bash
# Create screenshots directory
mkdir screenshots

# Move your screenshots there
# Then commit
git add screenshots/
git commit -m "Add screenshots for documentation"
git push
```

### Update README with Images

```markdown
## Screenshots

### Products Overview
![Products Overview](screenshots/products-overview.png)

### AI Chatbot in Action
![AI Chatbot](screenshots/ai-chatbot.png)

### Product Details
![Product Details](screenshots/product-details.png)
```

---

## Step 6: Add Topics/Tags

On your GitHub repository page:
1. Click the gear icon next to "About"
2. Add topics:
   - `fastapi`
   - `streamlit`
   - `ollama`
   - `llama`
   - `ai-chatbot`
   - `python`
   - `local-llm`
   - `machine-learning`
   - `devops`

---

## Step 7: Create Releases (Optional)

```bash
# Tag your first release
git tag -a v1.0.0 -m "First release: Basic chatbot integration"
git push origin v1.0.0

# Or use GitHub CLI
gh release create v1.0.0 \
  --title "v1.0.0 - Initial Release" \
  --notes "FastAPI + Streamlit + Ollama chatbot integration"
```

---

## Step 8: Update Medium Blog with GitHub URL

Once your repository is live, update `MEDIUM_BLOG.md`:

Replace all instances of `[GitHub URL]` with your actual URL:
```
https://github.com/YOUR_USERNAME/fastapi-streamlit-ollama-chatbot
```

---

## Step 9: Add License (Optional)

```bash
# Create MIT License
cat > LICENSE << 'EOF'
MIT License

Copyright (c) 2025 [Your Name]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF

git add LICENSE
git commit -m "Add MIT License"
git push
```

---

## Step 10: Publish Medium Blog

1. Copy content from `MEDIUM_BLOG.md`
2. Go to https://medium.com/new-story
3. Paste content
4. Add your screenshots
5. Replace `[GitHub URL]` with actual repository URL
6. Add tags: AI, Python, FastAPI, Streamlit, Ollama, DevOps, ChatBot
7. Preview and publish!

---

## Final Repository Structure

```
fastapi-streamlit-ollama-chatbot/
├── .gitignore
├── LICENSE
├── README.md               # Main documentation
├── TECHNICAL.md            # Technical deep dive
├── backend/
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── app.py
│   └── requirements.txt
├── screenshots/
│   ├── products-overview.png
│   ├── product-details.png
│   ├── ai-chatbot.png
│   └── api-health.png
└── .env.example            # Example environment file
```

---

## Useful Git Commands

### Update after changes
```bash
git status
git add .
git commit -m "Your commit message"
git push
```

### Check repository URL
```bash
git remote -v
```

### View commit history
```bash
git log --oneline
```

### Create a new branch
```bash
git checkout -b feature/your-feature-name
```

---

## Tips for Better Documentation

1. **Add a demo GIF**: Use tools like [Kap](https://getkap.co/) to record your screen
2. **Add badges**: Use [shields.io](https://shields.io/) for README badges
3. **Enable GitHub Pages**: Host documentation online
4. **Add Contributing.md**: If you want others to contribute
5. **Add Issue Templates**: Help users report bugs effectively

---

## Example README Badges

```markdown
![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-009688.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.51.0-FF4B4B.svg)
![Ollama](https://img.shields.io/badge/Ollama-llama3.2-000000.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
```

---

## Your Repository URL

After completing steps above, your repository will be at:

```
https://github.com/YOUR_USERNAME/fastapi-streamlit-ollama-chatbot
```

Share this URL in:
- Your Medium blog post
- LinkedIn
- Twitter/X
- Reddit (r/Python, r/LocalLLaMA, r/FastAPI)
- Hacker News

---

**Questions?** Open an issue on GitHub or add comments in your Medium blog!
