#!/usr/bin/env python3
"""
Setup checker for Bybit Trading Bot
Verifies that everything is configured correctly
"""
import sys
import os
import json

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 50)
    print(f"  {text}")
    print("=" * 50)

def check_mark(condition):
    """Return check or cross mark"""
    return "✅" if condition else "❌"

def check_python_version():
    """Check Python version"""
    print("\n📌 Checking Python Version...")
    version = sys.version_info
    is_ok = version.major == 3 and version.minor >= 8
    
    print(f"{check_mark(is_ok)} Python {version.major}.{version.minor}.{version.micro}")
    
    if not is_ok:
        print("   ⚠️  Python 3.8+ required")
        return False
    return True

def check_dependencies():
    """Check if required packages are installed"""
    print("\n📌 Checking Dependencies...")
    
    required_packages = [
        'ccxt',
        'pandas',
        'numpy',
        'ta',
        'scipy',
        'telegram',
        'apscheduler',
        'requests',
        'aiohttp'
    ]
    
    all_ok = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT INSTALLED")
            all_ok = False
    
    if not all_ok:
        print("\n💡 To install missing packages:")
        print("   pip install -r requirements.txt")
    
    return all_ok

def check_directory_structure():
    """Check if directory structure is correct"""
    print("\n📌 Checking Directory Structure...")
    
    required_dirs = [
        'src',
        'config'
    ]
    
    required_files = [
        'src/__init__.py',
        'src/runner.py',
        'src/trading_bot.py',
        'src/exchange.py',
        'src/strategy.py',
        'requirements.txt'
    ]
    
    all_ok = True
    
    for directory in required_dirs:
        exists = os.path.isdir(directory)
        print(f"{check_mark(exists)} Directory: {directory}")
        if not exists:
            all_ok = False
    
    for file in required_files:
        exists = os.path.isfile(file)
        print(f"{check_mark(exists)} File: {file}")
        if not exists:
            all_ok = False
    
    return all_ok

def check_config():
    """Check configuration file"""
    print("\n📌 Checking Configuration...")
    
    config_path = 'config/config.json'
    
    if not os.path.exists(config_path):
        print(f"❌ {config_path} not found")
        print("\n💡 Create it from example:")
        print("   cp config/config.example.json config/config.json")
        return False
    
    print(f"✅ {config_path} exists")
    
    try:
        with open(config_path) as f:
            config = json.load(f)
        
        print("✅ Valid JSON format")
        
        # Check required fields
        required_fields = {
            'bybit': ['api_key', 'api_secret', 'testnet'],
            'trading': ['paper_trading', 'symbols', 'timeframes'],
            'strategy': ['ema_fast', 'ema_medium', 'ema_slow'],
        }
        
        all_ok = True
        for section, fields in required_fields.items():
            if section not in config:
                print(f"❌ Missing section: {section}")
                all_ok = False
                continue
            
            for field in fields:
                if field not in config[section]:
                    print(f"❌ Missing field: {section}.{field}")
                    all_ok = False
        
        # Check if API keys are configured
        if config['bybit']['api_key'] == 'YOUR_API_KEY_HERE':
            print("⚠️  API Key not configured (still using placeholder)")
            print("   Edit config/config.json with your Bybit API credentials")
        else:
            print("✅ API Key configured")
        
        # Check modes
        print(f"\n📊 Current Configuration:")
        print(f"   Paper Trading: {config['trading']['paper_trading']}")
        print(f"   Testnet: {config['bybit']['testnet']}")
        print(f"   Symbols: {', '.join(config['trading']['symbols'])}")
        print(f"   Timeframes: {', '.join(config['trading']['timeframes'])}")
        
        # Warnings
        if not config['trading']['paper_trading']:
            print("\n⚠️  WARNING: Paper trading is DISABLED!")
            print("   Real trades will be executed!")
        
        if not config['bybit']['testnet']:
            print("\n⚠️  WARNING: Testnet is DISABLED!")
            print("   Using REAL Bybit account!")
        
        return all_ok
        
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in config file: {e}")
        return False
    except Exception as e:
        print(f"❌ Error reading config: {e}")
        return False

def check_syntax():
    """Check Python syntax in all files"""
    print("\n📌 Checking Python Syntax...")
    
    import py_compile
    
    python_files = []
    for root, dirs, files in os.walk('src'):
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    all_ok = True
    for file in python_files:
        try:
            py_compile.compile(file, doraise=True)
            print(f"✅ {file}")
        except py_compile.PyCompileError as e:
            print(f"❌ {file} - SYNTAX ERROR")
            print(f"   {e}")
            all_ok = False
    
    return all_ok

def main():
    """Main setup checker"""
    print_header("Bybit Trading Bot - Setup Checker")
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Directory Structure", check_directory_structure),
        ("Configuration", check_config),
        ("Python Syntax", check_syntax),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ Error during {name} check: {e}")
            results[name] = False
    
    # Summary
    print_header("Summary")
    
    all_passed = all(results.values())
    
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        mark = check_mark(passed)
        print(f"{mark} {name}: {status}")
    
    print("\n" + "=" * 50)
    
    if all_passed:
        print("\n🎉 All checks passed!")
        print("\nYou're ready to start the bot:")
        print("  ./start.sh")
        print("  or")
        print("  python run.py")
    else:
        print("\n⚠️  Some checks failed!")
        print("\nPlease fix the issues above before running the bot.")
        print("See INSTALL.md for detailed installation instructions.")
    
    print("\n" + "=" * 50 + "\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())