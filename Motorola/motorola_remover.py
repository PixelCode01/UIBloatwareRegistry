import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class MotorolaRemover(BloatwareRemover):
    """Motorola-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Motorola', 'Motorola/motorola_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Motorola bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "motorola_safe": [
                    {"name": "com.motorola.camera3", "description": "Motorola Camera (if using alternative)", "risk": "safe"},
                    {"name": "com.motorola.ccc.notification", "description": "CCC Notification", "risk": "safe"},
                    {"name": "com.motorola.demo", "description": "Demo mode", "risk": "safe"},
                    {"name": "com.motorola.faceunlock", "description": "Face Unlock", "risk": "safe"},
                    {"name": "com.motorola.gamemode", "description": "Game Mode", "risk": "safe"},
                    {"name": "com.motorola.help", "description": "Motorola Help", "risk": "safe"},
                    {"name": "com.motorola.launcher3", "description": "Motorola Launcher (if using alternative)", "risk": "caution"},
                    {"name": "com.motorola.moto", "description": "Moto app", "risk": "safe"},
                    {"name": "com.motorola.motocare", "description": "Moto Care", "risk": "safe"},
                    {"name": "com.motorola.motodisplay", "description": "Moto Display", "risk": "safe"},
                    {"name": "com.motorola.personalize", "description": "Moto Personalize", "risk": "safe"},
                    {"name": "com.motorola.timeweatherwidget", "description": "Time Weather Widget", "risk": "safe"},
                    {"name": "com.motorola.actions", "description": "Moto Actions", "risk": "safe"},
                    {"name": "com.motorola.dolby.dolbyui", "description": "Dolby Audio", "risk": "safe"},
                    {"name": "com.motorola.omadm.service", "description": "OMA DM Service", "risk": "safe"},
                ],
                "motorola_caution": [
                    {"name": "com.motorola.motocare.internal", "description": "Moto Care Internal", "risk": "caution"},
                    {"name": "com.motorola.motosignature.app", "description": "Moto Signature", "risk": "caution"},
                    {"name": "com.motorola.ccc.ota", "description": "OTA Updates", "risk": "caution"},
                ],
                "motorola_dangerous": [
                    {"name": "com.motorola.android.providers.settings", "description": "Settings provider", "risk": "dangerous"},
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
                ],
                "google_caution": [
                    {"name": "com.google.android.apps.maps", "description": "Google Maps", "risk": "caution"},
                    {"name": "com.google.android.gm", "description": "Gmail", "risk": "caution"},
                    {"name": "com.google.android.googlequicksearchbox", "description": "Google Search", "risk": "caution"},
                    {"name": "com.google.android.inputmethod.latin", "description": "Gboard", "risk": "caution"},
                ],
                "google_dangerous": [
                    {"name": "com.google.android.gms", "description": "Google Play Services", "risk": "dangerous"},
                    {"name": "com.google.android.gsf", "description": "Google Services Framework", "risk": "dangerous"},
                    {"name": "com.google.android.tts", "description": "Text-to-speech", "risk": "dangerous"},
                ],
                "carrier_verizon": [
                    {"name": "com.verizon.mips.services", "description": "Verizon Services", "risk": "safe"},
                    {"name": "com.verizon.obdm", "description": "Verizon Device Management", "risk": "caution"},
                    {"name": "com.verizon.services", "description": "Verizon Services", "risk": "safe"},
                    {"name": "com.vzw.apnlib", "description": "Verizon APN Library", "risk": "caution"},
                    {"name": "com.vzw.hss.myverizon", "description": "My Verizon", "risk": "safe"},
                    {"name": "com.vcast.mediamanager", "description": "Verizon Media Manager", "risk": "safe"},
                ],
                "carrier_att": [
                    {"name": "com.att.android.attsmartwifi", "description": "AT&T Smart Wi-Fi", "risk": "safe"},
                    {"name": "com.att.dh", "description": "AT&T Device Help", "risk": "safe"},
                    {"name": "com.att.dtv.shaderemote", "description": "AT&T TV Remote", "risk": "safe"},
                    {"name": "com.att.myWireless", "description": "myAT&T", "risk": "safe"},
                    {"name": "com.att.tv", "description": "AT&T TV", "risk": "safe"},
                ],
                "third_party_safe": [
                    {"name": "com.facebook.katana", "description": "Facebook", "risk": "safe"},
                    {"name": "com.facebook.orca", "description": "Facebook Messenger", "risk": "safe"},
                    {"name": "com.facebook.services", "description": "Facebook Services", "risk": "safe"},
                    {"name": "com.facebook.system", "description": "Facebook System", "risk": "safe"},
                    {"name": "com.instagram.android", "description": "Instagram", "risk": "safe"},
                    {"name": "com.netflix.mediaclient", "description": "Netflix", "risk": "safe"},
                    {"name": "com.spotify.music", "description": "Spotify", "risk": "safe"},
                    {"name": "com.twitter.android", "description": "Twitter", "risk": "safe"},
                    {"name": "com.amazon.mShop.android.shopping", "description": "Amazon Shopping", "risk": "safe"},
                    {"name": "com.amazon.mp3", "description": "Amazon Music", "risk": "safe"},
                    {"name": "com.amazon.venezia", "description": "Amazon Prime Video", "risk": "safe"},
                    {"name": "com.audible.application", "description": "Audible", "risk": "safe"},
                    {"name": "com.microsoft.office.excel", "description": "Microsoft Excel", "risk": "safe"},
                    {"name": "com.microsoft.office.powerpoint", "description": "Microsoft PowerPoint", "risk": "safe"},
                    {"name": "com.microsoft.office.word", "description": "Microsoft Word", "risk": "safe"},
                    {"name": "com.microsoft.skydrive", "description": "OneDrive", "risk": "safe"},
                    {"name": "com.skype.raider", "description": "Skype", "risk": "safe"},
                ],
                "motorola_apps": [
                    {"name": "com.motorola.android.fmradio", "description": "FM Radio", "risk": "safe"},
                    {"name": "com.motorola.fmplayer", "description": "FM Radio player", "risk": "caution"},
                    {"name": "com.motorola.audiorecorder", "description": "Audio recorder", "risk": "caution"},
                    {"name": "com.motorola.email", "description": "Motorola Email", "risk": "safe"},
                    {"name": "com.motorola.mototour", "description": "Moto tour", "risk": "safe"},
                    {"name": "com.motorola.genie", "description": "Moto help", "risk": "safe"},
                    {"name": "com.motorola.discovery", "description": "Moto app discovery", "risk": "safe"},
                    {"name": "com.motorola.spaces", "description": "Moto Spaces", "risk": "safe"},
                    {"name": "com.motorola.securevault", "description": "Secure folder", "risk": "caution"},
                    {"name": "com.motorola.photoeditor", "description": "Photo editor", "risk": "caution"},
                    {"name": "com.motorola.screenshoteditor", "description": "Screenshot editor", "risk": "caution"},
                    {"name": "com.motorola.mobiledesktop", "description": "Ready For desktop", "risk": "safe"},
                    {"name": "com.motorola.demo.env", "description": "Retail demo", "risk": "safe"},
                    {"name": "com.motorola.brapps", "description": "Brazil preloaded apps", "risk": "caution"},
                    {"name": "com.motorola.handwritingcalculator", "description": "Handwriting calculator", "risk": "safe"},
                    {"name": "com.motorola.livewallpaper3", "description": "Live wallpapers", "risk": "safe"},
                ],
                "telemetry": [
                    {"name": "com.motorola.bug2go", "description": "Bug2Go (bug reports)", "risk": "safe"},
                    {"name": "com.motorola.iqimotmetrics", "description": "IQI metrics", "risk": "safe"},
                    {"name": "com.motorola.lifetimedata", "description": "Lifetime data stats", "risk": "safe"},
                    {"name": "com.motorola.wifi.motowifimetrics", "description": "Wi-Fi metrics", "risk": "safe"},
                ],
            }
        }

def main():
    remover = MotorolaRemover()
    
    print("Motorola Bloatware Removal Tool")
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