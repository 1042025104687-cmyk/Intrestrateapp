"""
Theme Demo Script for Interest Rate App

This script demonstrates the available themes and settings features.
"""

import json

def display_available_themes():
    themes = {
        'default': 'Default Light - Clean, professional light theme',
        'dark': 'Dark Theme - Easy on the eyes for low-light environments',
        'blue': 'Blue Theme - Calm and professional blue color scheme',
        'green': 'Green Theme - Fresh and natural green color palette',
        'purple': 'Purple Theme - Creative and modern purple styling'
    }
    
    print("🎨 Available Themes in Interest Rate App:")
    print("=" * 50)
    
    for key, description in themes.items():
        print(f"• {key.upper()}: {description}")
    
    print("\n📋 Settings Features:")
    print("=" * 50)
    print("• Theme Selection: Choose from 5 different color schemes")
    print("• Interest Rate: Configure default interest rate (0-100%)")
    print("• Font Settings: Customize font family and size")
    print("• Reset to Defaults: Restore all settings to original values")
    print("• Export Settings: Save your configuration to a JSON file")
    
    print("\n🔧 How to Use:")
    print("=" * 50)
    print("1. Open the Interest Rate App")
    print("2. Click on the 'Settings' tab")
    print("3. Choose your preferred theme from the theme buttons")
    print("4. Adjust interest rate and font settings as needed")
    print("5. Use 'Save' buttons to apply changes")
    print("6. Export your settings for backup or sharing")

if __name__ == "__main__":
    display_available_themes()