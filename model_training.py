# model_training.py - Corrected version
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import EfficientNetB0, MobileNetV2
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
import matplotlib.pyplot as plt
import numpy as np
import os

class DiseaseDetectionModel:
    def __init__(self, img_size=224, num_classes=15):
        self.img_size = img_size
        self.num_classes = num_classes
        self.model = None
        
    def build_model(self, use_transfer_learning=True):
        """Build CNN model with or without transfer learning"""
        if use_transfer_learning:
            # Using transfer learning with EfficientNetB0
            base_model = EfficientNetB0(
                weights='imagenet',
                include_top=False,
                input_shape=(self.img_size, self.img_size, 3)
            )
            base_model.trainable = False
            
            model = keras.Sequential([
                base_model,
                layers.GlobalAveragePooling2D(),
                layers.Dropout(0.3),
                layers.Dense(256, activation='relu'),
                layers.BatchNormalization(),
                layers.Dropout(0.5),
                layers.Dense(self.num_classes, activation='softmax')
            ])
        else:
            # Custom CNN architecture
            model = models.Sequential([
                layers.Conv2D(32, (3, 3), activation='relu', input_shape=(self.img_size, self.img_size, 3)),
                layers.MaxPooling2D((2, 2)),
                layers.Conv2D(64, (3, 3), activation='relu'),
                layers.MaxPooling2D((2, 2)),
                layers.Conv2D(128, (3, 3), activation='relu'),
                layers.MaxPooling2D((2, 2)),
                layers.Conv2D(256, (3, 3), activation='relu'),
                layers.MaxPooling2D((2, 2)),
                layers.Flatten(),
                layers.Dropout(0.5),
                layers.Dense(512, activation='relu'),
                layers.Dense(self.num_classes, activation='softmax')
            ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def prepare_data(self, data_dir, batch_size=32):
        """Prepare data with augmentation"""
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=40,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            fill_mode='nearest',
            validation_split=0.2
        )
        
        train_generator = train_datagen.flow_from_directory(
            data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=batch_size,
            class_mode='categorical',
            subset='training'
        )
        
        val_generator = train_datagen.flow_from_directory(
            data_dir,
            target_size=(self.img_size, self.img_size),
            batch_size=batch_size,
            class_mode='categorical',
            subset='validation'
        )
        
        return train_generator, val_generator
    
    def train(self, train_generator, val_generator, epochs=50):
        """Train the model"""
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=5, min_lr=0.00001)
        ]
        
        history = self.model.fit(
            train_generator,
            validation_data=val_generator,
            epochs=epochs,
            callbacks=callbacks
        )
        
        return history
    
    def save_model(self, path='models/disease_model.h5'):
        """Save the trained model"""
        self.model.save(path)
        print(f"✓ Model saved to {path}")
    
    def load_model(self, path='models/disease_model.h5'):
        """Load a pre-trained model"""
        self.model = keras.models.load_model(path)
        return self.model

    def plot_training_history(self, history):
        """Plot training history"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Plot accuracy
        ax1.plot(history.history['accuracy'], label='Training Accuracy')
        ax1.plot(history.history['val_accuracy'], label='Validation Accuracy')
        ax1.set_title('Model Accuracy')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy')
        ax1.legend()
        ax1.grid(True)
        
        # Plot loss
        ax2.plot(history.history['loss'], label='Training Loss')
        ax2.plot(history.history['val_loss'], label='Validation Loss')
        ax2.set_title('Model Loss')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Loss')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        plt.show()

# Main training script
if __name__ == "__main__":
    print("=" * 50)
    print("BUILD CROP DISEASE DETECTION MODEL")
    print("=" * 50)
    
    # Initialize model
    print("\n1. Initializing model...")
    detector = DiseaseDetectionModel(img_size=224, num_classes=15)
    
    # Build model with transfer learning
    print("2. Building model architecture...")
    model = detector.build_model(use_transfer_learning=True)
    model.summary()
    
    # Check if dataset exists
    dataset_path = "datasets/train/crop_disease"
    if not os.path.exists(dataset_path):
        print(f"\n⚠ Warning: Dataset not found at {dataset_path}")
        print("Please download and organize your dataset:")
        print("1. Create folder structure: datasets/train/crop_disease/")
        print("2. Place class folders inside (e.g., Tomato_Early_Blight/)")
        print("3. Add images to each class folder")
        
        # Create dummy data for testing
        print("\nCreating dummy data structure for testing...")
        os.makedirs("datasets/train/crop_disease/Tomato_Healthy", exist_ok=True)
        os.makedirs("datasets/train/crop_disease/Tomato_Early_Blight", exist_ok=True)
        os.makedirs("datasets/train/crop_disease/Tomato_Late_Blight", exist_ok=True)
        os.makedirs("datasets/train/crop_disease/Potato_Healthy", exist_ok=True)
        os.makedirs("datasets/train/crop_disease/Potato_Late_Blight", exist_ok=True)
        
        print("✓ Created dummy folder structure")
        print("⚠ Add real images to these folders for actual training")
    else:
        print(f"✓ Dataset found at {dataset_path}")
        
        # Prepare data
        print("\n3. Preparing data...")
        train_gen, val_gen = detector.prepare_data(dataset_path, batch_size=32)
        
        print(f"Training samples: {train_gen.samples}")
        print(f"Validation samples: {val_gen.samples}")
        print(f"Classes: {train_gen.class_indices}")
        
        # Train model
        print("\n4. Training model...")
        print("Training...")
        history = detector.train(train_gen, val_gen, epochs=30)
        
        # Plot training history
        print("\n5. Plotting training history...")
        detector.plot_training_history(history)
        
        # Save model
        print("\n6. Saving model...")
        detector.save_model('models/disease_model.h5')
        
        # Save class indices
        import pickle
        with open('models/class_indices.pkl', 'wb') as f:
            pickle.dump(train_gen.class_indices, f)
        print("✓ Class indices saved")
        
        print("\n" + "=" * 50)
        print("MODEL TRAINING COMPLETED SUCCESSFULLY!")
        print("=" * 50)
        print(f"Final Training Accuracy: {history.history['accuracy'][-1]:.4f}")
        print(f"Final Validation Accuracy: {history.history['val_accuracy'][-1]:.4f}")