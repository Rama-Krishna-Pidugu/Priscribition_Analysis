import streamlit as st
import pandas as pd
from PIL import Image
import io

# Import our custom modules
from xray_model import XRayAnalyzer
from prescription_ocr import PrescriptionAnalyzer

# -------------
# PAGE CONFIG
# -------------
st.set_page_config(
    page_title="Medical Prescription AI Validator",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------
# CACHE MODELS
# -------------
# We only want to load the deep learning models ONCE into memory.
# Streamlit will cache them for subsequent reruns.
@st.cache_resource
def load_models():
    # It might take a moment to download timm weights depending on the cache
    xray_model = XRayAnalyzer(model_path='best_model_v2.pth')
    
    # Needs CUDA if available
    ocr_model = PrescriptionAnalyzer(db_path='database/drug_usage.csv', gpu=True) 
    return xray_model, ocr_model

with st.spinner('Loading AI Models & The Medical Database... This may take a minute ⏳'):
    xray_analyzer, ocr_analyzer = load_models()

# -------------
# FRONTEND UI
# -------------
st.title("⚕️ Medical Prescription & X-Ray AI Validator")
st.markdown("Upload a patient's **Chest X-Ray** alongside their **Prescriptions**. The AI will diagnose the X-Ray, read the doctors handwriting, and ensure the prescribed drugs are recommended for that condition.")

# Create Two Columns Layout
col1, col2 = st.columns(2)

with col1:
    st.header("1. Upload Chest X-Ray")
    st.info("Supported formats: JPG, PNG, JPEG")
    xray_file = st.file_uploader("Select an X-Ray Image", type=['jpg', 'jpeg', 'png'], key="xray")
    
    if xray_file:
        st.image(xray_file, caption="Uploaded X-Ray", use_container_width=True)

with col2:
    st.header("2. Upload Prescriptions")
    st.info("You can upload ONE or MULTIPLE prescription document images.")
    prescription_files = st.file_uploader("Select Prescription Images", type=['jpg', 'jpeg', 'png'], accept_multiple_files=True, key="prescriptions")
    
    if prescription_files:
        st.success(f"{len(prescription_files)} Prescriptions Uploaded ✅")
        for p_file in prescription_files:
            # Show a smaller thumbnail for prescriptions
            st.image(p_file, caption=p_file.name, width=150)


# -------------
# ANALYSIS LOGIC
# -------------
st.divider()

if st.button("🚀 Run AI Pipeline Analysis", type="primary"):
    
    if not xray_file:
        st.error("⚠️ Please upload an X-Ray image first.")
    elif not prescription_files:
        st.error("⚠️ Please upload at least one Prescription image.")
    else:
        st.markdown("### Analysis Results")
        
        # Step 1: Diagnose X-Ray
        with st.status("Analyzing Chest X-Ray...") as status:
            diagnosis, score = xray_analyzer.analyze_image(xray_file)
            status.update(label=f"X-Ray Analyzed! Result: **{diagnosis}** (Confidence: {score*100:.2f}%)", state="complete", expanded=True)
        
        # Display Diagnosis prominently
        if diagnosis == 'Pneumonia':
            st.error(f"🚨 **Diagnosis Detected:** {diagnosis} ({score*100:.1f}% Confidence)")
        else:
            st.success(f"✅ **Diagnosis Detected:** {diagnosis} ({score*100:.1f}% Confidence)")
            
        # Step 2 & 3: Read Prescriptions and Map Logic
        with st.status("Reading Prescriptions with EasyOCR and Querying DrugBank...") as status:
            mapped_results, raw_ocr = ocr_analyzer.analyze_prescription(prescription_files, diagnosed_condition=diagnosis)
            status.update(label=f"OCR and Knowledge Graph Mapping Complete!", state="complete", expanded=False)
            
            with st.expander("View Raw OCR Text Data"):
                st.write(raw_ocr)

        # Step 4: Display the Match Verification
        st.subheader("💊 Prescribed Drugs vs Diagnosis Verification")
        
        if not mapped_results:
            st.warning("⚠️ Could not clearly extract or identify any valid drug names from the prescriptions that map to our current database.")
        else:
            # We display a nice UI table with matched results
            for result in mapped_results:
                drug = result['drug_name'].upper()
                is_valid = result['is_recommended']
                snippet = result['indication_snippet'].capitalize()
                
                if is_valid:
                    st.success(f"**{drug}** — ✅ **RECOMMENDED** for {diagnosis}")
                    st.caption(f"*DrugBank Indication:* {snippet}")
                else:
                    if diagnosis == 'Normal':
                        st.info(f"**{drug}** — ℹ️ Patient has no detected illness, but was prescribed this.")
                        st.caption(f"*DrugBank Indication:* {snippet}")
                    else:
                        st.warning(f"**{drug}** — ⚠️ **NOT EXPLICITLY RECOMMENDED** for {diagnosis} (Based on drug class)")
                        st.caption(f"*DrugBank Indication:* {snippet}")
                        
        st.balloons()
