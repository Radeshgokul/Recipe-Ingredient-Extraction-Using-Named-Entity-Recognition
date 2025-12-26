"""
Setup verification script for Recipe NER project.

Run this script to verify that all dependencies are installed
and the project is set up correctly.
"""

import sys
from pathlib import Path


def check_dependencies():
    """Check if required packages are installed."""
    print("Checking dependencies...")
    
    required_packages = {
        'flask': 'Flask',
        'flask_cors': 'flask-cors',
        'spacy': 'spaCy'
    }
    
    missing = []
    for module, package in required_packages.items():
        try:
            __import__(module)
            print(f"  ✓ {package} installed")
        except ImportError:
            print(f"  ✗ {package} NOT installed")
            missing.append(package)
    
    return missing


def check_spacy_model():
    """Check if spaCy English model is installed."""
    print("\nChecking spaCy model...")
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("  ✓ en_core_web_sm model installed")
        return True
    except OSError:
        print("  ✗ en_core_web_sm model NOT installed")
        print("    Run: python -m spacy download en_core_web_sm")
        return False


def check_files():
    """Check if required files exist."""
    print("\nChecking project files...")
    
    required_files = [
        "app.py",
        "requirements.txt",
        "Dockerfile",
        "data/raw_recipes.txt",
        "data/annotations.json",
        "data/sample_requests.json",
        "ner/train.py",
        "utils/postprocess.py"
    ]
    
    missing = []
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} NOT found")
            missing.append(file_path)
    
    return missing


def check_model():
    """Check if trained model exists."""
    print("\nChecking trained model...")
    model_path = Path("ner/model")
    
    if model_path.exists() and any(model_path.iterdir()):
        print("  ✓ Trained model found")
        return True
    else:
        print("  ✗ Trained model NOT found")
        print("    Run: python ner/train.py")
        return False


def main():
    """Run all checks."""
    print("=" * 50)
    print("Recipe NER Project Setup Verification")
    print("=" * 50)
    
    # Change to script directory
    script_dir = Path(__file__).parent
    import os
    os.chdir(script_dir)
    
    all_ok = True
    
    # Check dependencies
    missing_deps = check_dependencies()
    if missing_deps:
        all_ok = False
        print(f"\n  Install missing packages: pip install {' '.join(missing_deps)}")
    
    # Check spaCy model
    if not check_spacy_model():
        all_ok = False
    
    # Check files
    missing_files = check_files()
    if missing_files:
        all_ok = False
    
    # Check trained model
    model_exists = check_model()
    if not model_exists:
        print("\n  Note: Model will be created after training")
    
    print("\n" + "=" * 50)
    if all_ok and model_exists:
        print("✓ All checks passed! Project is ready to use.")
    elif all_ok:
        print("✓ Setup complete! Train the model with: python ner/train.py")
    else:
        print("✗ Some checks failed. Please fix the issues above.")
    print("=" * 50)
    
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())

