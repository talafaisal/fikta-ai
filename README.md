# Fikta.AI - Mock Data Generator

AI-powered platform for generating realistic mock data in various formats.

## Version 1 🚀

This is the **first release** of Fikta.AI.  
Currently, the only supported feature is **tabular data generation (CSV)** via the backend API.  
Future versions will expand to documents, Excel, frontend UI, and more.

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
└── requirements.txt   # Dependencies
```

### Next Steps
- Document generation (coming soon)
- Excel/Word/PDF support (coming soon)
- Streamlit frontend (coming soon)
- Automated tests (coming soon)

### Health Check

Visit http://localhost:8000/health to verify the backend is running.
