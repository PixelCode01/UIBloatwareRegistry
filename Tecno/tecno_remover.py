import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class TecnoRemover(BloatwareRemover):
    """Tecno-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Tecno', 'Tecno/tecno_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Tecno bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "tecno_safe": [
                    {"name": "net.bat.store", "description": "BAT Store application", "risk": "safe"},
                    {"name": "com.gallery20", "description": "Gallery 2.0 app", "risk": "safe"},
                    {"name": "com.transsion.aivoiceassistant", "description": "AI Voice Assistant", "risk": "safe"},
                    {"name": "com.talpa.hibrowser", "description": "Hi Browser", "risk": "safe"},
                    {"name": "com.zaz.translate", "description": "Translation service", "risk": "safe"},
                    {"name": "com.transsion.letswitch", "description": "Phone switching tool", "risk": "safe"},
                    {"name": "com.transsion.healthlife", "description": "Health and fitness app", "risk": "safe"},
                    {"name": "com.transsion.notebook", "description": "Note-taking app", "risk": "safe"},
                    {"name": "com.transsion.scanningrecharger", "description": "Scanning recharger", "risk": "safe"},
                    {"name": "com.transsion.magicshow", "description": "Magic show app", "risk": "safe"},
                    {"name": "com.rlk.weathers", "description": "Weather application", "risk": "safe"},
                    {"name": "cn.wps.moffice_eng", "description": "WPS Office", "risk": "safe"},
                    {"name": "com.talpa.share", "description": "File sharing service", "risk": "safe"},
                    {"name": "com.transsion.tecnospot", "description": "Tecno Spot service", "risk": "safe"},
                    {"name": "com.transsnet.store", "description": "Transsnet Store", "risk": "safe"},
                    {"name": "com.transsion.filemanagerx", "description": "File Manager X", "risk": "safe"},
                ],
                "tecno_caution": [
                    {"name": "com.transsion.calculator", "description": "Calculator app", "risk": "caution"},
                    {"name": "com.transsion.calendar", "description": "Calendar application", "risk": "caution"},
                    {"name": "com.transsion.deskclock", "description": "Clock and alarm app", "risk": "caution"},
                    {"name": "com.transsion.soundrecorder", "description": "Sound recorder", "risk": "caution"},
                ],
                "google_safe": [
                    {"name": "com.google.android.apps.docs", "description": "Google Drive", "risk": "safe"},
                    {"name": "com.google.android.apps.photos", "description": "Google Photos", "risk": "safe"},
                    {"name": "com.google.android.apps.youtube.music", "description": "YouTube Music", "risk": "safe"},
                    {"name": "com.google.android.music", "description": "Google Play Music", "risk": "safe"},
                    {"name": "com.google.android.videos", "description": "Google Play Movies", "risk": "safe"},
                    {"name": "com.google.android.youtube", "description": "YouTube", "risk": "safe"},
                    {"name": "com.google.android.keep", "description": "Google Keep", "risk": "safe"},
                    {"name": "com.google.android.apps.tachyon", "description": "Google Duo", "risk": "safe"},
                    {"name": "com.google.ar.lens", "description": "Google Lens", "risk": "safe"},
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
                "mediatek_caution": [
                    {"name": "com.mediatek.mtklogger", "description": "System logger", "risk": "caution"},
                ],
                "mediatek_dangerous": [
                    {"name": "com.mediatek.ims", "description": "IMS service for calls", "risk": "dangerous"},
                    {"name": "com.mediatek.telephony", "description": "Telephony service", "risk": "dangerous"},
                ],
                "third_party_safe": [
                    {"name": "com.facebook.katana", "description": "Facebook app", "risk": "safe"},
                    {"name": "com.facebook.orca", "description": "Facebook Messenger", "risk": "safe"},
                    {"name": "com.whatsapp", "description": "WhatsApp (if pre-installed)", "risk": "safe"},
                    {"name": "com.instagram.android", "description": "Instagram", "risk": "safe"},
                    {"name": "com.twitter.android", "description": "Twitter", "risk": "safe"},
                    {"name": "com.netflix.mediaclient", "description": "Netflix", "risk": "safe"},
                    {"name": "com.spotify.music", "description": "Spotify", "risk": "safe"},
                    {"name": "com.opera.browser", "description": "Opera Browser", "risk": "safe"},
                    {"name": "com.opera.mini.native", "description": "Opera Mini", "risk": "safe"},
                ],
                "transsion_apps": [
                    {"name": "com.transsion.carlcare", "description": "Carlcare (service centre app)", "risk": "safe"},
                    {"name": "com.transsion.childmode", "description": "Kids mode", "risk": "safe"},
                    {"name": "com.transsion.datatransfer", "description": "Phone clone / data transfer", "risk": "safe"},
                    {"name": "com.transsion.fmradio", "description": "FM Radio", "risk": "caution"},
                    {"name": "com.transsion.health", "description": "Health", "risk": "safe"},
                    {"name": "com.transsion.hiparty", "description": "HiParty", "risk": "safe"},
                    {"name": "com.transsion.magazineservice.hios", "description": "Lock screen magazine (HiOS)", "risk": "safe"},
                    {"name": "com.transsion.magazineservice.xos", "description": "Lock screen magazine (XOS)", "risk": "safe"},
                    {"name": "com.transsion.manualguide", "description": "User manual", "risk": "safe"},
                    {"name": "com.transsion.phonemaster", "description": "Phone Master (cleaner)", "risk": "safe"},
                    {"name": "com.transsion.plat.appupdate", "description": "App updater", "risk": "safe"},
                    {"name": "com.transsion.smartmessage", "description": "Smart message", "risk": "caution"},
                    {"name": "com.transsion.tips", "description": "Tips", "risk": "safe"},
                    {"name": "com.transsion.wezone", "description": "WeZone", "risk": "safe"},
                    {"name": "com.transsion.aiwallpaper", "description": "AI wallpaper", "risk": "safe"},
                    {"name": "com.transsion.avatar", "description": "Avatar", "risk": "safe"},
                    {"name": "com.transsion.beezedit", "description": "Video editor", "risk": "safe"},
                    {"name": "com.transsion.iotservice", "description": "IoT service", "risk": "safe"},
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
    remover = TecnoRemover()
    
    print("Tecno Bloatware Removal Tool")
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