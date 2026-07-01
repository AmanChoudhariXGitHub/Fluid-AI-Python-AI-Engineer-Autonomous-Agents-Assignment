#!/usr/bin/env python3
"""
Verification script to check if the Autonomous AI Agent is properly set up.
Run this before starting the application.
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()
from pathlib import Path

def print_status(message: str, status: bool):
    """Print status message with colored indicator."""
    symbol = "✓" if status else "✗"
    color = "\033[92m" if status else "\033[91m"
    reset = "\033[0m"
    print(f"{color}{symbol}{reset} {message}")
    return status

def verify_environment():
    """Verify environment setup."""
    print("\n" + "="*60)
    print("ENVIRONMENT VERIFICATION")
    print("="*60)
    
    all_good = True
    
    # Check Python version
    python_version = sys.version_info
    py_ok = print_status(
        f"Python {python_version.major}.{python_version.minor} "
        f"(requires 3.9+)",
        python_version >= (3, 9)
    )
    all_good &= py_ok
    
    # Check .env file
    env_exists = os.path.exists(".env")
    print_status(".env file exists", env_exists)
    if not env_exists:
        all_good = False
    
    # Check API key
    if env_exists:
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        api_key_ok = api_key and not api_key.endswith("here")
        print_status(f"GROQ_API_KEY configured", api_key_ok)
        if not api_key_ok:
            print("  → Edit .env file and set your actual Groq API key")
            all_good = False
    
    return all_good

def verify_dependencies():
    """Verify required packages are installed."""
    print("\n" + "="*60)
    print("DEPENDENCY VERIFICATION")
    print("="*60)
    
    all_good = True
    
    required_packages = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("pydantic", "Pydantic"),
        ("groq", "Groq"),
        ("docx", "python-docx"),
        ("dotenv", "python-dotenv"),
    ]
    
    for package, display_name in required_packages:
        try:
            __import__(package)
            print_status(f"{display_name} installed", True)
        except ImportError:
            print_status(f"{display_name} installed", False)
            all_good = False
    
    return all_good

def verify_project_structure():
    """Verify project folder structure."""
    print("\n" + "="*60)
    print("PROJECT STRUCTURE VERIFICATION")
    print("="*60)
    
    all_good = True
    
    required_dirs = [
        "agent",
        "tools",
        "models",
        "prompts",
        "outputs",
    ]
    
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        exists = dir_path.is_dir()
        print_status(f"Directory: {dir_name}/", exists)
        all_good &= exists
    
    required_files = [
        "app.py",
        "agent/llm.py",
        "agent/planner.py",
        "agent/executor.py",
        "agent/reflection.py",
        "tools/word_generator.py",
        "tools/knowledge_base.py",
        "models/schemas.py",
        "prompts/planner.txt",
        "prompts/executor.txt",
        "prompts/reflection.txt",
        "requirements.txt",
        "README.md",
    ]
    
    for file_name in required_files:
        file_path = Path(file_name)
        exists = file_path.is_file()
        print_status(f"File: {file_name}", exists)
        all_good &= exists
    
    return all_good

def verify_code_syntax():
    """Verify Python files can be imported."""
    print("\n" + "="*60)
    print("CODE SYNTAX VERIFICATION")
    print("="*60)
    
    all_good = True
    
    python_files = [
        "app",
        "agent.llm",
        "agent.planner",
        "agent.executor",
        "agent.reflection",
        "tools.word_generator",
        "tools.knowledge_base",
        "models.schemas",
    ]
    
    for module_name in python_files:
        try:
            __import__(module_name)
            print_status(f"Module: {module_name}", True)
        except Exception as e:
            print_status(f"Module: {module_name}", False)
            print(f"  Error: {str(e)}")
            all_good = False
    
    return all_good

def main():
    """Run all verification checks."""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "AUTONOMOUS AI AGENT - VERIFICATION".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    results = []
    
    # Run all verifications
    results.append(("Environment", verify_environment()))
    results.append(("Dependencies", verify_dependencies()))
    results.append(("Project Structure", verify_project_structure()))
    results.append(("Code Syntax", verify_code_syntax()))
    
    # Summary
    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)
    
    for name, passed in results:
        print_status(f"{name}: {'PASS' if passed else 'FAIL'}", passed)
    
    all_passed = all(passed for _, passed in results)
    
    print("\n" + "="*60)
    if all_passed:
        print("\n✓ All checks passed! You are ready to run the agent.\n")
        print("Start the server with:")
        print("  uvicorn app:app --reload\n")
        return 0
    else:
        print("\n✗ Some checks failed. Please review the errors above.\n")
        print("Common fixes:")
        print("  1. Run: pip install -r requirements.txt")
        print("  2. Edit .env and set your GROQ_API_KEY")
        print("  3. Ensure you're in the autonomous-agent directory\n")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
