import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class AsusRemover(BloatwareRemover):
    """Asus-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Asus', 'Asus/asus_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Asus bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "zen_ui": [
                    {"name": "com.asus.launcher", "description": "ZenUI launcher", "risk": "caution"},
                    {"name": "com.asus.mobilemanager", "description": "Mobile Manager optimizer", "risk": "caution"},
                    {"name": "com.asus.filemanager", "description": "Asus File Manager", "risk": "safe"},
                ],
                "preloads": [
                    {"name": "com.facebook.katana", "description": "Facebook client", "risk": "safe"},
                    {"name": "com.instagram.android", "description": "Instagram client", "risk": "safe"},
                    {"name": "com.netflix.partner.activation", "description": "Netflix activation", "risk": "caution"},
                ],
                "asus_apps": [
                    {"name": "com.asus.tips", "description": "Tips", "risk": "safe"},
                    {"name": "com.asus.ia.asusapp", "description": "MyASUS", "risk": "safe"},
                    {"name": "com.asus.weathertime", "description": "Weather & clock widget", "risk": "safe"},
                    {"name": "com.asus.calculator", "description": "Calculator", "risk": "safe"},
                    {"name": "com.asus.soundrecorder", "description": "Sound recorder", "risk": "safe"},
                    {"name": "com.asus.screenrecorder", "description": "Screen recorder", "risk": "caution"},
                    {"name": "com.asus.livedemoservice", "description": "Retail demo service", "risk": "safe"},
                    {"name": "com.asus.easylauncher", "description": "Easy Mode launcher", "risk": "safe"},
                    {"name": "com.asus.zenmotion", "description": "ZenMotion gestures", "risk": "safe"},
                    {"name": "com.asus.smartreading", "description": "Smart reading", "risk": "safe"},
                    {"name": "com.asus.openbeta2", "description": "Beta program", "risk": "safe"},
                    {"name": "com.asus.gallery", "description": "Gallery", "risk": "safe"},
                    {"name": "com.asus.deskclock", "description": "Clock", "risk": "caution"},
                    {"name": "com.asus.imagesearch", "description": "Image search", "risk": "safe"},
                    {"name": "com.asus.taskwidget", "description": "Task widget", "risk": "safe"},
                ],
                "telemetry": [
                    {"name": "com.asus.userfeedback", "description": "MyASUS feedback", "risk": "safe"},
                    {"name": "com.asus.loguploader", "description": "Log uploader", "risk": "safe"},
                    {"name": "com.asus.loguploaderproxy", "description": "Log uploader proxy", "risk": "safe"},
                ],
            }
        }

def main():
    remover = AsusRemover()
    
    print("Asus Bloatware Removal Tool")
    print("1. Interactive removal (recommended)")
    print("2. List all apps and select what to remove")
    print("3. Manually remove by package or app name")
    print("4. Remove all configured packages")
    print("5. Exit")
    
    choice = input("Select option (1-5): ").strip()
    
    if choice == '1':
        remover.interactive_removal()
    elif choice == '2':
        print("This will list all installed applications on your device.")
        if input("Continue? (y/n): ").lower() == 'y':
            remover.list_all_apps_removal()
    elif choice == '3':
        remover.manual_package_removal()
    elif choice == '4':
        if input("This will remove ALL configured packages. Continue? (y/n): ").lower() == 'y':
            remover.remove_packages()
    elif choice == '5':
        print("Exiting...")
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()