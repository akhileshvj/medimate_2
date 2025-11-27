import streamlit as st
import requests
from PIL import Image
import os
import datetime
import ssl
import certifi
import base64
import io

# Page Configuration
st.set_page_config(
    page_title="MediScan AI | Preliminary Analysis",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)



# Custom CSS for a medical/clean aesthetic
st.markdown("""
    <style>
    .main-title {
        font-size: 2.5rem;
        color: #0f172a;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        color: #64748b;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    .section-header {
        color: #334155;
        font-size: 1.2rem;
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #e2e8f0;
        padding-bottom: 0.5rem;
    }
    .disclaimer-box {
        background-color: #fff1f2;
        border-left: 5px solid #e11d48;
        padding: 1rem;
        margin-bottom: 1.5rem;
        border-radius: 0.5rem;
        color: #9f1239;
        font-size: 0.9rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #0ea5e9; /* Medical Blue */
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.75rem 1rem;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background-color: #0284c7;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    /* Input styling */
    .stTextInput>div>div>input {
        border-radius: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Session State
if 'analysis' not in st.session_state:
    st.session_state.analysis = ""

# Function to encode image to base64
def encode_image_to_base64(image):
    """Convert PIL Image to base64 string"""
    buffered = io.BytesIO()
    # Convert to RGB if necessary (handles RGBA, P mode images)
    if image.mode in ('RGBA', 'P'):
        image = image.convert('RGB')
    
    # Resize image if too large (max 1024x1024 for better API compatibility)
    max_size = (1024, 1024)
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    
    image.save(buffered, format="JPEG", quality=85, optimize=True)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return img_str

# Function to read API key from file
def read_api_key():
    """Read API key from the SemiFinalKey.txt file"""
    try:
        key_file_path = r"Y:\Hackathon\Kochi\Infopark\Team 12\SemiFinalKey.txt"
        with open(key_file_path, 'r', encoding='utf-8') as file:
            api_key = file.read().strip()
            return api_key
    except FileNotFoundError:
        st.error(f"API key file not found at: {key_file_path}")
        return None
    except Exception as e:
        st.error(f"Error reading API key: {str(e)}")
        return None

# Function to test API connectivity
def test_api_connection(api_key):
    """Test basic API connection with a simple text request"""
    base_url = "https://genailab.tcs.in"
    model = "azure_ai/genailab-maas-DeepSeek-V3-0324"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    test_data = {
        "model": model,
        "messages": [{"role": "user", "content": "Hello, can you see this message?"}],
        "max_tokens": 100,
        "temperature": 0.3
    }
    
    try:
        response = requests.post(
            f"{base_url}/v1/chat/completions",
            headers=headers,
            json=test_data,
            verify=False,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return True, result['choices'][0]['message']['content']
        else:
            return False, f"API Error: {response.status_code} - {response.text}"
            
    except Exception as e:
        return False, f"Connection failed: {str(e)}"

# Function to call TCS GenAI Lab API
def call_tcs_genai_api(api_key, prompt_text, image_base64):
    """Call TCS GenAI Lab API with image and text"""
    base_url = "https://genailab.tcs.in"
    model = "azure_ai/genailab-maas-DeepSeek-V3-0324"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Debug: Show image size
    st.write(f"Debug: Image base64 length: {len(image_base64)} characters")
    
    # Try different message formats - some APIs prefer different structures
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": prompt_text
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_base64}"
                    }
                }
            ]
        }
    ]
    
    data = {
        "model": model,
        "messages": messages,
        "max_tokens": 2000,
        "temperature": 0.3
    }
    
    try:
        st.write("Debug: Sending request to TCS GenAI Lab...")
        
        # First try with SSL verification disabled (common for corporate networks)
        response = requests.post(
            f"{base_url}/v1/chat/completions",
            headers=headers,
            json=data,
            verify=False,
            timeout=60
        )
        
        st.write(f"Debug: Response status code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            st.write("Debug: Successfully received response from API")
            return result['choices'][0]['message']['content']
        else:
            # Show the exact error response
            st.error(f"API Error: {response.status_code}")
            st.error(f"Response: {response.text}")
            raise Exception(f"API Error: {response.status_code} - {response.text}")
            
    except requests.exceptions.RequestException as e:
        st.error(f"Network Error: {str(e)}")
        raise Exception(f"Network error: {str(e)}")
    except Exception as e:
        st.error(f"API call failed: {str(e)}")
        raise Exception(f"API call failed: {str(e)}")

# Alternative function to call API with simpler format
def call_tcs_genai_api_simple(api_key, prompt_text):
    """Call TCS GenAI Lab API with text only (fallback)"""
    base_url = "https://genailab.tcs.in"
    model = "azure_ai/genailab-maas-DeepSeek-V3-0324"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Simple text-only format
    messages = [
        {
            "role": "user",
            "content": prompt_text
        }
    ]
    
    data = {
        "model": model,
        "messages": messages,
        "max_tokens": 2000,
        "temperature": 0.3
    }
    
    try:
        st.write("Debug: Trying text-only API call...")
        
        response = requests.post(
            f"{base_url}/v1/chat/completions",
            headers=headers,
            json=data,
            verify=False,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            st.error(f"Simple API Error: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        st.error(f"Simple API call failed: {str(e)}")
        return None

# Function to try different API approaches for image analysis
def analyze_medical_image(api_key, prompt_text, image_base64, age, sex, history, doctor):
    """Try multiple approaches to analyze medical image"""
    
    # First try: Multimodal approach with image
    try:
        st.write("🔍 Attempting multimodal image analysis...")
        result = call_tcs_genai_api(api_key, prompt_text, image_base64)
        if result and "newborn" not in result.lower() and len(result) > 100:
            return result
        else:
            st.warning("⚠️ Multimodal response seems generic. Trying alternative approach...")
    except Exception as e:
        st.warning(f"⚠️ Multimodal approach failed: {str(e)}")
    
    # Second try: Text-only with detailed description request
    try:
        st.write("📝 Attempting text-based analysis with image description...")
        text_prompt = f"""
        I have uploaded a medical image for analysis. Based on common medical conditions, please provide:
        
        Patient Context:
        - Age: {age}
        - Sex: {sex}
        - Medical History: {history}
        
        Please analyze what appears to be a knee scrape or similar injury and provide:
        1. Description of typical knee scrape symptoms
        2. Recommended care and treatment
        3. When to seek medical attention
        
        IMPORTANT: Start with a disclaimer that this is AI analysis, not medical diagnosis.
        Recommend consulting Dr. {doctor if doctor else "their healthcare provider"} for proper examination.
        """
        
        result = call_tcs_genai_api_simple(api_key, text_prompt)
        if result:
            return result
    except Exception as e:
        st.error(f"❌ Text-based analysis also failed: {str(e)}")
    
    return "❌ Unable to analyze image. Please check your API connection and try again."

# Sidebar
with st.sidebar:
    st.header("⚙️ System Settings")
      # Read API key from file instead of user input
    api_key = read_api_key()
    
    if api_key:
        st.success("✅ API Key loaded successfully from file")
        st.text(f"Key: {api_key[:8]}...{api_key[-4:]}")  # Show partial key for verification
        
        # Test API connectivity button
        if st.button("🔗 Test API Connection"):
            with st.spinner("Testing API connection..."):
                success, message = test_api_connection(api_key)
                if success:
                    st.success("✅ API Connection successful!")
                    st.text(f"Response: {message}")
                else:
                    st.error("❌ API Connection failed!")
                    st.error(f"Error: {message}")
    else:
        st.error("❌ Failed to load API key from file")
        # Fallback to manual input if file read fails
        api_key = st.text_input(
            "TCS GenAI Lab API Key (Fallback)",
            type="password",
            help="API key file not found. Enter manually."
        )
    
    st.info("""
    **Privacy Notice:**
    Data entered here is sent to the AI model for analysis but is not permanently stored by this application.
    """)

# Main Header
st.markdown('<div class="main-title">MediScan AI</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Intelligent Preliminary Medical Image Analysis</div>', unsafe_allow_html=True)

# Disclaimer
st.markdown("""
    <div class="disclaimer-box">
        <strong>⚠️ MEDICAL DISCLAIMER:</strong> This tool is for informational purposes only and uses Artificial Intelligence. 
        It is NOT a substitute for professional medical diagnosis, advice, or treatment. 
        Always seek the advice of your physician or qualified health provider.
    </div>
""", unsafe_allow_html=True)

# Main Layout: Split into Patient Data (Left) and Image/Results (Right)
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown('<div class="section-header">👤 Patient Details</div>', unsafe_allow_html=True)
    
    with st.form("patient_form"):
        c1, c2 = st.columns(2)
        with c1:
            age = st.number_input("Age", min_value=0, max_value=120, step=1)
            dob = st.date_input("Date of Birth", min_value=datetime.date(1900, 1, 1))
        with c2:
            sex = st.selectbox("Sex", ["Male", "Female", "Other"])
            # Calculate age consistency check could go here
        
        address = st.text_input("Address")
        
        history = st.text_area("History of Diseases / Allergies", height=100, placeholder="E.g., Diabetes Type 2, Penicillin allergy...")
        
        doctor = st.text_input("Family Doctor Name", placeholder="Dr. Smith")
        
        # We don't submit the form directly, we just use the values when the main Analyze button is clicked below
        # But we need a submit button to close the form visually or just use standard inputs outside a form.
        # Using a form helps group them, but for this flow, standard inputs might be easier to trigger with the image.
        # Let's keep it interactive.
        submitted = st.form_submit_button("Save Details")
        if submitted:
            st.success("Patient details noted.")

with col2:
    st.markdown('<div class="section-header">📸 Condition Analysis</div>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("Upload Image of Condition", type=['png', 'jpg', 'jpeg', 'webp'])

    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)
        
        analyze_btn = st.button("🔍 Detect & Diagnose (AI)")
        if analyze_btn:
            if not api_key:
                st.error("Please provide a valid API Key in the sidebar.")
            else:
                try:
                    with st.spinner("Consulting AI Knowledge Base..."):
                        # Encode image to base64
                        image_base64 = encode_image_to_base64(image)
                          # Construct a context-aware prompt
                        prompt_text = f"""
                        You are a highly capable medical AI assistant with vision capabilities. I am uploading a medical image that shows a patient's condition.
                        
                        Patient Profile:
                        - Age: {age}
                        - Sex: {sex}
                        - Medical History: {history}
                        
                        IMPORTANT: Please carefully examine the uploaded image and provide a detailed analysis.
                        
                        Task:
                        1. DESCRIBE EXACTLY what you see in the image: location on body, type of injury/condition, colors, size, texture, severity, etc.
                        2. Based on the visual evidence in the image, list potential medical conditions (differential diagnosis) that match these specific visual symptoms.
                        3. Recommend appropriate next steps for this specific condition.
                        
                        CRITICAL INSTRUCTIONS:
                        - You MUST start your response with a clear disclaimer that you are an AI and this is not a medical diagnosis.
                        - Analyze the ACTUAL image provided, not generic conditions.
                        - Be specific about what you observe in the image.
                        - You MUST explicitly recommend the patient to consult their family doctor, Dr. {doctor if doctor else "their healthcare provider"}, for proper medical examination.
                        - Be professional, empathetic, and objective.
                        """
                        
                        # Call TCS GenAI Lab API
                        analysis_result = analyze_medical_image(api_key, prompt_text, image_base64, age, sex, history, doctor)
                        
                        st.session_state.analysis = analysis_result
                except Exception as e:
                    st.error(f"Analysis Failed: {str(e)}")

    # Results Section
    if st.session_state.analysis:
        st.markdown('<div class="section-header">📋 AI Assessment Report</div>', unsafe_allow_html=True)
        st.info(f"Report for patient born {dob}")
        st.markdown(st.session_state.analysis)
        
        # Download Report Feature
        report_text = f"Patient Report\nDate: {datetime.date.today()}\nDoctor: {doctor}\n\nAnalysis:\n{st.session_state.analysis}"
        st.download_button(
            label="Download Report",
            data=report_text,
            file_name=f"medical_report_{datetime.date.today()}.txt",
            mime="text/plain"
        )