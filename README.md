# Fikta.AI - Mock Data Generator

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
