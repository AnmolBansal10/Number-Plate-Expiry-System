import os
import glob
import xml.etree.ElementTree as ET
import random
import shutil
from PIL import Image

# --- CONFIGURATION ---

# IMPORTANT: Check your .xml files for the <name> tag.
# If your class name is different (e.g., 'license_plate'), change it here.
CLASSES = ['number_plate']

# --- NEW: Robust Path Configuration ---
# Gets the directory where this script is located
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Gets the project root directory (one level up from 'training')
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))

print(f"Project root (auto-detected): {PROJECT_ROOT}")

# Paths to your *current* dataset folders (based on your screenshots)
DATASET_SOURCES = [
    {
        "images": os.path.join(PROJECT_ROOT, "dataset/Indian_Number_Plates/Sample_Images"),
        "annotations": os.path.join(PROJECT_ROOT, "dataset/Annotations/Annotations")
    },
    {
        "images": os.path.join(PROJECT_ROOT, "dataset/number_plate_images_ocr/number_plate_images_ocr"),
        "annotations": os.path.join(PROJECT_ROOT, "dataset/number_plate_annos_ocr/number_plate_annos_ocr")
    }
]

# Path to the *new* YOLO dataset we will create
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "dataset/yolo_dataset")

# Percentage of data to use for validation
VAL_SPLIT_RATIO = 0.2
# --- END CONFIGURATION ---

def convert_voc_to_yolo(xml_file, img_width, img_height):
    """
    Converts a single Pascal VOC XML file to a YOLO format string.
    """
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        yolo_annotations = []

        for obj in root.findall('object'):
            class_name = obj.find('name').text
            if class_name not in CLASSES:
                print(f"  Warning: Skipping unknown class '{class_name}' in {xml_file}")
                continue
            
            class_index = CLASSES.index(class_name)

            # Extract bounding box
            bndbox = obj.find('bndbox')
            xmin = float(bndbox.find('xmin').text)
            ymin = float(bndbox.find('ymin').text)
            xmax = float(bndbox.find('xmax').text)
            ymax = float(bndbox.find('ymax').text)

            # YOLO format calculations
            dw = 1.0 / img_width
            dh = 1.0 / img_height
            x_center = (xmin + xmax) / 2.0
            y_center = (ymin + ymax) / 2.0
            w = xmax - xmin
            h = ymax - ymin

            x_center_norm = x_center * dw
            y_center_norm = y_center * dh
            w_norm = w * dw
            h_norm = h * dh
            
            # Clamp values to be between 0 and 1
            x_center_norm = max(0, min(1, x_center_norm))
            y_center_norm = max(0, min(1, y_center_norm))
            w_norm = max(0, min(1, w_norm))
            h_norm = max(0, min(1, h_norm))

            yolo_annotations.append(f"{class_index} {x_center_norm} {y_center_norm} {w_norm} {h_norm}")
        
        return "\n".join(yolo_annotations)
        
    except Exception as e:
        print(f"  Error parsing {xml_file}: {e}")
        return None

def process_dataset():
    """
    Finds all datasets, converts them, and splits into train/val.
    """
    
    # 1. Create output directories
    train_img_dir = os.path.join(OUTPUT_DIR, 'images', 'train')
    train_lbl_dir = os.path.join(OUTPUT_DIR, 'labels', 'train')
    val_img_dir = os.path.join(OUTPUT_DIR, 'images', 'val')
    val_lbl_dir = os.path.join(OUTPUT_DIR, 'labels', 'val')

    os.makedirs(train_img_dir, exist_ok=True)
    os.makedirs(train_lbl_dir, exist_ok=True)
    os.makedirs(val_img_dir, exist_ok=True)
    os.makedirs(val_lbl_dir, exist_ok=True)

    # 2. Collect all image/annotation pairs
    all_files = []
    for source in DATASET_SOURCES:
        anno_dir = source['annotations']
        img_dir = source['images']
        
        print(f"--- Processing source: {anno_dir} ---")
        if not os.path.exists(anno_dir):
            print(f"  Warning: Annotation directory not found. Skipping.")
            continue
        if not os.path.exists(img_dir):
            print(f"  Warning: Image directory not found. Skipping.")
            continue
            
        # Find all .xml files
        xml_files = glob.glob(os.path.join(anno_dir, '*.xml'))
        print(f"Found {len(xml_files)} annotation files.")
        
        for xml_file in xml_files:
            base_filename = os.path.splitext(os.path.basename(xml_file))[0]
            
            # Find the corresponding image file (try .jpg, .png, .jpeg)
            img_path = None
            extensions = ['.jpg', '.png', '.jpeg']
            for ext in extensions:
                potential_path = os.path.join(img_dir, base_filename + ext)
                if os.path.exists(potential_path):
                    img_path = potential_path
                    break
            
            if img_path:
                all_files.append((img_path, xml_file, base_filename))
            else:
                print(f"  Warning: No matching image found for {xml_file}")

    print(f"\nFound a total of {len(all_files)} matching image/annotation pairs.")
    if not all_files:
        print("Error: No files found. Please check your paths in the DATASET_SOURCES config.")
        return

    # 3. Shuffle and split
    random.shuffle(all_files)
    split_index = int(len(all_files) * (1 - VAL_SPLIT_RATIO))
    train_files = all_files[:split_index]
    val_files = all_files[split_index:]

    print(f"Splitting into {len(train_files)} training and {len(val_files)} validation files.")

    # 4. Process and save files
    total_processed = 0
    for file_list, (img_dest, lbl_dest) in [(train_files, (train_img_dir, train_lbl_dir)), 
                                            (val_files, (val_img_dir, val_lbl_dir))]:
        
        for img_path, xml_file, base_filename in file_list:
            try:
                # Get image dimensions
                with Image.open(img_path) as img:
                    img_width, img_height = img.size
                
                # Convert annotation
                yolo_data = convert_voc_to_yolo(xml_file, img_width, img_height)
                
                if yolo_data is not None and yolo_data.strip():
                    # Define destination paths
                    # Save all images as .jpg for consistency
                    new_img_name = base_filename + '.jpg'
                    new_lbl_name = base_filename + '.txt'
                    
                    new_img_path = os.path.join(img_dest, new_img_name)
                    new_lbl_path = os.path.join(lbl_dest, new_lbl_name)

                    # Save new label file
                    with open(new_lbl_path, 'w') as f:
                        f.write(yolo_data)
                    
                    # Open, convert to RGB (to handle PNGs), and save as JPG
                    with Image.open(img_path) as img:
                        img.convert('RGB').save(new_img_path, 'JPEG')
                        
                    total_processed += 1
                else:
                    print(f"  Warning: No valid objects found in {xml_file}. Skipping.")
            
            except Exception as e:
                print(f"  Error processing {img_path}: {e}")

    print(f"\n--- Conversion Complete ---")
    print(f"Successfully processed and saved {total_processed} files to:")
    print(f"- {OUTPUT_DIR}")

if __name__ == "__main__":
    process_dataset()