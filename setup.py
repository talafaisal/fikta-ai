#!/usr/bin/env python3
"""
Fikta.AI Phase 1 Setup Script
Run this script to set up the complete project structure and dependencies.
"""

import os
import sys
import subprocess
from pathlib import Path

def create_directory_structure():
    """Create the complete project directory structure."""
    
    directories = [
        "backend",
        "backend/config",
        "backend/api",
        "backend/api/routes", 
        "backend/core",
        "backend/core/agents",
        "backend/core/tools",
        "backend/models",
        "backend/utils",
        "frontend",
        "frontend/components",
        "frontend/utils",
        "tests",
        "tests/test_api",
        "tests/test_core", 
        "tests/test_utils",
        "docs",
        "temp"
    ]
    
    print("Creating directory structure...")
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        # Create __init__.py files for Python packages
        if not directory.startswith(("docs", "temp")):
            init_file = Path(directory) / "__init__.py"
            init_file.touch(exist_ok=True)
    
    print("✅ Directory structure created")

def create_requirements_file():
    """Create requirements.txt with all dependencies."""
    
    requirements = """# Core Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
streamlit==1.28.1

# AI/LLM Dependencies
langchain==0.0.340
langchain-openai==0.0.2
openai==1.3.5

# Data Generation
faker==20.1.0
pandas==2.1.3
openpyxl==3.1.2
python-docx==1.1.0

# File Handling
python-multipart==0.0.6
aiofiles==23.2.1

# Validation & Schemas
pydantic==2.5.0
pydantic-settings==2.1.0

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2

# Development
python-dotenv==1.0.0
black==23.11.0
flake8==6.1.0

# Optional Cloud Deployment
gunicorn==21.2.0"""
    
    with open("requirements.txt", "w") as f:
        f.write(requirements)
    
    print("✅ requirements.txt created")

def create_env_file():
    """Create .env.example file."""
    
    env_content = """# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4

# Application Settings
APP_NAME=Fikta.AI
APP_VERSION=1.0.0
DEBUG=True
LOG_LEVEL=INFO

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# File Storage
TEMP_DIR=./temp
MAX_FILE_SIZE_MB=50
FILE_RETENTION_HOURS=24"""
    
    with open(".env.example", "w") as f:
        f.write(env_content)
    
    print("✅ .env.example created")

def create_gitignore():
    """Create .gitignore file."""
    
    gitignore_content = """# Environment variables
.env
.env.local

# Python
__pycache__/
*.py[cod]
*.pyc
*.pyo
*.pyd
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
env/
ENV/
.venv/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Testing
.pytest_cache/
.coverage
htmlcov/

# Temporary files
temp/
*.tmp
*.log

# OS
.DS_Store
Thumbs.db

# Generated files
*.csv
*.xlsx
*.docx
*.txt
*.zip"""
    
    with open(".gitignore", "w") as f:
        f.write(gitignore_content)
    
    print("✅ .gitignore created")

def create_basic_fastapi_app():
    """Create basic FastAPI application with health check."""
    
    # Settings
    settings_content = '''from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    app_name: str = "Fikta.AI"
    app_version: str = "1.0.0"
    debug: bool = True
    openai_api_key: str = ""
    temp_dir: str = "./temp"
    
    class Config:
        env_file = ".env"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        os.makedirs(self.temp_dir, exist_ok=True)

settings = Settings()'''
    
    with open("backend/config/settings.py", "w") as f:
        f.write(settings_content)
    
    # Main app
    main_content = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.config.settings import settings
from backend.api.routes.health import router as health_router

app = FastAPI(
    title=settings.app_name,
    description="AI-powered mock data generation platform",
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/health", tags=["health"])

@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)'''
    
    with open("backend/main.py", "w") as f:
        f.write(main_content)
    
    # Health router
    health_content = '''from fastapi import APIRouter
from datetime import datetime
from backend.config.settings import settings

router = APIRouter()

@router.get("/")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.app_version
    }

@router.get("/ready")
async def readiness_check():
    return {"status": "ready", "app": settings.app_name}'''
    
    with open("backend/api/routes/health.py", "w") as f:
        f.write(health_content)
    
    print("✅ Basic FastAPI app created")

def create_basic_streamlit_app():
    """Create basic Streamlit frontend."""
    
    streamlit_content = '''import streamlit as st
import requests
import os

st.set_page_config(
    page_title="Fikta.AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Fikta.AI - Mock Data Generator")
st.markdown("Welcome to your AI-powered mock data generation platform!")

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.selectbox("Choose a page", ["Home", "Generate Data", "Documents", "Assistant"])

if page == "Home":
    st.markdown("""
    ## Welcome to Fikta.AI!
    
    This platform helps you generate realistic mock data for:
    - **CSV/Excel**: Structured tabular data
    - **Documents**: DOCX files with realistic content  
    - **Text Files**: Various text formats for testing
    - **Smart Assistant**: AI-powered data generation
    
    ### Getting Started
    1. Set up your OpenAI API key in the `.env` file
    2. Choose a generation type from the sidebar
    3. Provide prompts and specifications
    4. Download your generated files!
    """)
    
    # Health check
    try:
        response = requests.get("http://localhost:8000/health/")
        if response.status_code == 200:
            st.success("✅ Backend is running and healthy!")
        else:
            st.error("❌ Backend health check failed")
    except:
        st.warning("⚠️ Backend not accessible. Make sure to run: `python backend/main.py`")

elif page == "Generate Data":
    st.header("📊 Generate Tabular Data")
    st.info("This feature will be implemented in Phase 2")
    
elif page == "Documents":
    st.header("📄 Generate Documents")
    st.info("This feature will be implemented in Phase 2")
    
elif page == "Assistant":
    st.header("🤖 Smart Assistant")
    st.info("This feature will be implemented in Phase 3")

# Footer
st.markdown("---")
st.markdown("*Fikta.AI v1.0.0 - Phase 1 Setup Complete*")'''
    
    with open("frontend/app.py", "w") as f:
        f.write(streamlit_content)
    
    print("✅ Basic Streamlit app created")

def create_readme():
    """Create README.md with setup instructions."""
    
    readme_content = """# Fikta.AI - Mock Data Generator

AI-powered platform for generating realistic mock data in various formats.

## Phase 1 Setup Complete ✅

### Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Up Environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Run Backend**
   ```bash
   python backend/main.py
   ```

4. **Run Frontend** (in another terminal)
   ```bash
   streamlit run frontend/app.py
   ```

5. **Access the Application**
   - Backend API: http://localhost:8000
   - Frontend UI: http://localhost:8501
   - API Docs: http://localhost:8000/docs

### Project Structure

```
fikta-ai/
├── backend/           # FastAPI backend
├── frontend/          # Streamlit frontend  
├── tests/             # Test files
├── docs/              # Documentation
├── temp/              # Temporary file storage
└── requirements.txt   # Dependencies
```

### Next Steps (Phase 2)

- Implement core data generation tools
- Add CSV/Excel generators
- Add document generators
- Add file bundling functionality

### Health Check

Visit http://localhost:8000/health to verify the backend is running.
"""
    
    with open("README.md", "w") as f:
        f.write(readme_content)
    
    print("✅ README.md created")

def main():
    """Main setup function."""
    print("🚀 Setting up Fikta.AI - Phase 1")
    print("=" * 50)
    
    try:
        create_directory_structure()
        create_requirements_file()
        create_env_file()
        create_gitignore()
        create_basic_fastapi_app()
        create_basic_streamlit_app()
        create_readme()
        
        print("\n" + "=" * 50)
        print("✅ Phase 1 Setup Complete!")
        print("\nNext steps:")
        print("1. cp .env.example .env")
        print("2. Edit .env and add your OpenAI API key")
        print("3. pip install -r requirements.txt")
        print("4. python backend/main.py")
        print("5. streamlit run frontend/app.py")
        print("\nThen visit: http://localhost:8501")
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
