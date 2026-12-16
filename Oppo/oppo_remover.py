import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class OppoRemover(BloatwareRemover):
    """Oppo-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Oppo', 'Oppo/oppo_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Oppo bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "system_apps": [
                    {"name": "com.finshell.fin", "description": "FinShell Pay", "risk": "safe"},
                    {"name": "com.heytap.market", "description": "App Market", "risk": "safe"},
                    {"name": "com.heytap.browser", "description": "Browser", "risk": "safe"},
                    {"name": "com.heytap.cloud", "description": "HeyTap Cloud", "risk": "safe"},
                    {"name": "com.heytap.themestore", "description": "Theme Store", "risk": "safe"},
                    {"name": "com.heytap.pictorial", "description": "Lock screen magazine", "risk": "safe"},
                    {"name": "com.heytap.speechassist", "description": "Breeno voice assistant", "risk": "safe"},
                    {"name": "com.heytap.usercenter", "description": "HeyTap account", "risk": "caution"},
                    {"name": "com.nearme.gamecenter", "description": "Game Center", "risk": "safe"},
                    {"name": "com.coloros.compass2", "description": "Compass", "risk": "caution"},
                    {"name": "com.coloros.soundrecorder", "description": "Sound Recorder", "risk": "caution"},
                    {"name": "com.coloros.filemanager", "description": "File Manager", "risk": "caution"},
                    {"name": "com.coloros.gamespaceui", "description": "Game Space", "risk": "safe"},
                    {"name": "com.coloros.childrenspace", "description": "Kid Space", "risk": "safe"},
                    {"name": "com.coloros.assistantscreen", "description": "Smart Assistant screen", "risk": "caution"},
                    {"name": "com.coloros.backuprestore", "description": "Backup & Restore", "risk": "caution"},
                    {"name": "com.coloros.oshare", "description": "OShare", "risk": "caution"},
                    {"name": "com.coloros.calculator", "description": "Calculator", "risk": "caution"},
                    {"name": "com.coloros.weather2", "description": "Weather", "risk": "dangerous"},
                    {"name": "com.coloros.video", "description": "Video player", "risk": "safe"},
                    {"name": "com.oppo.music", "description": "Music", "risk": "safe"},
                    {"name": "com.oppo.quicksearchbox", "description": "Global search", "risk": "safe"},
                    {"name": "com.coloros.smartsidebar", "description": "Smart Sidebar", "risk": "safe"},
                    {"name": "com.coloros.floatassistant", "description": "Assistive Ball", "risk": "caution"},
                    {"name": "com.coloros.ocrscanner", "description": "Scanner", "risk": "safe"},
                    {"name": "com.coloros.phonemanager", "description": "Phone Manager", "risk": "caution"},
                    {"name": "com.oplus.games", "description": "Games", "risk": "safe"},
                ],
                "telemetry": [
                    {"name": "com.heytap.openid", "description": "HeyTap OpenID (ad identifier)", "risk": "safe"},
                    {"name": "com.nearme.statistics.rom", "description": "ColorOS usage statistics", "risk": "caution"},
                ],
                "third_party": [
                    {"name": "com.facebook.appmanager", "description": "Facebook App Manager", "risk": "safe"},
                    {"name": "com.facebook.services", "description": "Facebook Services", "risk": "safe"},
                    {"name": "com.facebook.system", "description": "Facebook App Installer", "risk": "safe"},
                ],
            }
        }

def main():
    remover = OppoRemover()
    
    print("Oppo Bloatware Removal Tool")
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