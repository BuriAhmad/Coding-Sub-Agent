#!/usr/bin/env python3
"""Quick setup verification script."""

import sys
from pathlib import Path

def check_setup():
    """Verify project setup."""
    print("🔍 Verifying Coding Sub-Agent Setup...\n")
    
    errors = []
    warnings = []
    
    # Check required files
    required_files = [
        "agent.py",
        "tools.py",
        "config.py",
        "system_prompt.txt",
        "tools_schema.json",
        "requirements.txt",
        ".env.example"
    ]
    
    for file in required_files:
        if not Path(file).exists():
            errors.append(f"Missing required file: {file}")
        else:
            print(f"✅ {file}")
    
    # Check directories
    required_dirs = [
        "workspace/scripts",
        "workspace/outputs",
        "workspace/logs",
        "tests"
    ]
    
    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            errors.append(f"Missing directory: {dir_path}")
        else:
            print(f"✅ {dir_path}/")
    
    # Check .env file
    if not Path(".env").exists():
        warnings.append("No .env file found. Copy .env.example to .env and add your API key.")
    else:
        print(f"✅ .env")
    
    # Try importing dependencies
    print("\n📦 Checking dependencies...")
    try:
        import langchain
        print(f"✅ langchain ({langchain.__version__})")
    except ImportError:
        errors.append("langchain not installed")
    
    try:
        import langchain_google_genai
        print(f"✅ langchain_google_genai")
    except ImportError:
        errors.append("langchain_google_genai not installed")
    
    try:
        import google.generativeai
        print(f"✅ google-generativeai")
    except ImportError:
        errors.append("google-generativeai not installed")
    
    try:
        import dotenv
        print(f"✅ python-dotenv")
    except ImportError:
        errors.append("python-dotenv not installed")
    
    # Summary
    print("\n" + "=" * 50)
    if errors:
        print("❌ SETUP INCOMPLETE\n")
        print("Errors:")
        for error in errors:
            print(f"  • {error}")
        print("\nRun: pip install -r requirements.txt")
    else:
        print("✅ SETUP COMPLETE!")
    
    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print(f"  ⚠️  {warning}")
    
    if not errors:
        print("\n🚀 Ready to run: python agent.py")
    
    print("=" * 50)
    
    return len(errors) == 0

if __name__ == "__main__":
    success = check_setup()
    sys.exit(0 if success else 1)
