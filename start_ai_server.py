#!/usr/bin/env python3
"""
MindMorph AI Server Startup Script
This script sets up and runs the AI model server
"""

import os
import sys
import subprocess
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'torch', 'transformers', 'flask', 'flask_cors'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            logger.info(f"✓ {package} is installed")
        except ImportError:
            missing_packages.append(package)
            logger.warning(f"✗ {package} is missing")
    
    return missing_packages

def install_dependencies():
    """Install missing dependencies"""
    logger.info("Installing dependencies from requirements.txt...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        return False

def main():
    """Main function to start the MindMorph AI server"""
    logger.info("Starting MindMorph AI Server...")
    
    # Check if requirements.txt exists
    if not os.path.exists("requirements.txt"):
        logger.error("requirements.txt not found!")
        return False
    
    # Check dependencies
    missing = check_dependencies()
    if missing:
        logger.info(f"Missing packages: {missing}")
        if input("Install missing dependencies? (y/n): ").lower() == 'y':
            if not install_dependencies():
                return False
        else:
            logger.error("Cannot start server without required dependencies")
            return False
    
    # Start the AI model server
    try:
        logger.info("Starting AI model server on http://localhost:5000")
        from model import app
        app.run(debug=False, host='0.0.0.0', port=5000)
    except ImportError as e:
        logger.error(f"Failed to import model: {e}")
        return False
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        return False

if __name__ == "__main__":
    main()
