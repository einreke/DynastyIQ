#!/usr/bin/env python3
"""
NFLverse API Setup Script
Helps users set up the project and resolve common installation issues
"""

import os
import sys
import subprocess
import platform
import shutil

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required. Current version:", sys.version)
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def check_pip():
    """Check if pip is available"""
    try:
        import pip
        print("✅ pip is available")
        return True
    except ImportError:
        print("❌ pip is not available")
        return False

def check_docker():
    """Check if Docker is available"""
    try:
        result = subprocess.run(['docker', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Docker is available: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker is not available")
        return False

def check_docker_compose():
    """Check if Docker Compose is available"""
    try:
        result = subprocess.run(['docker-compose', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Docker Compose is available: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Docker Compose is not available")
        return False

def install_requirements():
    """Install Python requirements"""
    print("\n📦 Installing Python requirements...")
    try:
        # Try to install pandas with pre-compiled wheels first
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--only-binary=all', 'pandas'], 
                      check=True)
        print("✅ pandas installed successfully")
        
        # Install other requirements
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✅ All requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def create_data_directory():
    """Create data directory if it doesn't exist"""
    data_dir = 'data'
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"✅ Created data directory: {data_dir}")
    else:
        print(f"✅ Data directory already exists: {data_dir}")

def test_imports():
    """Test if all required modules can be imported"""
    print("\n🧪 Testing imports...")
    try:
        import flask
        import pandas as pd
        import nfl_data_py as nfl
        import requests
        print("✅ All required modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def show_next_steps():
    """Show next steps for the user"""
    print("\n" + "="*50)
    print("🎉 Setup completed successfully!")
    print("="*50)
    print("\nNext steps:")
    print("1. Download NFLverse data:")
    print("   python download_data.py")
    print("\n2. Start the API server:")
    print("   python app.py")
    print("\n3. Or use Docker:")
    print("   docker-compose up --build")
    print("\n4. Test the API:")
    print("   curl http://localhost:8000/health")
    print("\n5. View API documentation:")
    print("   curl http://localhost:8000/")
    print("\nFor more information, see README.md")

def show_docker_instructions():
    """Show Docker-specific instructions"""
    print("\n" + "="*50)
    print("🐳 Docker Setup Instructions")
    print("="*50)
    print("\n1. Build and start the container:")
    print("   docker-compose up --build")
    print("\n2. Download data (in a new terminal):")
    print("   docker-compose exec nflverse-api python download_data.py")
    print("\n3. Access the API:")
    print("   http://localhost:8000")
    print("\n4. View logs:")
    print("   docker-compose logs nflverse-api")

def main():
    """Main setup function"""
    print("🚀 NFLverse API Setup")
    print("="*30)
    
    # Check prerequisites
    print("\n🔍 Checking prerequisites...")
    python_ok = check_python_version()
    pip_ok = check_pip()
    docker_ok = check_docker()
    docker_compose_ok = check_docker_compose()
    
    if not python_ok or not pip_ok:
        print("\n❌ Prerequisites not met. Please install Python 3.8+ and pip.")
        return
    
    # Ask user for installation method
    print("\n📋 Installation Options:")
    print("1. Local Python installation")
    print("2. Docker installation")
    print("3. Both")
    
    while True:
        choice = input("\nChoose installation method (1-3): ").strip()
        if choice in ['1', '2', '3']:
            break
        print("Please enter 1, 2, or 3")
    
    # Local Python installation
    if choice in ['1', '3']:
        print("\n🐍 Setting up local Python installation...")
        
        if install_requirements():
            create_data_directory()
            if test_imports():
                show_next_steps()
            else:
                print("\n❌ Some modules failed to import. Please check the error messages above.")
        else:
            print("\n❌ Failed to install requirements. Please check the error messages above.")
    
    # Docker installation
    if choice in ['2', '3']:
        if docker_ok and docker_compose_ok:
            print("\n🐳 Docker is ready to use!")
            show_docker_instructions()
        else:
            print("\n❌ Docker setup incomplete. Please install Docker and Docker Compose.")
            print("Download from: https://docs.docker.com/get-docker/")

if __name__ == "__main__":
    main() 