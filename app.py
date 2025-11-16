import streamlit as st
from PIL import Image
import numpy as np
import pandas as pd
import os
from datetime import datetime

# Import all utility functions
from utils.image_processing import load_yolo_model, detect_number_plate
from utils.ocr import init_ocr_reader, extract_text_from_image
from utils.validation import validate_plate_format, check_registration_expiry, get_recycling_status
from utils.db_manager import create_connection, fetch_vehicle_info, update_vehicle_status
from utils.notifications import send_email_notification

# --- Page Configuration ---
st.set_page_config(
    page_title="RTO Expiry Detection System",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS ---
def load_css(file_name):
    """Function to load a local CSS file."""
    if os.path.exists(file_name):
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    else:
        st.warning(f"CSS file not found: {file_name}")

load_css("style.css")

# --- Helper Functions for UI ---
def show_alert(message, alert_type):
    """Displays a custom styled alert box."""
    st.markdown(f'<div class="alert alert-{alert_type}" role="alert">{message}</div>', unsafe_allow_html=True)

def show_owner_details(info):
    """Displays owner details in a structured way."""
    st.subheader("📋 Owner & Vehicle Details")
    data = {
        "Owner Name": [info['owner_name']],
        "Registered Email": [info['email']],
        "Registration Date": [info['registration_date']],
        "Current DB Status": [info['status']],
        "RTO Notes": [info['notes'] or "N/A"]
    }
    df = pd.DataFrame(data).T
    df.columns = ["Details"]
    st.table(df)

# --- Load Models (Cached) ---
# This is crucial for performance. Models are loaded only once.
with st.spinner("Loading AI models, please wait..."):
    yolo_model = load_yolo_model()
    ocr_reader = init_ocr_reader()

if yolo_model is None or ocr_reader is None:
    st.error("Fatal Error: Could not load one or more AI models. The application cannot continue.")
    st.stop()

# --- Session State Initialization ---
# This holds data across reruns
if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False
if 'vehicle_info' not in st.session_state:
    st.session_state.vehicle_info = None
if 'clean_plate' not in st.session_state:
    st.session_state.clean_plate = ""
if 'expiry_status' not in st.session_state:
    st.session_state.expiry_status = ""


# --- Sidebar UI ---
st.sidebar.title("🚗 RTO Expiry Detection")
st.sidebar.write("Upload an image of a vehicle to check its registration status.")

uploaded_file = st.sidebar.file_uploader(
    "Choose a vehicle image...", 
    type=["jpg", "jpeg", "png"]
)

st.sidebar.header("About")
st.sidebar.info(
    "This AI system uses YOLOv8 for number plate detection, "
    "EasyOCR for text extraction, and a mock RTO database "
    "to check for registration expiry (15-year rule)."
)

# --- Main Application Area ---
st.title("AI-Powered CCTV-Based Number Plate Expiry Detection System")
st.markdown("---")

if uploaded_file is None:
    st.info("Please upload an image using the sidebar to begin processing.")
    
    # Reset session state if new/no file
    st.session_state.processing_complete = False
    st.session_state.vehicle_info = None
    st.session_state.clean_plate = ""
    st.session_state.expiry_status = ""

if uploaded_file is not None:
    # --- 1. Image Processing & Detection ---
    with st.spinner("Analyzing image... Detecting number plate..."):
        image_pil = Image.open(uploaded_file).convert("RGB")
        
        # We need two columns for the main layout
        col1, col2 = st.columns(2)
        
        cropped_plate_img, annotated_img = detect_number_plate(yolo_model, image_pil)
        
        col1.image(annotated_img, caption="1. YOLOv8 Number Plate Detection", use_column_width=True)
        
        if cropped_plate_img is None:
            col1.error("No number plate was detected in the uploaded image. Please try another image.")
            st.stop() # Stop execution if no plate is found
            
        col1.image(cropped_plate_img, caption="2. Cropped Plate Region", use_column_width=True)

    # --- 2. OCR & Validation ---
    with st.spinner("Extracting text from plate..."):
        # Convert PIL image to numpy array for OCR
        cropped_plate_np = np.array(cropped_plate_img)
        raw_text = extract_text_from_image(cropped_plate_np, ocr_reader)
        
        # Display extracted text in an editable box (for manual correction)
        st.session_state.edited_text = col2.text_input(
            "3. Extracted Text (Edit if needed)", 
            value=raw_text,
            help="Correct any OCR errors here before checking."
        )

    # --- 3. Check Button ---
    if col2.button("✅ Check Number Plate", use_container_width=True):
        st.session_state.processing_complete = False # Reset on new check
        
        if not st.session_state.edited_text:
            col2.warning("Extracted text is empty. Cannot check.")
            st.stop()
            
        with st.spinner("Validating format and checking RTO database..."):
            
            # --- 4. Format Validation ---
            is_valid_format, clean_plate = validate_plate_format(st.session_state.edited_text)
            st.session_state.clean_plate = clean_plate
            
            if not is_valid_format:
                show_alert(
                    f"**Invalid Number Plate Format!**<br>"
                    f"Detected: '{st.session_state.edited_text}'.<br>"
                    f"Cleaned: '{clean_plate}'.<br>"
                    "This does not match standard Indian formats. **Possible Tampering Detected.**",
                    "danger"
                )
                st.session_state.processing_complete = False
                st.stop()
            else:
                show_alert(f"**Valid Format Detected:** {clean_plate}", "success")

            # --- 5. Database Lookup & Expiry Check ---
            conn = create_connection()
            if conn is None:
                show_alert("Database connection failed. Please check logs.", "danger")
                st.stop()

            vehicle_info = fetch_vehicle_info(conn, clean_plate)
            st.session_state.vehicle_info = vehicle_info # Save to state
            conn.close()

            if vehicle_info is None:
                show_alert(f"**Not Found:** The number plate **{clean_plate}** was not found in the RTO database.", "warning")
                st.session_state.processing_complete = False
                st.stop()
            
            # --- 6. Display Results ---
            st.session_state.processing_complete = True
            expiry_status, time_left_msg = check_registration_expiry(vehicle_info['registration_date'])
            st.session_state.expiry_status = expiry_status
            
            # Show owner details
            show_owner_details(vehicle_info)
            
            # Show expiry status
            st.subheader("🚦 Registration Expiry Status")
            if "Valid" in expiry_status:
                show_alert(f"**Status: {expiry_status}**<br>{time_left_msg}", "success")
            elif "Soon" in expiry_status:
                show_alert(f"**Status: {expiry_status}**<br>{time_left_msg}", "warning")
            elif "Expired" in expiry_status:
                show_alert(
                    f"**Status: {expiry_status}**<br>{time_left_msg}<br>"
                    "**Action Required: Notify RTO Immediately.**",
                    "danger"
                )
                
                # --- 7. RTO Recycling Logic ---
                recycling_note = get_recycling_status(expiry_status)
                st.info(f"**RTO Note:** {recycling_note}")

# --- 8. Action Buttons (Displayed only after a successful check) ---
if st.session_state.processing_complete and st.session_state.vehicle_info:
    
    st.markdown("---")
    st.subheader("Actions")
    
    # Check if vehicle is expired to enable buttons
    is_expired = "Expired" in st.session_state.expiry_status
    
    btn_col1, btn_col2 = st.columns(2)
    
    # --- Notification Button ---
    with btn_col1:
        if st.button("📧 Send Expiry Notification to Owner", disabled=not is_expired, use_container_width=True):
            with st.spinner("Sending notification..."):
                success = send_email_notification(
                    owner_email=st.session_state.vehicle_info['email'],
                    plate_number=st.session_state.clean_plate,
                    expiry_status=st.session_state.expiry_status,
                    owner_name=st.session_state.vehicle_info['owner_name']
                )
                if success:
                    st.toast(f"✅ Notification for {st.session_state.clean_plate} sent!", icon="📧")
                else:
                    st.toast("🔥 Failed to send notification.", icon="🔥")

    # --- RTO DB Update Button ---
    with btn_col2:
        if st.button("💾 Save to RTO DB (Mark for Recycling)", disabled=not is_expired, use_container_width=True):
            with st.spinner("Updating RTO database..."):
                conn = create_connection()
                if conn:
                    recycling_note = get_recycling_status(st.session_state.expiry_status)
                    success = update_vehicle_status(
                        conn,
                        st.session_state.clean_plate,
                        "Expired",
                        recycling_note
                    )
                    conn.close()
                    
                    if success:
                        st.toast("✅ RTO database updated successfully!", icon="💾")
                        st.success("Database updated. Refreshing details...")
                        # Clear state to force a re-check or new upload
                        st.session_state.processing_complete = False 
                        st.session_state.vehicle_info = None
                        st.experimental_rerun()
                    else:
                        st.toast("🔥 Failed to update database.", icon="🔥")
                else:
                    st.error("Database connection failed.")