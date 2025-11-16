import albumentations as A
import cv2
import os
import glob
import random

# --- CONFIGURATION ---
# --- NEW: Robust Path Configuration ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))

DATASET_DIR = os.path.join(PROJECT_ROOT, 'dataset/yolo_dataset')
IMAGE_DIR = os.path.join(DATASET_DIR, 'images/train')
LABEL_DIR = os.path.join(DATASET_DIR, 'labels/train')
AUG_COUNT = 5 # Number of augmented versions to create per image
# --- END CONFIGURATION ---

# Define the augmentation pipeline
transform = A.Compose([
    A.HorizontalFlip(p=0.5),
    A.RandomBrightnessContrast(p=0.3),
    A.Rotate(limit=10, p=0.5, border_mode=cv2.BORDER_CONSTANT, value=0),
    A.GaussianBlur(blur_limit=(3, 7), p=0.3),
    A.RandomRain(p=0.1),
    A.RandomShadow(p=0.1),
    A.RandomSunFlare(p=0.1, src_radius=150),
], bbox_params=A.BboxParams(format='yolo', label_fields=['class_labels']))

def load_yolo_annotations(label_path):
    bboxes = []
    class_labels = []
    if os.path.exists(label_path):
        with open(label_path, 'r') as f:
            for line in f:
                parts = line.strip().split()
                class_id = int(parts[0])
                bbox = [float(x) for x in parts[1:]]
                bboxes.append(bbox)
                class_labels.append(class_id)
    return bboxes, class_labels

def save_yolo_annotations(label_path, bboxes, class_labels):
    with open(label_path, 'w') as f:
        for bbox, class_id in zip(bboxes, class_labels):
            bbox_str = " ".join(map(str, bbox))
            f.write(f"{class_id} {bbox_str}\n")

def augment_dataset():
    print("Starting dataset augmentation...")
    print(f"Searching for images in: {IMAGE_DIR}")
    
    # The conversion script now saves everything as .jpg
    image_files = glob.glob(os.path.join(IMAGE_DIR, '*.jpg'))
    
    if not image_files:
        print(f"Error: No .jpg images found in {IMAGE_DIR}.")
        print("Please ensure you have run 'python training/convert_voc_to_yolo.py' first, and that it successfully created files.")
        return

    total_images = len(image_files)
    print(f"Found {total_images} images to augment.")

    for i, img_path in enumerate(image_files):
        print(f"Processing image {i+1}/{total_images}: {os.path.basename(img_path)}")
        
        image = cv2.imread(img_path)
        if image is None:
            print(f"  Warning: Could not read image {img_path}. Skipping.")
            continue
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        label_name = os.path.splitext(os.path.basename(img_path))[0] + '.txt'
        label_path = os.path.join(LABEL_DIR, label_name)
        
        bboxes, class_labels = load_yolo_annotations(label_path)
        
        if not bboxes:
            print(f"  Warning: No labels found for {img_path}. Skipping augmentation.")
            continue

        for j in range(AUG_COUNT):
            try:
                augmented = transform(image=image, bboxes=bboxes, class_labels=class_labels)
                
                aug_image = augmented['image']
                aug_bboxes = augmented['bboxes']
                aug_labels = augmented['class_labels']

                new_img_name = f"{os.path.splitext(os.path.basename(img_path))[0]}_aug_{j}.jpg"
                new_label_name = f"{os.path.splitext(os.path.basename(img_path))[0]}_aug_{j}.txt"
                
                new_img_path = os.path.join(IMAGE_DIR, new_img_name)
                new_label_path = os.path.join(LABEL_DIR, new_label_name)

                cv2.imwrite(new_img_path, cv2.cvtColor(aug_image, cv2.COLOR_RGB2BGR))
                save_yolo_annotations(new_label_path, aug_bboxes, aug_labels)

            except Exception as e:
                print(f"  Error during augmentation for {img_path}: {e}")

    print(f"Augmentation complete. Created {total_images * AUG_COUNT} new images.")

if __name__ == "__main__":
    augment_dataset()