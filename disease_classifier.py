import cv2
import numpy as np
import tensorflow as tf
from tensorflow import keras
import pickle
import os
from datetime import datetime

class DiseaseClassifier:
    def __init__(self, model_path='models/disease_model.h5'):
        """Initialize the disease classifier"""
        self.model = None
        self.class_names = []
        self.load_model(model_path)
        
        # Extended disease database
        self.disease_info = {
            # Tomato Diseases
            'Tomato_Early_Blight': {
                'name': 'Tomato Early Blight',
                'symptoms': 'Small dark spots with concentric rings on older leaves, yellow halos',
                'solution': 'Remove infected leaves, apply fungicide every 7-10 days',
                'organic': 'Copper-based fungicides, neem oil, baking soda spray (1 tbsp/gal)',
                'chemical': 'Chlorothalonil (Bravo), Mancozeb, Azoxystrobin',
                'prevention': 'Crop rotation (3-4 years), proper spacing, avoid overhead watering',
                'severity': 'High',
                'spread_rate': 'Fast',
                'treatment_frequency': 'Weekly until controlled'
            },
            'Tomato_Late_Blight': {
                'name': 'Tomato Late Blight',
                'symptoms': 'Dark, water-soaked lesions on leaves and stems, white mold in humidity',
                'solution': 'Immediate fungicide application, destroy severely infected plants',
                'organic': 'Copper sulfate, potassium bicarbonate, hydrogen peroxide spray',
                'chemical': 'Metalaxyl, Mancozeb, Famoxadone + Cymoxanil',
                'prevention': 'Use resistant varieties, improve air circulation, mulch soil',
                'severity': 'Very High',
                'spread_rate': 'Very Fast',
                'treatment_frequency': 'Every 5-7 days'
            },
            'Tomato_Leaf_Mold': {
                'name': 'Tomato Leaf Mold',
                'symptoms': 'Yellow spots on upper leaves, grayish-purple mold underneath',
                'solution': 'Reduce humidity, apply fungicide, remove affected leaves',
                'organic': 'Baking soda spray, milk spray (1:9 ratio), garlic oil',
                'chemical': 'Chlorothalonil, Copper hydroxide',
                'prevention': 'Greenhouse ventilation, proper spacing, avoid night watering',
                'severity': 'Medium',
                'spread_rate': 'Moderate',
                'treatment_frequency': 'Every 10-14 days'
            },
            'Tomato_Healthy': {
                'name': 'Healthy Tomato',
                'symptoms': 'No visible disease symptoms, vibrant green leaves',
                'solution': 'Continue regular care and monitoring',
                'organic': 'Regular compost tea, seaweed extract, companion planting',
                'chemical': 'None required',
                'prevention': 'Regular inspection, balanced fertilization, proper irrigation',
                'severity': 'None',
                'spread_rate': 'None',
                'treatment_frequency': 'N/A'
            },
            
            # Potato Diseases
            'Potato_Late_Blight': {
                'name': 'Potato Late Blight',
                'symptoms': 'Dark lesions on leaves with white fungal growth, rapid wilting',
                'solution': 'Apply fungicides immediately, hill soil around plants',
                'organic': 'Copper-based sprays, horsetail tea, compost extract',
                'chemical': 'Metalaxyl, Chlorothalonil, Dimethomorph',
                'prevention': 'Use certified seed potatoes, destroy volunteer plants',
                'severity': 'Very High',
                'spread_rate': 'Very Fast',
                'treatment_frequency': 'Every 5-7 days during wet periods'
            },
            'Potato_Early_Blight': {
                'name': 'Potato Early Blight',
                'symptoms': 'Dark brown spots with target-like rings, yellowing leaves',
                'solution': 'Fungicide application, remove lower infected leaves',
                'organic': 'Copper fungicide, Bacillus subtilis, compost tea',
                'chemical': 'Chlorothalonil, Pyraclostrobin, Boscalid',
                'prevention': 'Crop rotation, adequate potassium fertilization',
                'severity': 'Medium',
                'spread_rate': 'Moderate',
                'treatment_frequency': 'Every 10-14 days'
            },
            'Potato_Healthy': {
                'name': 'Healthy Potato',
                'symptoms': 'No disease symptoms, sturdy stems, deep green leaves',
                'solution': 'Maintain soil health, monitor for pests',
                'organic': 'Regular hilling, mulching, companion planting with beans',
                'chemical': 'None',
                'prevention': 'Proper spacing, well-drained soil, regular weeding',
                'severity': 'None',
                'spread_rate': 'None',
                'treatment_frequency': 'N/A'
            },
            
            # Apple Diseases
            'Apple_Scab': {
                'name': 'Apple Scab',
                'symptoms': 'Olive-green to black spots on leaves and fruit, leaf curling',
                'solution': 'Apply fungicides during bud break through petal fall',
                'organic': 'Sulfur sprays, lime sulfur, potassium bicarbonate',
                'chemical': 'Myclobutanil, Captan, Dodine',
                'prevention': 'Remove fallen leaves, prune for air circulation',
                'severity': 'High',
                'spread_rate': 'Fast in wet conditions',
                'treatment_frequency': 'Every 7-10 days during spring'
            },
            
            # Corn Diseases
            'Corn_Common_Rust': {
                'name': 'Corn Common Rust',
                'symptoms': 'Small cinnamon-brown pustules on leaves, yellow halos',
                'solution': 'Apply fungicide when disease first appears',
                'organic': 'Neem oil, baking soda spray, milk solution',
                'chemical': 'Azoxystrobin, Propiconazole, Tebuconazole',
                'prevention': 'Plant resistant hybrids, avoid overhead irrigation',
                'severity': 'Medium to High',
                'spread_rate': 'Moderate',
                'treatment_frequency': 'Every 14-21 days'
            }
        }
    
    def load_model(self, model_path):
        """Load the trained model and class names"""
        try:
            if os.path.exists(model_path):
                self.model = keras.models.load_model(model_path)
                print(f"✓ Model loaded from {model_path}")
                
                # Load class names
                labels_path = 'models/label_classes.pkl'
                if os.path.exists(labels_path):
                    with open(labels_path, 'rb') as f:
                        self.class_names = pickle.load(f)
                else:
                    # Default class names
                    self.class_names = list(self.disease_info.keys())
                    
            else:
                print(f"⚠ Model not found at {model_path}. Using demo mode.")
                self.model = None
                
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None
    
    def preprocess_image(self, image, target_size=(224, 224)):
        """Preprocess image for model prediction"""
        # Resize
        img = cv2.resize(image, target_size)
        
        # Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Enhance contrast using CLAHE
        lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        lab = cv2.merge((l, a, b))
        img = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        # Normalize
        img = img.astype(np.float32) / 255.0
        
        # Expand dimensions
        img = np.expand_dims(img, axis=0)
        
        return img
    
    def extract_features(self, image):
        """Extract visual features from leaf image"""
        features = {}
        
        # Color histogram
        hist = cv2.calcHist([image], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        features['color_histogram'] = cv2.normalize(hist, hist).flatten().tolist()
        
        # Texture features using GLCM
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate texture properties
        from skimage.feature import graycomatrix, graycoprops
        
        glcm = graycomatrix(gray, distances=[1], angles=[0], symmetric=True, normed=True)
        
        features['contrast'] = float(graycoprops(glcm, 'contrast')[0, 0])
        features['dissimilarity'] = float(graycoprops(glcm, 'dissimilarity')[0, 0])
        features['homogeneity'] = float(graycoprops(glcm, 'homogeneity')[0, 0])
        features['energy'] = float(graycoprops(glcm, 'energy')[0, 0])
        features['correlation'] = float(graycoprops(glcm, 'correlation')[0, 0])
        
        # Leaf area estimation
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        lower_green = np.array([25, 40, 40])
        upper_green = np.array([85, 255, 255])
        mask = cv2.inRange(hsv, lower_green, upper_green)
        leaf_area = np.sum(mask > 0) / (image.shape[0] * image.shape[1])
        features['leaf_area_percentage'] = float(leaf_area * 100)
        
        return features
    
    def predict(self, image):
        """Predict disease from image"""
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image)
            
            # Make prediction
            if self.model:
                predictions = self.model.predict(processed_img, verbose=0)
                predicted_idx = np.argmax(predictions[0])
                confidence = float(predictions[0][predicted_idx]) * 100
                
                # Get class name
                if self.class_names and predicted_idx < len(self.class_names):
                    disease_name = self.class_names[predicted_idx]
                else:
                    disease_name = f"Class_{predicted_idx}"
            else:
                # Demo mode - random prediction
                import random
                disease_names = list(self.disease_info.keys())
                disease_name = random.choice(disease_names)
                confidence = random.uniform(85.0, 97.5)
            
            # Extract features
            features = self.extract_features(image)
            
            # Get crop type
            crop = disease_name.split('_')[0] if '_' in disease_name else 'Unknown'
            
            # Get disease information
            disease_data = self.disease_info.get(disease_name, {
                'name': disease_name.replace('_', ' '),
                'symptoms': 'Symptoms information not available',
                'solution': 'Consult agricultural expert',
                'organic': 'Neem oil, copper-based sprays',
                'chemical': 'General fungicide as recommended',
                'prevention': 'Practice good crop management',
                'severity': 'Unknown',
                'spread_rate': 'Unknown',
                'treatment_frequency': 'As needed'
            })
            
            # Prepare result
            result = {
                'disease': disease_name,
                'disease_name': disease_data['name'],
                'confidence': round(confidence, 2),
                'status': 'Healthy' if 'healthy' in disease_name.lower() or 'Healthy' in disease_name else 'Diseased',
                'crop': crop,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'features': features,
                **disease_data
            }
            
            return result
            
        except Exception as e:
            print(f"Prediction error: {e}")
            # Return default result on error
            return {
                'disease': 'Unknown',
                'disease_name': 'Detection Failed',
                'confidence': 0.0,
                'status': 'Error',
                'crop': 'Unknown',
                'symptoms': 'Could not analyze image',
                'solution': 'Try again with clearer image',
                'organic': 'N/A',
                'chemical': 'N/A',
                'prevention': 'N/A',
                'severity': 'N/A',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    
    def get_all_diseases_info(self):
        """Get information about all known diseases"""
        return self.disease_info
    
    def batch_predict(self, image_paths):
        """Predict diseases for multiple images"""
        results = []
        for path in image_paths:
            try:
                img = cv2.imread(path)
                if img is not None:
                    result = self.predict(img)
                    result['filename'] = os.path.basename(path)
                    results.append(result)
            except Exception as e:
                print(f"Error processing {path}: {e}")
        
        return results