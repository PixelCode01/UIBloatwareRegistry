import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class SamsungRemover(BloatwareRemover):
    """Samsung-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Samsung', 'Samsung/samsung_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Samsung bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "bixby": [
                    {"name": "com.samsung.android.bixby.wakeup", "description": "Bixby wake up service", "risk": "safe"},
                    {"name": "com.samsung.android.app.spage", "description": "Bixby homepage launcher", "risk": "safe"},
                    {"name": "com.samsung.android.app.routines", "description": "Bixby Routines", "risk": "caution"},
                    {"name": "com.samsung.android.bixby.service", "description": "Bixby features", "risk": "safe"},
                    {"name": "com.samsung.android.visionintelligence", "description": "Bixby Vision", "risk": "safe"},
                    {"name": "com.samsung.android.bixby.agent", "description": "Bixby Voice", "risk": "safe"},
                    {"name": "com.samsung.android.bixbyvision.framework", "description": "Bixby Vision framework", "risk": "safe"},
                    {"name": "com.samsung.android.bbc.bbcagent", "description": "Bixby BBC agent", "risk": "safe"},
                ],
                "samsung_apps": [
                    {"name": "com.samsung.android.messaging", "description": "Samsung Messages", "risk": "caution"},
                    {"name": "com.sec.android.app.sbrowser", "description": "Samsung Internet", "risk": "caution"},
                    {"name": "com.samsung.android.email.provider", "description": "Samsung Email", "risk": "safe"},
                    {"name": "com.samsung.android.calendar", "description": "Samsung Calendar", "risk": "caution"},
                    {"name": "com.sec.android.app.voicenote", "description": "Voice Recorder", "risk": "safe"},
                    {"name": "com.sec.android.app.popupcalculator", "description": "Samsung Calculator", "risk": "caution"},
                    {"name": "com.samsung.android.game.gamehome", "description": "Game Launcher", "risk": "safe"},
                    {"name": "com.samsung.android.game.gametools", "description": "Game Booster / Game Tools", "risk": "safe"},
                    {"name": "com.samsung.android.ardrawing", "description": "AR Doodle", "risk": "safe"},
                    {"name": "com.samsung.android.aremoji", "description": "AR Emoji", "risk": "safe"},
                    {"name": "com.samsung.android.arzone", "description": "AR Zone", "risk": "safe"},
                    {"name": "com.samsung.android.app.tips", "description": "Samsung Tips", "risk": "safe"},
                    {"name": "com.samsung.android.kidsinstaller", "description": "Samsung Kids installer", "risk": "safe"},
                    {"name": "com.samsung.android.app.watchmanagerstub", "description": "Galaxy Wearable stub", "risk": "safe"},
                    {"name": "com.samsung.android.forest", "description": "Digital Wellbeing (Samsung)", "risk": "caution"},
                    {"name": "com.samsung.android.svoiceime", "description": "Samsung voice input", "risk": "safe"},
                    {"name": "com.samsung.android.app.reminder", "description": "Samsung Reminder", "risk": "safe"},
                    {"name": "com.samsung.android.service.peoplestripe", "description": "Edge panel: People", "risk": "safe"},
                    {"name": "com.samsung.android.app.appsedge", "description": "Edge panel: Apps", "risk": "caution"},
                    {"name": "com.samsung.android.app.taskedge", "description": "Edge panel: Tasks", "risk": "safe"},
                    {"name": "com.samsung.android.dynamiclock", "description": "Dynamic Lock Screen", "risk": "caution"},
                    {"name": "com.samsung.android.stickercenter", "description": "Sticker Center", "risk": "safe"},
                    {"name": "com.samsung.android.livestickers", "description": "Live stickers", "risk": "safe"},
                    {"name": "com.samsung.android.smartmirroring", "description": "Smart View", "risk": "caution"},
                    {"name": "com.samsung.android.app.notes", "description": "Samsung Notes", "risk": "safe"},
                    {"name": "com.samsung.android.themestore", "description": "Galaxy Themes", "risk": "caution"},
                    {"name": "com.sec.android.app.samsungapps", "description": "Galaxy Store", "risk": "dangerous"},
                    {"name": "com.sec.android.easyMover", "description": "Smart Switch", "risk": "safe"},
                ],
                "samsung_services": [
                    {"name": "com.samsung.android.scloud", "description": "Samsung Cloud", "risk": "safe"},
                    {"name": "com.samsung.android.oneconnect", "description": "SmartThings", "risk": "safe"},
                    {"name": "com.samsung.android.voc", "description": "Samsung Members", "risk": "safe"},
                    {"name": "com.samsung.ecomm.global", "description": "Samsung Shop", "risk": "safe"},
                    {"name": "com.samsung.android.spay", "description": "Samsung Pay", "risk": "dangerous"},
                    {"name": "com.samsung.android.samsungpass", "description": "Samsung Pass", "risk": "caution"},
                    {"name": "com.samsung.android.mateagent", "description": "Galaxy Friends", "risk": "safe"},
                    {"name": "com.samsung.android.privateshare", "description": "Private Share", "risk": "safe"},
                    {"name": "com.samsung.android.coldwalletservice", "description": "Blockchain Keystore", "risk": "safe"},
                    {"name": "com.samsung.android.ipsgeofence", "description": "Visit In (geofencing)", "risk": "safe"},
                    {"name": "com.samsung.android.beaconmanager", "description": "Beacon manager", "risk": "safe"},
                    {"name": "com.samsung.android.easysetup", "description": "Easy setup (SmartThings pairing)", "risk": "safe"},
                    {"name": "com.samsung.android.service.stplatform", "description": "SmartThings platform", "risk": "safe"},
                    {"name": "com.samsung.knox.securefolder", "description": "Secure Folder", "risk": "safe"},
                    {"name": "com.samsung.android.fmm", "description": "Find My Mobile", "risk": "safe"},
                ],
                "carrier_bloat": [
                    {"name": "com.vzw.hss.myverizon", "description": "My Verizon", "risk": "safe"},
                    {"name": "com.att.myWireless", "description": "myAT&T", "risk": "safe"},
                    {"name": "com.samsung.vvm", "description": "Visual Voicemail", "risk": "caution"},
                ],
                "google_apps": [
                    {"name": "com.google.android.apps.docs", "description": "Google Docs", "risk": "safe"},
                    {"name": "com.google.android.apps.maps", "description": "Google Maps", "risk": "caution"},
                    {"name": "com.google.android.apps.photos", "description": "Google Photos", "risk": "safe"},
                    {"name": "com.google.android.gm", "description": "Gmail", "risk": "caution"},
                    {"name": "com.google.android.music", "description": "Google Play Music", "risk": "safe"},
                    {"name": "com.google.android.youtube", "description": "YouTube", "risk": "caution"},
                ],
                "telemetry": [
                    {"name": "com.samsung.android.rubin.app", "description": "Customization Service (usage tracking)", "risk": "safe"},
                    {"name": "com.samsung.android.dqagent", "description": "Device quality agent", "risk": "caution"},
                ],
                "third_party": [
                    {"name": "com.facebook.appmanager", "description": "Facebook App Manager", "risk": "safe"},
                    {"name": "com.facebook.services", "description": "Facebook Services", "risk": "safe"},
                    {"name": "com.facebook.system", "description": "Facebook App Installer", "risk": "safe"},
                    {"name": "com.facebook.katana", "description": "Facebook", "risk": "safe"},
                    {"name": "com.microsoft.skydrive", "description": "OneDrive", "risk": "safe"},
                    {"name": "com.microsoft.office.officehubrow", "description": "Microsoft 365 (Office)", "risk": "safe"},
                    {"name": "com.linkedin.android", "description": "LinkedIn", "risk": "safe"},
                    {"name": "com.netflix.mediaclient", "description": "Netflix", "risk": "safe"},
                    {"name": "com.netflix.partner.activation", "description": "Netflix partner activation", "risk": "safe"},
                    {"name": "com.spotify.music", "description": "Spotify", "risk": "safe"},
                ],
            }
        }

def main():
    remover = SamsungRemover()
    
    print("Samsung Bloatware Removal Tool")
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