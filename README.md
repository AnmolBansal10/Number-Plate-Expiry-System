# AI-Powered Number Plate Expiry Detection System

This project is a fully functional web application that uses AI to detect vehicle number plates, extract the text, and check it against a mock RTO database for registration expiry based on India's 15-year vehicle lifetime rule.

The application is built with **Streamlit**, **YOLOv8** (for object detection), and **EasyOCR** (for text extraction).

## 🌟 Features

* **Number Plate Detection:** Uses a pre-trained **YOLOv8** model to detect number plates from an uploaded image.
* **Custom Trainable:** Includes all scripts and instructions to train your own YOLOv8 model on a custom dataset.
* **OCR Extraction:** Employs **EasyOCR** to read the text from the cropped number plate.
* **Format Validation:** Uses **Regex** to validate the extracted text against common Indian number plate formats (e.g., `MH12AB1234`).
* **Tampering Alert:** Flags non-standard formats as "Possible Tampering."
* **Expiry Checking:** Checks the registration date from a **SQLite** database against the 15-year (and 20-year extended) lifetime rule.
* **RTO Recycling Logic:** Marks expired number plates as "Eligible for Number Plate Recycling" in the database.
* **Email Notifications:** Includes a (dummy) function to send email alerts to vehicle owners for expired registrations.
* **Modern UI:** A clean, professional, and responsive user interface built with **Streamlit**.

## 🚀 How to Run

### 1. Setup

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd number_plate_expiry_system
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install all dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Initialize the Mock Database:**
    You must run this script **one time** to create the `rto_database.db` file and populate it with sample data.
    ```bash
    python mock_db/create_mock_db.py
    ```

### 2. Run the Application

Once the setup is complete, run the Streamlit app:

```bash
streamlit run app.py
```

Open your browser and go to `http://localhost:8501` to use the application.

## 🏋️ How to Train Your Custom YOLO Model

The app is pre-configured to use a generic pre-trained model (`keremberke/yolov8n-license-plate`). For higher accuracy on your specific CCTV cameras or region, you should train your own model.

### 1. Prepare Your Dataset

1.  **Collect Images:** Gather images of number plates (`.jpg`, `.png`).
2.  **Annotate:** Use an annotation tool like **Roboflow** or **LabelImg**.
    * Create bounding boxes around each `number_plate`.
    * Export your annotations in **YOLOv8 format** (`.txt` files).
3.  **Organize Folders:** Arrange your dataset as follows:

    ```
    dataset/
    ├── images/
    │   ├── train/ (e.g., img1.jpg, img2.jpg)
    │   └── val/   (e.g., img3.jpg, img4.jpg)
    ├── labels/
    │   ├── train/ (e.g., img1.txt, img2.txt)
    │   └── val/   (e.g., img3.txt, img4.txt)
    ```

    *The `.txt` files must have the same name as their corresponding image.*

### 2. (Optional) Augment Your Dataset

If your dataset is small, you can expand it using the included augmentation script.

```bash
python training/dataset_augmentation.py
```

### 3. Configure Your Data File

Edit the `training/data.yaml` file to point to your dataset directories.

```yaml
# training/data.yaml
train: ../dataset/images/train  # Update this path
val: ../dataset/images/val    # Update this path
nc: 1
names: ['number_plate']
```

### 4. Run Training

Start the training script:

```bash
python training/train_yolo.py
```

### 5. Use Your New Model

1.  After training, your new model will be saved in:
    `runs/detect/yolo_number_plate_detection/weights/best.pt`

2.  Open `utils/image_processing.py`.

3.  Change the `MODEL_PATH` variable to point to your new model:
    ```python
    # OLD
    # MODEL_PATH = 'keremberke/yolov8n-license-plate'
    
    # NEW
    MODEL_PATH = 'runs/detect/yolo_number_plate_detection/weights/best.pt'
    ```

4.  Relaunch the Streamlit app. It will now use your custom-trained, high-accuracy model!