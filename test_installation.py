#!/usr/bin/env python3
"""
Test script to verify installation and dependencies
"""

import sys
import importlib

def test_imports():
    """Test if all required modules can be imported"""
    required_modules = [
        'asyncio',
        'aiohttp',
        'selenium',
        'fake_useragent',
        'anticaptchaofficial',
        'uvloop',
        'aiohttp_proxy'
    ]
    
    print("Testing module imports...")
    failed_imports = []
    
    for module in required_modules:
        try:
            importlib.import_module(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        print("Please install missing dependencies:")
        print("pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All required modules imported successfully!")
        return True

def test_main_script():
    """Test if the main script can be imported"""
    try:
        print("\nTesting main script import...")
        import advanced_eharmony_bypass
        print("✅ Main script imported successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to import main script: {e}")
        return False

def test_database():
    """Test database creation"""
    try:
        print("\nTesting database creation...")
        import sqlite3
        conn = sqlite3.connect(":memory:")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS test_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT UNIQUE NOT NULL,
                email TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()
        print("✅ Database operations successful!")
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔍 Advanced eHarmony Bypass - Installation Test")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_main_script,
        test_database
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Installation is complete.")
        print("\nNext steps:")
        print("1. Copy config_template.json to config.json")
        print("2. Edit config.json with your settings")
        print("3. Run: python advanced_eharmony_bypass.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
