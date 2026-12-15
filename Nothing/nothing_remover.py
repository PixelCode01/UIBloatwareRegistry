import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class NothingRemover(BloatwareRemover):
    """Nothing-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Nothing', 'Nothing/nothing_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Nothing bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "nothing_safe": [
                    {"name": "com.nothing.camera", "description": "Nothing Camera (if using alternative)", "risk": "safe"},
                    {"name": "com.nothing.launcher", "description": "Nothing Launcher (if using alternative)", "risk": "caution"},
                    {"name": "com.nothing.weather", "description": "Nothing Weather", "risk": "safe"},
                ],
                "nothing_caution": [
                    {"name": "com.nothing.smartcenter", "description": "Nothing Smart Center", "risk": "caution"},
                ],
                "google_safe": [
                    {"name": "com.google.android.apps.docs", "description": "Google Drive", "risk": "safe"},
                    {"name": "com.google.android.apps.photos", "description": "Google Photos", "risk": "safe"},
                    {"name": "com.google.android.apps.youtube.music", "description": "YouTube Music", "risk": "safe"},
                    {"name": "com.google.android.music", "description": "Google Play Music", "risk": "safe"},
                    {"name": "com.google.android.videos", "description": "Google Play Movies", "risk": "safe"},
                    {"name": "com.google.android.youtube", "description": "YouTube", "risk": "safe"},
                    {"name": "com.google.android.keep", "description": "Google Keep", "risk": "safe"},
                    {"name": "com.google.ar.lens", "description": "Google Lens", "risk": "safe"},
                    {"name": "com.google.android.apps.wellbeing", "description": "Digital Wellbeing", "risk": "caution"},
                ],
                "google_caution": [
                    {"name": "com.google.android.apps.maps", "description": "Google Maps", "risk": "caution"},
                    {"name": "com.google.android.gm", "description": "Gmail", "risk": "caution"},
                    {"name": "com.google.android.googlequicksearchbox", "description": "Google Search", "risk": "caution"},
                    {"name": "com.google.android.inputmethod.latin", "description": "Gboard", "risk": "caution"},
                    {"name": "com.google.android.calendar", "description": "Google Calendar", "risk": "caution"},
                ],
                "google_dangerous": [
                    {"name": "com.google.android.gms", "description": "Google Play Services", "risk": "dangerous"},
                    {"name": "com.google.android.gsf", "description": "Google Services Framework", "risk": "dangerous"},
                    {"name": "com.google.android.tts", "description": "Text-to-speech", "risk": "dangerous"},
                ],
                "android_safe": [
                    {"name": "com.android.bips", "description": "Built-in Print Service", "risk": "caution"},
                    {"name": "com.android.bookmarkprovider", "description": "Bookmark Provider", "risk": "caution"},
                    {"name": "com.android.printspooler", "description": "Print Spooler", "risk": "caution"},
                    {"name": "com.android.wallpaperbackup", "description": "Wallpaper Backup", "risk": "safe"},
                    {"name": "com.android.wallpapercropper", "description": "Wallpaper Cropper", "risk": "safe"},
                ],
                "android_caution": [
                    {"name": "com.android.chrome", "description": "Chrome Browser", "risk": "caution"},
                    {"name": "com.android.mms.service", "description": "MMS Service", "risk": "caution"},
                ],
                "android_dangerous": [
                    {"name": "com.android.cellbroadcastreceiver", "description": "Emergency Alerts", "risk": "dangerous"},
                    {"name": "com.android.emergency", "description": "Emergency Information", "risk": "dangerous"},
                ],
                "third_party_safe": [
                    {"name": "com.facebook.katana", "description": "Facebook (if pre-installed)", "risk": "safe"},
                    {"name": "com.facebook.orca", "description": "Facebook Messenger (if pre-installed)", "risk": "safe"},
                    {"name": "com.instagram.android", "description": "Instagram (if pre-installed)", "risk": "safe"},
                    {"name": "com.netflix.mediaclient", "description": "Netflix (if pre-installed)", "risk": "safe"},
                    {"name": "com.spotify.music", "description": "Spotify (if pre-installed)", "risk": "safe"},
                    {"name": "com.twitter.android", "description": "Twitter (if pre-installed)", "risk": "safe"},
                ],
                "nothing_apps": [
                    {"name": "com.nothing.soundrecorder", "description": "Sound recorder", "risk": "caution"},
                    {"name": "com.nothing.experimental", "description": "Nothing experimental features", "risk": "safe"},
                    {"name": "com.nothing.applocker", "description": "App locker", "risk": "safe"},
                    {"name": "com.nothing.cardservice", "description": "Card service", "risk": "caution"},
                ],
                "telemetry": [
                    {"name": "com.nothing.experience", "description": "Experience/feedback program", "risk": "safe"},
                    {"name": "com.nothing.logkit", "description": "Log collection", "risk": "safe"},
                ],
            }
        }

def main():
    remover = NothingRemover()
    
    print("Nothing Bloatware Removal Tool")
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