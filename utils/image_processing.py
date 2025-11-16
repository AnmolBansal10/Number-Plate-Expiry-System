import streamlit as st
from ultralytics import YOLO
from PIL import Image
import numpy as np

# --- YOLOv8 MODEL ---
# For a better out-of-the-box experience, we use a pre-trained license plate model.
# For your custom model, replace this path with 'runs/train/exp/weights/best.pt'
#MODEL_PATH = 'keremberke/yolov8n-license-plate'
# NEW PATH
MODEL_PATH = 'runs/detect/yolo_number_plate_detection/weights/best.pt'
@st.cache_resource
def load_yolo_model():
    """
    Loads the YOLOv8 model.
    This is cached to avoid reloading the model on every run.
    """
    try:
        model = YOLO(MODEL_PATH)
        return model
    except Exception as e:
        st.error(f"Error loading YOLO model: {e}")
        st.error(f"Attempted to load from: {MODEL_PATH}")
        st.info("Please ensure the model is available or check your 'ultralytics' installation.")
        return None

def detect_number_plate(model, image_pil):
    """
    Detects number plates in a PIL image using the YOLO model.
    
    :param model: The loaded YOLO model
    :param image_pil: The input image (PIL format)
    :return: (PIL.Image, PIL.Image) - (cropped_plate_image, annotated_original_image)
    """
    if model is None:
        return None, image_pil
        
    # Perform inference
    results = model.predict(image_pil, conf=0.25)
    
    # Get the first result
    result = results[0]
    
    # Plot the annotated image
    annotated_image_pil = Image.fromarray(result.plot()[:, :, ::-1]) # Convert BGR to RGB

    # Check if any detections were made
    if len(result.boxes) == 0:
        return None, annotated_image_pil

    # Get the bounding box of the highest-confidence detection
    # (Assuming one plate or the most confident one is what we want)
    best_box = result.boxes.cpu().xyxy[0].numpy().astype(int)
    
    # Crop the original image
    try:
        cropped_plate_pil = image_pil.crop(best_box)
        return cropped_plate_pil, annotated_image_pil
    except Exception as e:
        print(f"Error cropping image: {e}")
        return None, annotated_image_pil