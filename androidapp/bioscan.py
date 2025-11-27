import streamlit as st
import streamlit.components.v1 as components
import google.generativeai as genai

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="BioScan 3D - Multi-Symptom Analyzer",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- SESSION STATE INITIALIZATION ---
# This replicates the "Global State" from the HTML version to save selections across body parts
if 'user_selections' not in st.session_state:
    st.session_state.user_selections = {
        'Head': [],
        'Chest': [],
        'Abdomen': [],
        'Arm': [],
        'Leg': []
    }

# --- CUSTOM CSS ---
st.markdown("""
    <style>
        .stApp {
            background-color: #e0e5ec;
            color: #1a2530;
        }
        /* Customizing Streamlit Widgets for the 'Medical Slate' look */
        .stSelectbox div[data-baseweb="select"] > div {
            background-color: white;
            border-radius: 12px;
            border: 1px solid #c3cfe2;
            color: #1a2530;
        }
        .stMultiSelect div[data-baseweb="select"] > div {
            background-color: white;
            border-radius: 12px;
            border: 1px solid #c3cfe2;
        }
        .stButton button {
            background-color: #0056b3;
            color: white;
            border-radius: 12px;
            border: none;
            padding: 0.75rem 1rem;
            font-weight: 600;
            width: 100%;
            transition: all 0.3s;
            box-shadow: 0 4px 6px rgba(0, 86, 179, 0.2);
        }
        .stButton button:hover {
            background-color: #004494;
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0, 86, 179, 0.3);
        }
        h1, h2, h3 {
            color: #0056b3;
        }
        .report-box {
            background: white;
            border-left: 5px solid #0056b3;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.05);
            margin-top: 20px;
        }
        .sidebar-text {
            font-size: 0.9rem;
            color: #546e7a;
        }
    </style>
""", unsafe_allow_html=True)

# --- 3D MODEL COMPONENT (HTML/JS) ---
# This contains the updated articulated geometry from your latest index.html
# Note: Since we cannot easily send clicks from the iframe back to Python without complex hacks,
# this component serves as a high-fidelity Visual Reference.
three_js_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <style>
        body { margin: 0; overflow: hidden; background: radial-gradient(circle at center, #f5f7fa 0%, #c3cfe2 100%); }
        #canvas-container { width: 100%; height: 600px; }
        #overlay {
            position: absolute;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-family: sans-serif;
            font-size: 12px;
            color: #0056b3;
            box-shadow: 0 4px 10px rgba(0,0,0,0.1);
            pointer-events: none;
        }
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
    <div id="canvas-container"></div>
    <div id="overlay">Interactive 3D Reference</div>
    <script>
        let scene, camera, renderer, controls, bodyGroup;
        
        // Materials (Matching your latest artifact)
        const defaultMaterial = new THREE.MeshPhongMaterial({ 
            color: 0x2c3e50, shininess: 60, specular: 0x445566, flatShading: false
        });

        function init() {
            const container = document.getElementById('canvas-container');
            scene = new THREE.Scene();
            scene.fog = new THREE.FogExp2(0xc3cfe2, 0.02);

            camera = new THREE.PerspectiveCamera(45, window.innerWidth / 600, 0.1, 100);
            camera.position.set(0, 12, 32);

            renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
            renderer.setSize(window.innerWidth, 600);
            renderer.toneMapping = THREE.ACESFilmicToneMapping;
            renderer.toneMappingExposure = 1.2;
            container.appendChild(renderer.domElement);

            controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            controls.minDistance = 15;
            controls.maxDistance = 50;
            controls.autoRotate = true;
            controls.autoRotateSpeed = 1.0;

            const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
            scene.add(ambientLight);
            const mainLight = new THREE.DirectionalLight(0xffffff, 1);
            mainLight.position.set(10, 20, 10);
            scene.add(mainLight);
            const fillLight = new THREE.DirectionalLight(0xe0f7fa, 0.6);
            fillLight.position.set(-10, 10, -10);
            scene.add(fillLight);

            buildHuman();
            
            const gridHelper = new THREE.GridHelper(60, 60, 0xbdc3c7, 0xe0e0e0);
            scene.add(gridHelper);

            window.addEventListener('resize', onWindowResize);
            animate();
        }

        function buildHuman() {
            bodyGroup = new THREE.Group();
            
            function createPart(geometry, x, y, z, rx=0, ry=0, rz=0, sx=1, sy=1, sz=1) {
                const mesh = new THREE.Mesh(geometry, defaultMaterial);
                mesh.position.set(x, y, z);
                mesh.rotation.set(rx, ry, rz);
                mesh.scale.set(sx, sy, sz);
                bodyGroup.add(mesh);
            }

            // --- Articulated Geometry (Copied from your latest index.html) ---
            
            // Head & Neck
            createPart(new THREE.SphereGeometry(1.3, 32, 32), 0, 11.8, 0, 0, 0, 0, 1, 1.15, 1.1);
            createPart(new THREE.CylinderGeometry(0.65, 0.8, 1.2, 24), 0, 10.4, 0);

            // Torso
            createPart(new THREE.CylinderGeometry(2.6, 2.2, 2.5, 24), 0, 8.8, 0, 0, 0, 0, 1.2, 1, 0.85); // Chest
            createPart(new THREE.CylinderGeometry(2.2, 2.0, 2.0, 24), 0, 6.6, 0, 0, 0, 0, 1.1, 1, 0.85); // Mid
            createPart(new THREE.CylinderGeometry(2.0, 2.1, 1.8, 24), 0, 4.8, 0, 0, 0, 0, 1.05, 1, 0.85); // Waist
            createPart(new THREE.CylinderGeometry(2.1, 2.2, 2.0, 24), 0, 3.0, 0, 0, 0, 0, 1.1, 1, 0.9); // Hips

            // Arms
            const shoulderGeo = new THREE.SphereGeometry(1.2, 24, 24);
            const bicepGeo = new THREE.CylinderGeometry(0.9, 0.75, 3.2, 20);
            const forearmGeo = new THREE.CylinderGeometry(0.7, 0.5, 3.0, 20);
            
            createPart(shoulderGeo, -3.2, 9.2, 0);
            createPart(shoulderGeo, 3.2, 9.2, 0);
            createPart(bicepGeo, -3.6, 7.3, 0, 0, 0, 0.15);
            createPart(bicepGeo, 3.6, 7.3, 0, 0, 0, -0.15);
            createPart(forearmGeo, -4.2, 3.8, 0, 0, 0, 0.1);
            createPart(forearmGeo, 4.2, 3.8, 0, 0, 0, -0.1);

            // Legs
            const thighGeo = new THREE.CylinderGeometry(1.3, 1.0, 4.5, 24);
            const calfGeo = new THREE.CylinderGeometry(1.0, 0.7, 4.5, 24);
            
            createPart(thighGeo, -1.5, -0.5, 0, 0, 0, -0.05);
            createPart(thighGeo, 1.5, -0.5, 0, 0, 0, 0.05);
            createPart(calfGeo, -1.6, -5.3, 0, 0, 0, -0.02);
            createPart(calfGeo, 1.6, -5.3, 0, 0, 0, 0.02);

            scene.add(bodyGroup);
        }

        function onWindowResize() {
            camera.aspect = window.innerWidth / 600;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, 600);
        }

        function animate() {
            requestAnimationFrame(animate);
            controls.update();
            renderer.render(scene, camera);
        }

        init();
    </script>
</body>
</html>
"""

# --- SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.header("⚙️ Configuration")
    st.markdown("Enter your Gemini API Key for AI-powered diagnosis. If left blank, a simulation mode will be used.")
    api_key = st.text_input("Gemini API Key", type="password", placeholder="AIzaSy...")
    st.info("Get your key at aistudio.google.com")
    
    st.markdown("---")
    st.markdown("### 📝 Current Session Data")
    # Debug view of session state to show persistence
    has_data = False
    for part, symps in st.session_state.user_selections.items():
        if symps:
            has_data = True
            st.markdown(f"**{part}:** {', '.join(symps)}")
    
    if not has_data:
        st.caption("No symptoms logged yet.")
    else:
        if st.button("Clear All Data"):
            for k in st.session_state.user_selections:
                st.session_state.user_selections[k] = []
            st.rerun()

# --- MAIN LAYOUT ---
st.title("BioScan 3D 🧬")
st.subheader("Multi-Region Symptom Analyzer")

col1, col2 = st.columns([1.2, 1])

with col1:
    # Render the 3D Model
    components.html(three_js_html, height=600)

with col2:
    st.markdown("### 🩺 Symptom Logger")
    st.markdown("Use the controls below to log symptoms for specific body regions. **Data is saved automatically as you switch regions.**")

    # 1. Body Part Selector
    body_options = list(st.session_state.user_selections.keys())
    selected_part = st.selectbox("Select Region to Inspect:", body_options)

    # 2. Symptom Data Definition
    symptoms_db = {
        'Head': ['Persistent Headache', 'Dizziness', 'Blurred Vision', 'Sinus Pressure', 'Neck Stiffness', 'Sore Throat'],
        'Chest': ['Chest Pain', 'Shortness of Breath', 'Heart Palpitations', 'Coughing', 'Wheezing', 'Tightness'],
        'Abdomen': ['Nausea', 'Stomach Ache', 'Bloating', 'Indigestion', 'Loss of Appetite', 'Lower Back Pain'],
        'Arm': ['Shoulder Pain', 'Numbness in Fingers', 'Elbow Stiffness', 'Weakness', 'Tremors', 'Rash'],
        'Leg': ['Knee Pain', 'Swollen Ankles', 'Varicose Veins', 'Muscle Cramps', 'Sciatica', 'Numbness']
    }

    # 3. Multiselect (Bound to Session State)
    # This retrieves the saved list for the 'selected_part' and uses it as the default
    current_symptoms = st.session_state.user_selections[selected_part]
    
    new_symptoms = st.multiselect(
        f"Symptoms observed in {selected_part}:",
        options=symptoms_db[selected_part],
        default=current_symptoms,
        key=f"multi_{selected_part}" # Unique key prevents widget conflicts
    )

    # 4. Update Session State immediately
    st.session_state.user_selections[selected_part] = new_symptoms

    st.markdown("---")

    # 5. Analysis Trigger
    if st.button("Analyze Combined Symptoms"):
        # Aggregate all symptoms
        all_symptoms = []
        regions_affected = []
        
        for part, symps in st.session_state.user_selections.items():
            if symps:
                regions_affected.append(part)
                for s in symps:
                    all_symptoms.append(f"{s} ({part})")
        
        if not all_symptoms:
            st.warning("⚠️ Please select at least one symptom from any region before analyzing.")
        else:
            with st.spinner("Processing multi-region data..."):
                st.markdown('<div class="report-box">', unsafe_allow_html=True)
                st.markdown("### 📋 Diagnostic Report")
                
                # Check for API Key
                if api_key:
                    try:
                        genai.configure(api_key=api_key)
                        model = genai.GenerativeModel('gemini-2.0-flash')
                        
                        prompt = f"""
                        You are a medical diagnostic assistant.
                        The patient reports symptoms in multiple body regions:
                        {', '.join(all_symptoms)}
                        
                        Please provide:
                        1. A summary of how these regions might be connected.
                        2. Potential conditions that link these specific symptoms (e.g., systemic issues vs localized).
                        3. Recommended immediate actions.
                        
                        Disclaimer: State clearly you are an AI.
                        """
                        response = model.generate_content(prompt)
                        st.markdown(response.text)
                    except Exception as e:
                        st.error(f"AI Error: {e}")
                else:
                    # Mock Analysis (Matching HTML logic)
                    st.markdown(f"""
                    **System Analysis:**
                    The system has detected **{len(all_symptoms)}** distinct symptoms across **{len(regions_affected)}** body regions ({', '.join(regions_affected)}).
                    
                    **Potential Correlations:**
                    Patterns suggest a possible systemic correlation between the selected regions. 
                    * *Localized Inflammation:* High probability if symptoms are isolated.
                    * *Systemic Viral/Bacterial Infection:* Moderate probability given multi-region spread.
                    
                    **Recommendation:**
                    Please consult a medical professional for a comprehensive evaluation.
                    
                    *Note: This is a simulation. Enter an API key in the sidebar for real AI analysis.*
                    """)
                
                st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.caption("BioScan 3D Streamlit Edition | Powered by Three.js & Google Gemini")