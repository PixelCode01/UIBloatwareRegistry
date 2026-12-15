import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class XiaomiRemover(BloatwareRemover):
    """Xiaomi-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Xiaomi', 'Xiaomi/xiaomi_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Xiaomi bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "miui_apps": [
                    {"name": "com.mi.android.globalFileexplorer", "description": "Mi File Manager", "risk": "caution"},
                    {"name": "com.mi.android.globallauncher", "description": "Mi Launcher", "risk": "dangerous"},
                    {"name": "com.mi.android.globalpersonalassistant", "description": "Mi Assistant", "risk": "safe"},
                    {"name": "com.mi.globalTrendNews", "description": "Mi News", "risk": "safe"},
                    {"name": "com.mi.health", "description": "Mi Health", "risk": "safe"},
                    {"name": "com.miui.hybrid", "description": "Quick Apps", "risk": "safe"},
                    {"name": "com.miui.hybrid.accessory", "description": "Quick Apps accessory", "risk": "safe"},
                    {"name": "com.miui.yellowpage", "description": "Yellow Pages", "risk": "safe"},
                    {"name": "com.miui.cleaner", "description": "Cleaner", "risk": "safe"},
                    {"name": "com.miui.videoplayer", "description": "Mi Video", "risk": "safe"},
                    {"name": "com.miui.player", "description": "Mi Music", "risk": "safe"},
                    {"name": "com.mi.globalbrowser", "description": "Mi Browser", "risk": "safe"},
                    {"name": "com.miui.weather2", "description": "Weather", "risk": "safe"},
                    {"name": "com.xiaomi.mipicks", "description": "GetApps", "risk": "safe"},
                    {"name": "com.xiaomi.glgm", "description": "Games", "risk": "safe"},
                    {"name": "com.miui.compass", "description": "Compass", "risk": "safe"},
                    {"name": "com.miui.fm", "description": "FM Radio", "risk": "safe"},
                    {"name": "com.miui.notes", "description": "Notes", "risk": "safe"},
                    {"name": "com.miui.calculator", "description": "Calculator", "risk": "safe"},
                    {"name": "com.miui.screenrecorder", "description": "Screen recorder", "risk": "safe"},
                    {"name": "com.miui.android.fashiongallery", "description": "Wallpaper Carousel", "risk": "safe"},
                    {"name": "com.mi.globalminusscreen", "description": "App Vault", "risk": "safe"},
                    {"name": "com.miui.miservice", "description": "Services & feedback", "risk": "safe"},
                    {"name": "com.xiaomi.payment", "description": "Mi Pay", "risk": "safe"},
                    {"name": "com.mipay.wallet.in", "description": "Mi Pay (India)", "risk": "safe"},
                    {"name": "com.miui.cloudservice", "description": "Xiaomi Cloud", "risk": "safe"},
                    {"name": "com.miui.cloudbackup", "description": "Xiaomi Cloud backup", "risk": "safe"},
                    {"name": "com.milink.service", "description": "MiLink (casting)", "risk": "caution"},
                    {"name": "com.miui.touchassistant", "description": "Quick Ball", "risk": "safe"},
                    {"name": "com.xiaomi.midrop", "description": "ShareMe", "risk": "safe"},
                    {"name": "com.miui.huanji", "description": "Mi Mover", "risk": "safe"},
                    {"name": "com.xiaomi.scanner", "description": "Scanner", "risk": "safe"},
                    {"name": "com.duokan.phone.remotecontroller", "description": "Mi Remote", "risk": "safe"},
                    {"name": "com.miui.backup", "description": "Backup", "risk": "safe"},
                    {"name": "com.xiaomi.discover", "description": "System apps updater", "risk": "dangerous"},
                ],
                "google_apps": [
                    {"name": "com.google.android.apps.docs", "description": "Google Docs", "risk": "safe"},
                    {"name": "com.google.android.apps.maps", "description": "Google Maps", "risk": "caution"},
                    {"name": "com.google.android.apps.photos", "description": "Google Photos", "risk": "safe"},
                    {"name": "com.google.android.apps.meetings", "description": "Google Meet", "risk": "safe"},
                    {"name": "com.google.android.gm", "description": "Gmail", "risk": "caution"},
                    {"name": "com.google.android.music", "description": "Google Play Music", "risk": "safe"},
                    {"name": "com.google.android.youtube", "description": "YouTube", "risk": "caution"},
                ],
                "telemetry": [
                    {"name": "com.miui.analytics", "description": "MIUI Analytics", "risk": "safe"},
                    {"name": "com.miui.msa.global", "description": "MIUI System Ads", "risk": "safe"},
                    {"name": "com.miui.daemon", "description": "MIUI daemon (usage stats)", "risk": "safe"},
                    {"name": "com.xiaomi.joyose", "description": "Joyose (cloud config / analytics)", "risk": "dangerous"},
                    {"name": "com.miui.bugreport", "description": "Bug report", "risk": "safe"},
                ],
                "third_party": [
                    {"name": "com.facebook.appmanager", "description": "Facebook App Manager", "risk": "safe"},
                    {"name": "com.facebook.services", "description": "Facebook Services", "risk": "safe"},
                    {"name": "com.facebook.system", "description": "Facebook App Installer", "risk": "safe"},
                    {"name": "com.facebook.katana", "description": "Facebook", "risk": "safe"},
                    {"name": "com.netflix.partner.activation", "description": "Netflix partner activation", "risk": "safe"},
                ],
            }
        }

def main():
    remover = XiaomiRemover()
    
    print("Xiaomi Bloatware Removal Tool")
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