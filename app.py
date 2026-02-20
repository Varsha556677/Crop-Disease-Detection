from flask import Flask, render_template, request, jsonify
import os
import cv2
import numpy as np

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SECRET_KEY'] = 'test-key-123'

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/detect')
def detect_page():
    return render_template('detect.html')

@app.route('/api/detect', methods=['POST'])
def detect():
    """Simple detection endpoint"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save file
    import uuid
    filename = f"{uuid.uuid4()}.jpg"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    # Simulate AI detection (replace with actual model)
    import random
    diseases = [
        {'name': 'Tomato Early Blight', 'confidence': 92.5, 'status': 'Diseased'},
        {'name': 'Tomato Late Blight', 'confidence': 87.3, 'status': 'Diseased'},
        {'name': 'Potato Late Blight', 'confidence': 94.1, 'status': 'Diseased'},
        {'name': 'Healthy Tomato', 'confidence': 96.7, 'status': 'Healthy'},
        {'name': 'Healthy Potato', 'confidence': 95.2, 'status': 'Healthy'}
    ]
    
    result = random.choice(diseases)
    result.update({
        'image_url': f'uploads/{filename}',
        'symptoms': 'Dark spots with concentric rings on leaves',
        'solution': 'Apply fungicide every 7-10 days',
        'organic': 'Copper-based sprays, neem oil',
        'chemical': 'Chlorothalonil, Mancozeb',
        'prevention': 'Proper spacing, avoid overhead watering'
    })
    
    return jsonify(result)

@app.route('/result')
def result():
    """Result page - for demo"""
    return render_template('result.html', result={
        'disease': 'Tomato Early Blight',
        'confidence': 92.5,
        'status': 'Diseased',
        'image_url': 'https://via.placeholder.com/400x300',
        'symptoms': 'Dark spots with concentric rings on older leaves',
        'solution': 'Remove infected leaves and apply fungicide',
        'organic': 'Copper-based organic fungicides',
        'chemical': 'Chlorothalonil or Mancozeb',
        'prevention': 'Practice crop rotation and proper spacing'
    })

if __name__ == '__main__':
    print("🌱 Starting Crop Disease Detection System")
    print("🌐 Server: http://localhost:5000")
    print("📸 Upload images at: http://localhost:5000/detect")
    app.run(debug=True, host='0.0.0.0', port=5000)