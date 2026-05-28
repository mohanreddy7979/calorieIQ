import os
import numpy as np
import cv2
import shutil

# Ensure directories exist
os.makedirs("dataset/train", exist_ok=True)
os.makedirs("dataset/val", exist_ok=True)
os.makedirs("models", exist_ok=True)

# Dynamically extract classes from subdirectories of dataset/train/ if they exist
dataset_train_dir = "dataset/train"
if os.path.exists(dataset_train_dir):
    subdirs = sorted([d for d in os.listdir(dataset_train_dir) if os.path.isdir(os.path.join(dataset_train_dir, d))])
    if subdirs:
        FOOD_CLASSES = subdirs
    else:
        FOOD_CLASSES = ["dosa", "idli", "biryani", "chapati", "poha", "upma", "paneer curry", "rice", "dal"]
else:
    FOOD_CLASSES = ["dosa", "idli", "biryani", "chapati", "poha", "upma", "paneer curry", "rice", "dal"]

def generate_synthetic_images(base_dir, num_samples_per_class=10):
    """Generates synthetic images for training testing."""
    print(f"Generating synthetic food dataset in '{base_dir}'...")
    
    # Define simple color profiles for foods to make them slightly distinct
    color_profiles = {
        "dosa": (210, 180, 140),         # Light tan brown
        "idli": (245, 245, 245),         # Off-white
        "biryani": (180, 105, 30),       # Orange-brown rice mix
        "chapati": (222, 184, 135),      # Light golden brown
        "poha": (230, 220, 150),         # Yellowish flakes
        "upma": (240, 230, 200),         # Soft beige
        "paneer curry": (200, 80, 50),   # Reddish orange gravy
        "rice": (255, 255, 255),         # Pure white
        "dal": (240, 210, 80)            # Golden yellow
    }
    
    for food in FOOD_CLASSES:
        food_dir = os.path.join(base_dir, food)
        os.makedirs(food_dir, exist_ok=True)
        
        color = color_profiles.get(food, (128, 128, 128))
        
        for i in range(num_samples_per_class):
            # Create a 224x224 RGB image
            img = np.zeros((224, 224, 3), dtype=np.uint8)
            # Fill with background plate color (light gray)
            cv2.circle(img, (112, 112), 100, (230, 230, 230), -1)
            
            # Add specific shapes or noise to represent food
            if food == "idli":
                # White circles
                cv2.circle(img, (80, 112), 30, color, -1)
                cv2.circle(img, (140, 112), 30, color, -1)
            elif food == "dosa":
                # Brown rolled tube
                cv2.rectangle(img, (40, 90), (184, 130), color, -1)
            elif food == "chapati":
                # Large round flatbread
                cv2.circle(img, (112, 112), 70, color, -1)
            elif food == "biryani":
                # Textured rice grains (noise)
                img[40:180, 40:180] = color
                noise = np.random.randint(0, 50, (140, 140, 3), dtype=np.uint8)
                img[40:180, 40:180] = cv2.addWeighted(img[40:180, 40:180], 0.7, noise, 0.3, 0)
            elif food == "dal":
                # Bowl of yellow liquid
                cv2.circle(img, (112, 112), 65, (100, 100, 100), 5) # bowl border
                cv2.circle(img, (112, 112), 60, color, -1) # dal liquid
            else:
                # General representation: a blob of food in the center
                cv2.circle(img, (112, 112), 55, color, -1)
                # Add some random texture
                noise = np.random.randint(0, 40, (110, 110, 3), dtype=np.uint8)
                img[57:167, 57:167] = cv2.add(img[57:167, 57:167], noise)
            
            # Save the synthetic image
            filename = f"syn_{food}_{i}.jpg"
            filepath = os.path.join(food_dir, filename)
            cv2.imwrite(filepath, img)

def setup_yolo_config():
    """Generates the dataset.yaml file required for custom YOLOv8 training."""
    print("Creating dataset.yaml configuration for custom YOLOv8 training...")
    
    yaml_content = f"""# YOLOv8 custom food detection dataset configuration
path: {os.path.abspath('dataset')} # dataset root dir
train: train # train images (relative to path)
val: val # val images (relative to path)

# Classes
names:
"""
    for idx, food in enumerate(FOOD_CLASSES):
        yaml_content += f"  {idx}: {food}\n"
        
    with open("dataset/dataset.yaml", "w") as f:
        f.write(yaml_content)
    print("dataset.yaml created at dataset/dataset.yaml")

def train_cnn_model():
    """Compiles and trains the Transfer Learning CNN model using MobileNetV2."""
    print("Setting up TensorFlow/Keras CNN Classification model...")
    try:
        import tensorflow as tf
        from tensorflow.keras import layers, models
        from tensorflow.keras.preprocessing.image import ImageDataGenerator
        from tensorflow.keras.applications import MobileNetV2
    except ImportError:
        print("TensorFlow is not installed. Skipping model training. Please install requirements.txt first.")
        return False

    num_classes = len(FOOD_CLASSES)
    
    # 1. Build Model (MobileNetV2 Transfer Learning with fallback if offline)
    print("Building MobileNetV2 model...")
    try:
        # Try importing weights from ImageNet (requires internet connection)
        base_model = MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights='imagenet')
        print("Loaded MobileNetV2 base with ImageNet weights.")
    except Exception as e:
        print(f"Unable to load ImageNet weights ({e}). Initializing MobileNetV2 without weights...")
        base_model = MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights=None)

    base_model.trainable = True
    # Freeze all layers except the last 30 layers for fine-tuning
    fine_tune_at = len(base_model.layers) - 30
    for layer in base_model.layers[:fine_tune_at]:
        layer.trainable = False
        
    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.2),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    # Check GPU availability and print info
    gpus = tf.config.list_physical_devices('GPU')
    if gpus:
        print(f"CUDA GPU detected: {gpus}. Training with GPU acceleration.")
    else:
        print("No GPU detected. Training on CPU.")
        
    # Use standard Adam optimizer with a lower learning rate for proper fine-tuning
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    model.summary()
    
    # 2. Data Generators (increase batch size to 32 for proper stable training)
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.1,
        height_shift_range=0.1,
        shear_range=0.1,
        zoom_range=0.1,
        horizontal_flip=True,
        fill_mode='nearest'
    )
    
    val_datagen = ImageDataGenerator(rescale=1./255)
    
    train_generator = train_datagen.flow_from_directory(
        'dataset/train',
        target_size=(224, 224),
        batch_size=32,
        class_mode='categorical'
    )
    
    val_generator = val_datagen.flow_from_directory(
        'dataset/val',
        target_size=(224, 224),
        batch_size=32,
        class_mode='categorical'
    )
    
    # 3. Train with checkpoint callback to save model weights after each epoch
    from tensorflow.keras.callbacks import ModelCheckpoint
    
    model_save_path = "models/food_classifier.h5"
    checkpoint_callback = ModelCheckpoint(
        filepath=model_save_path,
        save_best_only=False,
        verbose=1
    )
    
    print("Starting proper fine-tuning (epochs=10, batch_size=32)...")
    model.fit(
        train_generator,
        epochs=10,
        validation_data=val_generator,
        callbacks=[checkpoint_callback]
    )
    
    # 4. Save model
    model.save(model_save_path)
    print(f"Model successfully saved to {model_save_path}")
    return True

def setup_yolo_training_script():
    """Creates a sample yolo training script template for users to run if they want."""
    yolo_script = """# YOLOv8 Training Script
# To train custom YOLOv8 on your dataset, run this script.
# Make sure you have annotated images in dataset/train/images (labels in dataset/train/labels)

from ultralytics import YOLO

def main():
    # Load a pretrained model (YOLOv8 Nano is lightweight and fast)
    model = YOLO("yolov8n.pt")

    # Train the model using our dataset.yaml
    print("Starting YOLOv8 training...")
    results = model.train(
        data="dataset/dataset.yaml", 
        epochs=50, 
        imgsz=640, 
        batch=8, 
        device="cpu" # Change to 0 if CUDA GPU is available
    )
    
    # Export the trained model to ONNX format
    model.export(format="onnx")
    print("YOLOv8 training complete. Model weights saved in runs/detect/train/weights/best.pt")

if __name__ == "__main__":
    main()
"""
    with open("train_yolo.py", "w") as f:
        f.write(yolo_script)
    print("YOLOv8 custom training script template saved to train_yolo.py")

if __name__ == "__main__":
    # Check if user has uploaded a custom dataset (at least one subdirectory with images)
    has_custom_dataset = False
    if os.path.exists("dataset/train"):
        subdirs = [d for d in os.listdir("dataset/train") if os.path.isdir(os.path.join("dataset/train", d))]
        for d in subdirs:
            files = [f for f in os.listdir(os.path.join("dataset/train", d)) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
            if len(files) > 0:
                has_custom_dataset = True
                break
                
    if not has_custom_dataset:
        print("No custom dataset images detected. Generating synthetic images...")
        generate_synthetic_images("dataset/train", num_samples_per_class=12)
        generate_synthetic_images("dataset/val", num_samples_per_class=4)
    else:
        print("Custom dataset detected. Skipping synthetic image generation.")
        
    # Re-evaluate class names list after check
    if os.path.exists("dataset/train"):
        subdirs = sorted([d for d in os.listdir("dataset/train") if os.path.isdir(os.path.join("dataset/train", d))])
        if subdirs:
            FOOD_CLASSES = subdirs
            
    # Set up YOLO config
    setup_yolo_config()
    setup_yolo_training_script()
    
    # Train classification model
    train_cnn_model()
