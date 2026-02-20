import cv2
import numpy as np
from PIL import Image
import tensorflow as tf
import os

class ImagePreprocessor:
    """Preprocess leaf images for disease detection"""
    
    @staticmethod
    def preprocess_image(image_path, target_size=(224, 224)):
        """
        Preprocess leaf image for model prediction
        """
        # Read image
        if isinstance(image_path, str):
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not read image: {image_path}")
        else:
            # If it's already an image array
            img = image_path
        
        # Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Resize image
        img = cv2.resize(img, target_size)
        
        # Remove noise using Gaussian blur
        img = cv2.GaussianBlur(img, (3, 3), 0)
        
        # Enhance contrast using CLAHE
        lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        lab = cv2.merge((l, a, b))
        img = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        # Normalize pixel values
        img = img.astype(np.float32) / 255.0
        
        # Expand dimensions for batch
        img = np.expand_dims(img, axis=0)
        
        return img
    
    @staticmethod
    def segment_leaf(image):
        """Segment leaf from background"""
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Define green color range
        lower_green = np.array([25, 40, 40])
        upper_green = np.array([85, 255, 255])
        
        # Create mask
        mask = cv2.inRange(hsv, lower_green, upper_green)
        
        # Apply morphological operations
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Apply mask
        segmented = cv2.bitwise_and(image, image, mask=mask)
        
        return segmented, mask
    
    @staticmethod
    def extract_features(image):
        """Extract color and texture features from leaf"""
        features = {}
        
        # Color features
        mean_color = np.mean(image, axis=(0, 1))
        std_color = np.std(image, axis=(0, 1))
        
        # Convert to grayscale for texture
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # GLCM features for texture
        from skimage.feature import graycomatrix, graycoprops
        
        # Calculate GLCM
        glcm = graycomatrix(gray, distances=[1], angles=[0], symmetric=True, normed=True)
        
        # Texture properties
        contrast = graycoprops(glcm, 'contrast')[0, 0]
        dissimilarity = graycoprops(glcm, 'dissimilarity')[0, 0]
        homogeneity = graycoprops(glcm, 'homogeneity')[0, 0]
        energy = graycoprops(glcm, 'energy')[0, 0]
        correlation = graycoprops(glcm, 'correlation')[0, 0]
        
        features.update({
            'mean_color': mean_color.tolist(),
            'std_color': std_color.tolist(),
            'contrast': float(contrast),
            'homogeneity': float(homogeneity),
            'energy': float(energy),
            'correlation': float(correlation)
        })
        
        return features

class DiseaseClassifier:
    """Main classifier for disease detection"""
    
    def __init__(self, model_path='models/disease_model.h5'):
        self.model = tf.keras.models.load_model(model_path)
        self.class_names = [
            'Apple_healthy', 'Apple_scab', 'Apple_black_rot',
            'Corn_healthy', 'Corn_gray_leaf_spot', 'Corn_common_rust',
            'Potato_healthy', 'Potato_early_blight', 'Potato_late_blight',
            'Tomato_healthy', 'Tomato_bacterial_spot', 'Tomato_early_blight',
            'Tomato_late_blight', 'Tomato_leaf_mold', 'Tomato_target_spot'
        ]
        
        # Disease information and solutions database
        self.disease_info = {
            'Apple_scab': {
                'symptoms': 'Olive-green to black spots on leaves and fruit',
                'solution': 'Apply fungicides like captan or mancozeb. Remove infected leaves.',
                'prevention': 'Plant resistant varieties, ensure good air circulation',
                'chemical': 'Copper-based fungicides, Sulfur sprays',
                'organic': 'Neem oil, Baking soda solution'
            },
            'Potato_late_blight': {
                'symptoms': 'Dark, water-soaked lesions on leaves with white fungal growth',
                'solution': 'Apply fungicides containing chlorothalonil or mancozeb',
                'prevention': 'Use certified seed potatoes, practice crop rotation',
                'chemical': 'Metalaxyl-based fungicides',
                'organic': 'Copper sulfate sprays'
            },
            'Tomato_early_blight': {
                'symptoms': 'Concentric rings on lower leaves, yellowing and dropping',
                'solution': 'Remove infected leaves, apply fungicides',
                'prevention': 'Proper spacing, mulching, regular pruning',
                'chemical': 'Chlorothalonil, Azoxystrobin',
                'organic': 'Bacillus subtilis, Copper fungicides'
            }
        }
    
    def predict(self, image_array):
        """Predict disease from image"""
        # Preprocess image
        preprocessor = ImagePreprocessor()
        processed_img = preprocessor.preprocess_image(image_array)
        
        # Make prediction
        predictions = self.model.predict(processed_img)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_idx])
        
        # Get class name
        class_name = self.class_names[predicted_class_idx]
        
        # Extract additional features
        features = preprocessor.extract_features(image_array[0] if len(image_array.shape) == 4 else image_array)
        
        # Get disease information
        disease_details = self.disease_info.get(class_name, {
            'symptoms': 'No specific information available',
            'solution': 'Consult local agricultural expert',
            'prevention': 'Practice good crop management',
            'chemical': 'General fungicides as recommended',
            'organic': 'Neem oil or copper-based sprays'
        })
        
        return {
            'disease': class_name,
            'confidence': confidence * 100,
            'status': 'Healthy' if 'healthy' in class_name.lower() else 'Diseased',
            'crop': class_name.split('_')[0],
            'features': features,
            **disease_details
        }
    
    def batch_predict(self, image_paths):
        """Predict for multiple images"""
        results = []
        for path in image_paths:
            try:
                img = cv2.imread(path)
                result = self.predict(img)
                result['image_path'] = path
                results.append(result)
            except Exception as e:
                print(f"Error processing {path}: {e}")
        
        return results