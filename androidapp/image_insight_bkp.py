import streamlit as st
from PIL import Image
import os
import io
import requests
import datetime
import ssl
import certifi
import base64


# Page Configuration
st.set_page_config(
    page_title="Vision AI | Image Insight",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS to match the React App's aesthetic
st.markdown("""
    <style>
    .main-title {
        font-size: 2.5rem;
        background: -webkit-linear-gradient(left, #4f46e5, #7c3aed);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        color: #64748b;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #4f46e5;
        color: white;
        border: none;
        border-radius: 0.75rem;
        padding: 0.75rem 1rem;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background-color: #4338ca;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .result-box {
        background-color: white;
        padding: 1.5rem;
        border-radius: 1rem;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    }
    </style>
""", unsafe_allow_html=True)

# Session State Initialization
if 'analysis' not in st.session_state:
    st.session_state.analysis = ""
if 'loading' not in st.session_state:
    st.session_state.loading = False

# Sidebar for Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Try to get API key from environment, otherwise ask user
    env_api_key = os.getenv("GEMINI_API_KEY")
    api_key = st.text_input(
        "Gemini API Key",
        value=env_api_key if env_api_key else "",
        type="password",
        help="Get your key from Google AI Studio"
    )
    
    st.markdown("---")
    st.markdown("### 🤖 Model")
    st.caption("Powered by **Gemini 2.5 Flash**")
    
    st.markdown("---")
    st.markdown("### 📝 Hints")
    st.info("Try asking for specific details like JSON output, lists, or creative stories!")

# Main App Header
st.markdown('<div class="main-title">Vision AI</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Upload an image and let Gemini describe it for you.</div>', unsafe_allow_html=True)

# Main Layout
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("📤 Upload Image")
    
    uploaded_file = st.file_uploader(
        "Choose an image...", 
        type=['png', 'jpg', 'jpeg', 'webp'],
        label_visibility="collapsed"
    )

    if uploaded_file:
        # Display the uploaded image
        image = Image.open(uploaded_file)
        st.image(image, caption="Preview", use_container_width=True)
        
        # Prompt Input
        st.subheader("💬 Custom Prompt")
        prompt = st.text_area(
            "Ask something specific...",
            value="Describe this image in detail. What objects, colors, and mood do you see?",
            height=100
        )
        
        # Analyze Button
        analyze_clicked = st.button("✨ Analyze Image", disabled=not api_key)
        
        if not api_key:
            st.warning("Please enter your Gemini API Key in the sidebar to proceed.")
            
    else:
        # Placeholder styling
        st.info("👆 Start by uploading an image above.")

with col2:
    st.subheader("🧠 Analysis Results")
    
    result_container = st.container()
    
    if uploaded_file and analyze_clicked:
        if not api_key:
            st.error("API Key is missing.")
        else:
            try:
                with st.spinner("Analyzing image..."):
                    # Initialize Client
                    client = genai.Client(api_key=api_key)
                    
                    # Process the image for the API
                    # The newer google-genai SDK handles PIL images directly often,
                    # but converting to explicit types is safer for streams/bytes.
                    
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[
                            prompt,
                            image
                        ]
                    )
                    
                    st.session_state.analysis = response.text
                    
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

    # Display Result
    if st.session_state.analysis:
        with result_container:
            st.markdown(f"""
                <div class="result-box">
                    {st.session_state.analysis}
                </div>
            """, unsafe_allow_html=True)
            
            # Copy helper (Streamlit code blocks have copy buttons built-in)
            st.markdown("### Raw Text")
            st.code(st.session_state.analysis, language="markdown")
            
    elif not uploaded_file:
        st.markdown("""
            <div style="text-align: center; padding: 3rem; color: #94a3b8; border: 2px dashed #e2e8f0; border-radius: 1rem;">
                <p>Results will appear here</p>
            </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #64748b; font-size: 0.875rem;'>"
    "Built with Streamlit & Google Gemini 2.5 Flash"
    "</div>", 
    unsafe_allow_html=True
)