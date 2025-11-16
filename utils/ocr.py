import easyocr
import streamlit as st
import numpy as np
import re

@st.cache_resource
def init_ocr_reader():
    """
    Initializes the EasyOCR Reader.
    This is cached to avoid reloading the model on every run.
    """
    try:
        reader = easyocr.Reader(['en'], gpu=False) # Set gpu=True if you have a compatible CUDA setup
        return reader
    except Exception as e:
        st.error(f"Failed to initialize EasyOCR: {e}")
        return None

def extract_text_from_image(image_np, reader):
    """
    Extracts text from a given image (numpy array) using EasyOCR.
    
    :param image_np: The cropped number plate image as a numpy array
    :param reader: The initialized EasyOCR reader instance
    :return: Cleaned, consolidated text string
    """
    if reader is None or image_np is None:
        return ""
        
    try:
        # readtext returns a list of (bbox, text, prob)
        results = reader.readtext(image_np)
        
        if not results:
            return ""
            
        # Consolidate text. Sometimes a plate is read in multiple parts.
        # We'll sort them by their horizontal position (x-coordinate of the bbox)
        # Bbox format: [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
        
        # Sort results by the x-coordinate of the top-left corner
        results.sort(key=lambda r: r[0][0][0])
        
        raw_text = "".join([res[1] for res in results])
        
        # Basic cleaning: remove spaces and special characters
        cleaned_text = re.sub(r'[^A-Z0-9]', '', raw_text).upper()
        
        return cleaned_text
        
    except Exception as e:
        print(f"Error during OCR extraction: {e}")
        return ""