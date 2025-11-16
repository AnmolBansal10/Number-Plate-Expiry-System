from ultralytics import YOLO
import os

# --- NEW: Robust Path Configuration ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Path to your data configuration file
data_config_path = os.path.join(SCRIPT_DIR, 'data.yaml')
# --- END CONFIGURATION ---

def train_model():
    """
    Trains a YOLOv8 model on the custom number plate dataset.
    """
    print("Initializing YOLOv8 model for training...")
    
    # Load a pre-trained model (e.g., yolov8n.pt) to fine-tune from.
    model = YOLO('yolov8n.pt') 
    
    print(f"Starting training with data from: {data_config_path}")
    if not os.path.exists(data_config_path):
        print(f"Error: data.yaml not found at {data_config_path}")
        print("Please ensure 'data.yaml' is in the same directory as this script.")
        return

    try:
        results = model.train(
            data=data_config_path,
            epochs=100,
            imgsz=640,
            batch=16,
            name='yolo_number_plate_detection'
        )
        
        print("Training complete.")
        print("Validation results:", results.metrics.box.map50)
        
        print(f"\nBest model saved to 'runs/detect/yolo_number_plate_detection/weights/best.pt'")
        print("To use this model, update 'MODEL_PATH' in 'utils/image_processing.py'")

    except Exception as e:
        print(f"An error occurred during training: {e}")
        print("Please check your 'data.yaml' file paths and dataset integrity.")

if __name__ == "__main__":
    train_model()