# setup.ps1 - Windows setup script
Write-Host "Setting up Crop Disease Detection Web Application..." -ForegroundColor Green

# Create directories
Write-Host "Creating directory structure..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path static\css, static\js, static\uploads, templates, models

# Create required files
Write-Host "Creating required files..." -ForegroundColor Yellow

# Create requirements.txt
@'
Flask==2.3.3
Flask-CORS==4.0.0
tensorflow==2.13.0
keras==2.13.1
opencv-python==4.8.1.78
numpy==1.24.3
pillow==10.0.1
scikit-learn==1.3.0
matplotlib==3.7.2
pandas==2.0.3
python-dotenv==1.0.0
Werkzeug==2.3.7
'@ | Out-File -FilePath requirements.txt -Encoding UTF8

# Create .env file
@'
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True
MODEL_PATH=models/disease_model.h5
UPLOAD_FOLDER=static/uploads
MAX_CONTENT_LENGTH=16777216
'@ | Out-File -FilePath .env -Encoding UTF8

# Create a minimal app.py to start
@'
from flask import Flask, render_template
import os

app = Flask(__name__)
app.config.from_pyfile('config.py', silent=True)

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

@app.route('/')
def index():
    return "Crop Disease Detection System is running! Add your templates."

if __name__ == '__main__':
    # Create uploads folder if it doesn't exist
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'static/uploads'), exist_ok=True)
    
    print("🌱 Crop Disease Detection System")
    print("🌐 Server running at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
'@ | Out-File -FilePath app.py -Encoding UTF8

# Create CSS file
@'
/* Main Styles */
:root {
    --primary-color: #28a745;
    --secondary-color: #20c997;
    --dark-color: #343a40;
    --light-color: #f8f9fa;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background-color: #f5f5f5;
    margin: 0;
    padding: 0;
}

/* Navigation */
.navbar {
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

/* Hero Section */
.hero-section {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 4rem 0;
    position: relative;
    overflow: hidden;
}

.hero-section h1 {
    font-size: 3rem;
    font-weight: bold;
}

/* Cards */
.card {
    border-radius: 10px;
    border: none;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    transition: transform 0.3s ease;
}

.card:hover {
    transform: translateY(-5px);
}

/* Buttons */
.btn-success {
    background-color: var(--primary-color);
    border-color: var(--primary-color);
    padding: 10px 25px;
    font-weight: 500;
}

.btn-success:hover {
    background-color: #218838;
    border-color: #1e7e34;
}

/* Image Preview */
.image-preview {
    border: 2px dashed #ccc;
    border-radius: 10px;
    padding: 20px;
    text-align: center;
    background: #f8f9fa;
    min-height: 200px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.image-preview img {
    max-width: 100%;
    max-height: 300px;
    border-radius: 5px;
}

/* Responsive */
@media (max-width: 768px) {
    .hero-section h1 {
        font-size: 2rem;
    }
    
    .hero-section {
        padding: 2rem 0;
    }
}
'@ | Out-File -FilePath static\css\style.css -Encoding UTF8

# Create JavaScript file
@'
// Main JavaScript for Crop Disease Detection

document.addEventListener('DOMContentLoaded', function() {
    // File upload preview
    const fileInput = document.getElementById('fileInput');
    const imagePreview = document.getElementById('imagePreview');
    const previewContainer = document.getElementById('previewContainer');
    
    if (fileInput && imagePreview && previewContainer) {
        fileInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    imagePreview.src = e.target.result;
                    previewContainer.style.display = 'block';
                };
                reader.readAsDataURL(file);
            }
        });
    }
    
    // Form submission loading state
    const uploadForm = document.getElementById('uploadForm');
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    if (uploadForm && analyzeBtn) {
        uploadForm.addEventListener('submit', function(e) {
            analyzeBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analyzing...';
            analyzeBtn.disabled = true;
        });
    }
    
    // Initialize Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
});

// Camera functionality for real-time detection
function initCamera() {
    const video = document.getElementById('camera');
    const captureBtn = document.getElementById('captureBtn');
    
    if (video && navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ video: true })
            .then(function(stream) {
                video.srcObject = stream;
                video.play();
            })
            .catch(function(err) {
                console.error("Camera error: ", err);
                alert("Could not access camera. Please check permissions.");
            });
    }
}

// Share results
function shareResults() {
    if (navigator.share) {
        navigator.share({
            title: 'Crop Disease Detection Results',
            text: 'Check out my crop disease detection results!',
            url: window.location.href,
        });
    } else {
        alert('Share feature not available in this browser.');
    }
}
'@ | Out-File -FilePath static\js\main.js -Encoding UTF8

# Create a basic index.html
@'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Crop Disease Detection</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-success">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="fas fa-leaf me-2"></i>
                <strong>AgriAI</strong> Disease Detector
            </a>
        </div>
    </nav>

    <div class="container mt-5">
        <div class="row">
            <div class="col-md-8 mx-auto">
                <div class="card shadow">
                    <div class="card-body text-center py-5">
                        <h1 class="display-4 text-success mb-4">
                            <i class="fas fa-leaf"></i>
                        </h1>
                        <h2 class="mb-3">Crop Disease Detection System</h2>
                        <p class="lead mb-4">
                            AI-powered disease detection for farmers and agricultural experts.
                            Upload leaf images to get instant diagnosis and treatment recommendations.
                        </p>
                        <div class="d-grid gap-3 d-md-flex justify-content-center">
                            <a href="/detect" class="btn btn-success btn-lg px-4">
                                <i class="fas fa-camera me-2"></i>Start Detection
                            </a>
                            <a href="/about" class="btn btn-outline-success btn-lg px-4">
                                <i class="fas fa-info-circle me-2"></i>Learn More
                            </a>
                        </div>
                    </div>
                </div>
                
                <div class="row mt-4">
                    <div class="col-md-4">
                        <div class="card text-center h-100">
                            <div class="card-body">
                                <i class="fas fa-brain fa-3x text-primary mb-3"></i>
                                <h5>AI-Powered</h5>
                                <p>Advanced deep learning models for accurate detection</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card text-center h-100">
                            <div class="card-body">
                                <i class="fas fa-bolt fa-3x text-warning mb-3"></i>
                                <h5>Fast Analysis</h5>
                                <p>Get results in seconds, not days</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card text-center h-100">
                            <div class="card-body">
                                <i class="fas fa-mobile-alt fa-3x text-success mb-3"></i>
                                <h5>Mobile Friendly</h5>
                                <p>Works on all devices including smartphones</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <footer class="bg-dark text-white py-4 mt-5">
        <div class="container">
            <div class="row">
                <div class="col-md-6">
                    <h5>AgriAI Disease Detector</h5>
                    <p>AI-powered crop disease detection system.</p>
                </div>
                <div class="col-md-6 text-md-end">
                    <p>&copy; 2024 AgriAI. All rights reserved.</p>
                </div>
            </div>
        </div>
    </footer>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>
'@ | Out-File -FilePath templates\index.html -Encoding UTF8

# Create detect.html
@'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Detect Disease - AgriAI</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-success">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="fas fa-leaf me-2"></i>
                <strong>AgriAI</strong> Disease Detector
            </a>
        </div>
    </nav>

    <div class="container my-5">
        <div class="row">
            <div class="col-lg-8 mx-auto">
                <div class="card shadow">
                    <div class="card-header bg-primary text-white">
                        <h4 class="mb-0">
                            <i class="fas fa-search me-2"></i>Upload Leaf Image
                        </h4>
                    </div>
                    <div class="card-body">
                        <form action="/detect" method="post" enctype="multipart/form-data" id="uploadForm">
                            <div class="mb-4">
                                <label class="form-label fw-bold">Select Image:</label>
                                <input type="file" class="form-control" name="file" id="fileInput" accept="image/*" required>
                                <small class="text-muted">Supported formats: JPG, PNG, JPEG, GIF, BMP</small>
                            </div>
                            
                            <div class="mb-4" id="previewContainer" style="display: none;">
                                <label class="form-label fw-bold">Preview:</label>
                                <div class="image-preview">
                                    <img id="imagePreview" src="" alt="Preview" class="img-fluid">
                                </div>
                            </div>
                            
                            <div class="mb-4">
                                <label class="form-label fw-bold">Crop Type (Optional):</label>
                                <select class="form-select" name="crop_type">
                                    <option value="">Auto-detect</option>
                                    <option value="tomato">Tomato</option>
                                    <option value="potato">Potato</option>
                                    <option value="corn">Corn</option>
                                    <option value="apple">Apple</option>
                                </select>
                            </div>
                            
                            <div class="d-grid">
                                <button type="submit" class="btn btn-success btn-lg" id="analyzeBtn">
                                    <i class="fas fa-search me-2"></i>Analyze Image
                                </button>
                            </div>
                        </form>
                        
                        <div class="alert alert-info mt-4">
                            <h6><i class="fas fa-lightbulb me-2"></i>Tips:</h6>
                            <ul class="mb-0">
                                <li>Use clear, well-lit images</li>
                                <li>Focus on the affected area</li>
                                <li>Take photos against a plain background</li>
                                <li>Include both healthy and diseased parts</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>
'@ | Out-File -FilePath templates\detect.html -Encoding UTF8

Write-Host "Setup completed successfully!" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Install dependencies: pip install -r requirements.txt" -ForegroundColor Cyan
Write-Host "2. Run the application: python app.py" -ForegroundColor Cyan
Write-Host "3. Open browser: http://localhost:5000" -ForegroundColor Cyan