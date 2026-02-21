#!/usr/bin/env python3
"""
Install script for project dependencies.
Installs packages listed in requirements.txt
"""

import subprocess
import sys


def install_requirements():
    """Install dependencies from requirements.txt"""
    print("Installing dependencies from requirements.txt...")
    print("-" * 50)
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            check=True
        )
        
        print("-" * 50)
        print("✓ All dependencies installed successfully!")
        return 0
    
    except subprocess.CalledProcessError as e:
        print("-" * 50)
        print(f"✗ Installation failed with error code {e.returncode}")
        return 1
    
    except Exception as e:
        print("-" * 50)
        print(f"✗ Error occurred: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(install_requirements())
