#!/usr/bin/env python3
"""
Simple launcher for the Bybit Trading Bot
Works on Windows, Linux, and macOS
"""
import sys
import subprocess
import os

def main():
    """Launch the trading bot"""
    print("=" * 50)
    print("   Bybit Trading Bot - Launcher")
    print("=" * 50)
    print()
    
    # Check if config exists
    if not os.path.exists("config/config.json"):
        print("⚠️  Warning: config/config.json not found")
        
        if os.path.exists("config/config.example.json"):
            print("Creating config.json from example...")
            import shutil
            shutil.copy("config/config.example.json", "config/config.json")
            print("✅ config.json created")
            print()
            print("⚠️  IMPORTANT: Edit config/config.json with your API keys!")
            print("Press Enter to continue or Ctrl+C to exit...")
            input()
        else:
            print("❌ Error: config.example.json not found")
            sys.exit(1)
    
    # Run the bot
    try:
        python_cmd = sys.executable
        bot_script = os.path.join("src", "runner.py")
        
        print(f"Starting bot with: {python_cmd}")
        print()
        
        subprocess.run([python_cmd, bot_script])
        
    except KeyboardInterrupt:
        print("\n\nBot stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()