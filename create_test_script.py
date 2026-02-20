import os

print("Checking project structure...")

# Check directories
directories = [
    'models',
    'static/css',
    'static/js',
    'static/uploads',
    'templates',
    'datasets/train/crop_disease'
]

print("\nDirectory structure:")
for dir_path in directories:
    if os.path.exists(dir_path):
        print(f"✓ {dir_path}")
    else:
        print(f"✗ {dir_path} - Creating...")
        os.makedirs(dir_path, exist_ok=True)

# Check required files
required_files = [
    'app.py',
    'disease_classifier.py',
    'model_training.py',
    'requirements.txt',
    'templates/index.html'
]

print("\nRequired files:")
for file in required_files:
    if os.path.exists(file):
        print(f"✓ {file}")
    else:
        print(f"✗ {file}")

print("\n" + "=" * 50)
print("SETUP INSTRUCTIONS:")
print("=" * 50)
print("1. Install dependencies:")
print("   pip install -r requirements.txt")
print("\n2. Run the application:")
print("   python app.py")
print("\n3. For training model:")
print("   python model_training.py")
print("\n4. Access website:")
print("   http://localhost:5000")