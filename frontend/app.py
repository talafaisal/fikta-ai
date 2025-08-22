import streamlit as st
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
st.markdown("*Fikta.AI v1.0.0 - Phase 1 Setup Complete*")