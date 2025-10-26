import subprocess
import sys

def install_dependencies():
    """Install all required dependencies"""
    dependencies = [
        "flask==2.3.3",
        "flask-sqlalchemy==3.0.5", 
        "flask-wtf==1.1.1",
        "flask-login==0.6.2",
        "opencv-python==4.8.1.78",
        "scikit-learn==1.3.0",
        "numpy==1.24.3",
        "python-dotenv==1.0.0",
        "pillow==10.0.0",
        "pywin32==306",
        "wtforms==3.0.1",
        "werkzeug==2.3.7",
        "bcrypt==4.0.1",
        "pytest==7.4.0"
    ]
    
    print("🚀 Installing dependencies...")
    
    for package in dependencies:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Installed: {package}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install: {package}")
    
    print("🎉 All dependencies installed!")

if __name__ == "__main__":
    install_dependencies()