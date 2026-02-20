# simple_app.py - Lightweight version without TensorFlow
from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import base64
from io import BytesIO
from PIL import Image
import random
from datetime import datetime


app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SECRET_KEY'] = 'your-secret-key-123'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Disease database
DISEASE_INFO = {
    'Tomato_Early_Blight': {
        'name': 'Tomato Early Blight',
        'symptoms': 'Dark brown spots with target-like rings on older leaves',
        'solution': 'Remove infected leaves and apply fungicide',
        'organic': 'Copper-based sprays, baking soda solution',
        'chemical': 'Chlorothalonil, Mancozeb',
        'prevention': 'Practice crop rotation, avoid overhead watering',
        'severity': 'High'
    },
    'Tomato_Late_Blight': {
        'name': 'Tomato Late Blight',
        'symptoms': 'Dark, water-soaked lesions on leaves and stems',
        'solution': 'Apply fungicide immediately',
        'organic': 'Copper sulfate sprays',
        'chemical': 'Metalaxyl, Chlorothalonil',
        'prevention': 'Use resistant varieties, proper spacing',
        'severity': 'Very High'
    },
    'Potato_Late_Blight': {
        'name': 'Potato Late Blight',
        'symptoms': 'Dark lesions on leaves with white fungal growth',
        'solution': 'Apply fungicide and remove infected plants',
        'organic': 'Copper-based organic fungicides',
        'chemical': 'Mancozeb, Propamocarb',
        'prevention': 'Use certified seed potatoes',
        'severity': 'Critical'
    },
    'Healthy_Tomato': {
        'name': 'Healthy Tomato Plant',
        'symptoms': 'No visible disease symptoms',
        'solution': 'Continue regular care',
        'organic': 'Regular monitoring',
        'chemical': 'None required',
        'prevention': 'Maintain good growing conditions',
        'severity': 'None'
    },
    'Healthy_Potato': {
        'name': 'Healthy Potato Plant',
        'symptoms': 'No disease symptoms',
        'solution': 'Regular maintenance',
        'organic': 'Organic fertilizers',
        'chemical': 'None',
        'prevention': 'Proper hilling and watering',
        'severity': 'None'
    }
}

def allowed_file(filename):
    return '.' in filename and filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Crop Disease Detection</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { background: #f8f9fa; }
            .hero { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 4rem 0; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-dark bg-success">
            <div class="container">
                <a class="navbar-brand" href="/">🌱 AgriAI Disease Detector</a>
            </div>
        </nav>
        
        <div class="hero">
            <div class="container text-center">
                <h1 class="display-4 mb-4">Detect Crop Diseases Instantly</h1>
                <p class="lead mb-4">Upload leaf images for AI-powered disease detection and treatment recommendations</p>
                <a href="/detect" class="btn btn-light btn-lg">Start Detection →</a>
            </div>
        </div>
        
        <div class="container my-5">
            <div class="row">
                <div class="col-md-4 mb-4">
                    <div class="card text-center h-100">
                        <div class="card-body">
                            <h5 class="card-title">📸 Upload Image</h5>
                            <p>Upload clear photos of plant leaves</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-4 mb-4">
                    <div class="card text-center h-100">
                        <div class="card-body">
                            <h5 class="card-title">🤖 AI Analysis</h5>
                            <p>AI analyzes patterns and symptoms</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-4 mb-4">
                    <div class="card text-center h-100">
                        <div class="card-body">
                            <h5 class="card-title">💊 Get Solutions</h5>
                            <p>Receive treatment recommendations</p>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="text-center mt-5">
                <a href="/detect" class="btn btn-success btn-lg">Start Free Analysis</a>
            </div>
        </div>
        
        <footer class="bg-dark text-white py-4 mt-5">
            <div class="container text-center">
                <p>© 2024 AgriAI Disease Detection System</p>
            </div>
        </footer>
    </body>
    </html>
    '''

@app.route('/detect', methods=['GET', 'POST'])
def detect():
    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file uploaded', 400
        
        file = request.files['file']
        
        if file.filename == '':
            return 'No file selected', 400
        
        if file and allowed_file(file.filename):
            # Save the file
            filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Get crop type from form
            crop_type = request.form.get('crop_type', 'auto')
            
            # Simulate AI detection (in real app, use TensorFlow here)
            disease_keys = list(DISEASE_INFO.keys())
            selected_disease = random.choice(disease_keys)
            disease_info = DISEASE_INFO[selected_disease]
            
            confidence = random.uniform(85.0, 97.5)
            
            result = {
                'disease': selected_disease,
                'disease_name': disease_info['name'],
                'confidence': round(confidence, 2),
                'status': 'Healthy' if 'Healthy' in selected_disease else 'Diseased',
                'symptoms': disease_info['symptoms'],
                'solution': disease_info['solution'],
                'organic': disease_info['organic'],
                'chemical': disease_info['chemical'],
                'prevention': disease_info['prevention'],
                'severity': disease_info['severity'],
                'crop_type': crop_type,
                'image_url': f'uploads/{filename}',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            return render_template('result.html', result=result)
    
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Detect Disease</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            .upload-box { border: 2px dashed #ccc; padding: 2rem; text-align: center; border-radius: 10px; }
            .upload-box:hover { border-color: #28a745; background: #f8fff9; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-dark bg-success">
            <div class="container">
                <a class="navbar-brand" href="/">← Back to Home</a>
            </div>
        </nav>
        
        <div class="container my-5">
            <div class="row">
                <div class="col-md-8 mx-auto">
                    <div class="card shadow">
                        <div class="card-header bg-primary text-white">
                            <h4 class="mb-0">Upload Leaf Image</h4>
                        </div>
                        <div class="card-body">
                            <form method="POST" enctype="multipart/form-data">
                                <div class="mb-4">
                                    <label class="form-label fw-bold">Select Crop Type:</label>
                                    <select class="form-select" name="crop_type">
                                        <option value="auto">Auto Detect</option>
                                        <option value="tomato">Tomato</option>
                                        <option value="potato">Potato</option>
                                        <option value="corn">Corn</option>
                                        <option value="apple">Apple</option>
                                    </select>
                                </div>
                                
                                <div class="mb-4">
                                    <label class="form-label fw-bold">Choose Image:</label>
                                    <div class="upload-box">
                                        <input type="file" class="form-control" name="file" accept="image/*" required>
                                        <p class="text-muted mt-2">Supported: JPG, PNG, JPEG, GIF</p>
                                    </div>
                                </div>
                                
                                <div class="d-grid">
                                    <button type="submit" class="btn btn-success btn-lg">Analyze Image</button>
                                </div>
                            </form>
                            
                            <div class="alert alert-info mt-4">
                                <h6>📝 Tips for best results:</h6>
                                <ul class="mb-0">
                                    <li>Use clear, well-lit photos</li>
                                    <li>Focus on the affected leaf area</li>
                                    <li>Take photo against plain background</li>
                                    <li>Include both healthy and diseased parts</li>
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/api/detect', methods=['POST'])
def api_detect():
    """API endpoint for AJAX requests"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file and allowed_file(file.filename):
        # Simulate detection
        disease_keys = list(DISEASE_INFO.keys())
        selected_disease = random.choice(disease_keys)
        disease_info = DISEASE_INFO[selected_disease]
        
        result = {
            'success': True,
            'disease': selected_disease,
            'disease_name': disease_info['name'],
            'confidence': round(random.uniform(85.0, 97.5), 2),
            'status': 'Healthy' if 'Healthy' in selected_disease else 'Diseased',
            'message': 'Analysis complete'
        }
        
        return jsonify(result)
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/result')
def result_demo():
    """Demo result page"""
    demo_result = {
        'disease': 'Tomato_Early_Blight',
        'disease_name': 'Tomato Early Blight',
        'confidence': 92.5,
        'status': 'Diseased',
        'symptoms': 'Dark brown spots with target-like rings on older leaves',
        'solution': 'Remove infected leaves and apply fungicide every 7-10 days',
        'organic': 'Copper-based sprays, baking soda solution',
        'chemical': 'Chlorothalonil or Mancozeb',
        'prevention': 'Practice crop rotation, avoid overhead watering',
        'severity': 'High',
        'image_url': 'https://via.placeholder.com/400x300/28a745/ffffff?text=Leaf+Image',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    return render_template('result.html', result=demo_result)

if __name__ == '__main__':
    print("=" * 50)
    print("🌱 CROP DISEASE DETECTION SYSTEM")
    print("=" * 50)
    print("🌐 Local: http://localhost:5000")
    print("📸 Upload: http://localhost:5000/detect")
    print("📊 Demo Result: http://localhost:5000/result")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)

    
