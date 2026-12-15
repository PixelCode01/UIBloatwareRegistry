import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class LenovoRemover(BloatwareRemover):
    """Lenovo-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Lenovo', 'Lenovo/lenovo_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Lenovo bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "lenovo_suite": [
                    {"name": "com.lenovo.anyshare.gps", "description": "SHAREit file transfer", "risk": "safe"},
                ],
                "lenovo_apps": [
                    {"name": "com.lenovo.leos.appstore", "description": "Lenovo App Store", "risk": "safe"},
                    {"name": "com.lenovo.leos.cloud.sync", "description": "Lenovo cloud sync", "risk": "safe"},
                    {"name": "com.lenovo.levoice.caption", "description": "Live captions (Lenovo)", "risk": "safe"},
                    {"name": "com.lenovo.levoice_agent", "description": "Lenovo voice assistant", "risk": "safe"},
                    {"name": "com.lenovo.levoice_notes", "description": "Voice notes", "risk": "safe"},
                    {"name": "com.lenovo.weathercenter", "description": "Weather", "risk": "safe"},
                    {"name": "com.zui.browser", "description": "ZUI Browser", "risk": "safe"},
                    {"name": "com.zui.weather", "description": "ZUI Weather", "risk": "caution"},
                    {"name": "com.zui.wallet", "description": "Wallet", "risk": "safe"},
                    {"name": "com.zui.game.service", "description": "Game service", "risk": "safe"},
                    {"name": "com.zui.filemanager", "description": "File Manager", "risk": "caution"},
                    {"name": "com.zui.gallery", "description": "Gallery", "risk": "safe"},
                    {"name": "com.zui.deskclock", "description": "Clock", "risk": "caution"},
                    {"name": "com.zui.tassistent", "description": "Tablet assistant", "risk": "safe"},
                    {"name": "com.zui.continuity", "description": "Cross-device continuity", "risk": "safe"},
                    {"name": "com.zui.antitheft", "description": "Anti-theft", "risk": "safe"},
                    {"name": "com.zui.davdroid", "description": "CalDAV/CardDAV sync", "risk": "safe"},
                ],
                "telemetry": [
                    {"name": "com.zui.bugtogo", "description": "Bug report tool", "risk": "safe"},
                    {"name": "com.zui.userexperience", "description": "User experience program", "risk": "safe"},
                    {"name": "com.zui.xlog", "description": "System log collector", "risk": "safe"},
                ],
            }
        }

def main():
    remover = LenovoRemover()
    
    print("Lenovo Bloatware Removal Tool")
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