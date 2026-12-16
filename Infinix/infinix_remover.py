import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class InfinixRemover(BloatwareRemover):
    """Infinix-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Infinix', 'Infinix/infinix_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Infinix bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "xos_suite": [
                    {"name": "com.transsion.smartpanel", "description": "Smart panel overlay", "risk": "caution"},
                ],
                "preloads": [
                    {"name": "com.infinix.xshare", "description": "XShare transfer", "risk": "safe"},
                    {"name": "com.transsion.phoenix", "description": "Phoenix browser", "risk": "caution"},
                ],
                "ads": [
                    {"name": "com.transsion.calculator", "description": "Palm Calculator", "risk": "caution"},
                ],
                "transsion_apps": [
                    {"name": "com.transsion.aivoiceassistant", "description": "AI voice assistant", "risk": "safe"},
                    {"name": "com.transsion.carlcare", "description": "Carlcare (service centre app)", "risk": "safe"},
                    {"name": "com.transsion.childmode", "description": "Kids mode", "risk": "safe"},
                    {"name": "com.transsion.datatransfer", "description": "Phone clone / data transfer", "risk": "safe"},
                    {"name": "com.transsion.fmradio", "description": "FM Radio", "risk": "caution"},
                    {"name": "com.transsion.health", "description": "Health", "risk": "safe"},
                    {"name": "com.transsion.healthlife", "description": "Health Life", "risk": "safe"},
                    {"name": "com.transsion.hiparty", "description": "HiParty", "risk": "safe"},
                    {"name": "com.transsion.magazineservice.hios", "description": "Lock screen magazine (HiOS)", "risk": "safe"},
                    {"name": "com.transsion.magazineservice.xos", "description": "Lock screen magazine (XOS)", "risk": "safe"},
                    {"name": "com.transsion.manualguide", "description": "User manual", "risk": "safe"},
                    {"name": "com.transsion.phonemaster", "description": "Phone Master (cleaner)", "risk": "safe"},
                    {"name": "com.transsion.plat.appupdate", "description": "App updater", "risk": "safe"},
                    {"name": "com.transsion.smartmessage", "description": "Smart message", "risk": "caution"},
                    {"name": "com.transsion.soundrecorder", "description": "Sound recorder", "risk": "caution"},
                    {"name": "com.transsion.tips", "description": "Tips", "risk": "safe"},
                    {"name": "com.transsion.wezone", "description": "WeZone", "risk": "safe"},
                    {"name": "com.transsion.aiwallpaper", "description": "AI wallpaper", "risk": "safe"},
                    {"name": "com.transsion.avatar", "description": "Avatar", "risk": "safe"},
                    {"name": "com.transsion.beezedit", "description": "Video editor", "risk": "safe"},
                    {"name": "com.transsion.notebook", "description": "Notes", "risk": "safe"},
                    {"name": "com.transsion.calendar", "description": "Calendar", "risk": "caution"},
                    {"name": "com.transsion.iotservice", "description": "IoT service", "risk": "safe"},
                    {"name": "com.transsion.letswitch", "description": "LetSwitch (data transfer)", "risk": "safe"},
                    {"name": "com.transsion.infinix.xclub", "description": "XClub (Infinix community)", "risk": "safe"},
                ],
                "telemetry": [
                    {"name": "com.transsion.statisticalsales", "description": "Sales statistics", "risk": "safe"},
                    {"name": "com.transsion.stasticalsales", "description": "Sales statistics (old)", "risk": "safe"},
                    {"name": "com.transsion.teop", "description": "Usage statistics", "risk": "safe"},
                    {"name": "com.transsion.uxdetector", "description": "UX detector", "risk": "safe"},
                ],
            }
        }

def main():
    remover = InfinixRemover()
    
    print("Infinix Bloatware Removal Tool")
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