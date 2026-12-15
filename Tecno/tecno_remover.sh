#!/system/bin/sh
# Auto-generated from packages_registry.json

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_colored() {
    local color=$1
    local text=$2
    printf "${color}${text}${NC}\n"
}

print_header() {
    echo "=================================================="
    print_colored $BLUE "Tecno Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
net.bat.store:BAT Store application
com.gallery20:Gallery 2.0 app
com.transsion.aivoiceassistant:AI Voice Assistant
com.talpa.hibrowser:Hi Browser
com.zaz.translate:Translation service
com.transsion.letswitch:Phone switching tool
com.transsion.healthlife:Health and fitness app
com.transsion.notebook:Note-taking app
com.transsion.scanningrecharger:Scanning recharger
com.transsion.magicshow:Magic show app
com.rlk.weathers:Weather application
cn.wps.moffice_eng:WPS Office
com.talpa.share:File sharing service
com.transsion.tecnospot:Tecno Spot service
com.transsnet.store:Transsnet Store
com.transsion.filemanagerx:File Manager X
com.google.android.apps.docs:Google Drive
com.google.android.apps.photos:Google Photos
com.google.android.apps.youtube.music:YouTube Music
com.google.android.music:Google Play Music
com.google.android.videos:Google Play Movies
com.google.android.youtube:YouTube
com.google.android.keep:Google Keep
com.google.android.apps.tachyon:Google Duo
com.google.ar.lens:Google Lens
com.facebook.katana:Facebook app
com.facebook.orca:Facebook Messenger
com.whatsapp:WhatsApp (if pre-installed)
com.instagram.android:Instagram
com.twitter.android:Twitter
com.netflix.mediaclient:Netflix
com.spotify.music:Spotify
com.opera.browser:Opera Browser
com.opera.mini.native:Opera Mini
com.transsion.carlcare:Carlcare (service centre app)
com.transsion.childmode:Kids mode
com.transsion.datatransfer:Phone clone / data transfer
com.transsion.health:Health
com.transsion.hiparty:HiParty
com.transsion.magazineservice.hios:Lock screen magazine (HiOS)
com.transsion.magazineservice.xos:Lock screen magazine (XOS)
com.transsion.manualguide:User manual
com.transsion.phonemaster:Phone Master (cleaner)
com.transsion.plat.appupdate:App updater
com.transsion.tips:Tips
com.transsion.wezone:WeZone
com.transsion.aiwallpaper:AI wallpaper
com.transsion.avatar:Avatar
com.transsion.beezedit:Video editor
com.transsion.iotservice:IoT service
com.transsion.statisticalsales:Sales statistics
com.transsion.stasticalsales:Sales statistics (old)
com.transsion.teop:Usage statistics
com.transsion.uxdetector:UX detector
"

CAUTION_PACKAGES="
com.transsion.calculator:Calculator app
com.transsion.calendar:Calendar application
com.transsion.deskclock:Clock and alarm app
com.transsion.soundrecorder:Sound recorder
com.google.android.apps.maps:Google Maps
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search
com.google.android.inputmethod.latin:Gboard
com.google.android.calendar:Google Calendar
com.mediatek.mtklogger:System logger
com.transsion.fmradio:FM Radio
com.transsion.smartmessage:Smart message
"

DANGEROUS_PACKAGES="
com.google.android.gms:Google Play Services
com.google.android.gsf:Google Services Framework
com.google.android.tts:Text-to-speech
com.mediatek.ims:IMS service for calls
com.mediatek.telephony:Telephony service
"

remove_packages() {
    local packages="$1"
    local category="$2"
    print_colored $BLUE "Removing $category packages..."
    echo "$packages" | while IFS=':'  read -r package desc; do
        if [ -n "$package" ] && [ "$package" != "" ]; then
            echo "Removing: $desc ($package)"
            pm uninstall --user 0 "$package" 2>/dev/null
            if [ $? -eq 0 ]; then
                print_colored $GREEN "Uninstalled: $package"
            else
                pm disable-user --user 0 "$package" 2>/dev/null
                if [ $? -eq 0 ]; then
                    print_colored $YELLOW "Disabled: $package"
                else
                    print_colored $RED "Failed: $package"
                fi
            fi
        fi
    done
    echo ""
}

interactive_removal() {
    print_colored $BLUE "=== INTERACTIVE PACKAGE REMOVAL ==="
    echo ""
    read -p "Remove SAFE packages? (y/n): " choice
    if [ "$choice" = "y" ] || [ "$choice" = "Y" ]; then
        remove_packages "$SAFE_PACKAGES" "SAFE"
    fi
    read -p "Remove CAUTION packages? (y/n): " choice
    if [ "$choice" = "y" ] || [ "$choice" = "Y" ]; then
        remove_packages "$CAUTION_PACKAGES" "CAUTION"
    fi
    read -p "Remove DANGEROUS packages? (y/n): " choice
    if [ "$choice" = "y" ] || [ "$choice" = "Y" ]; then
        print_colored $RED "WARNING: This may break device functionality!"
        read -p "Are you sure? (yes/no): " confirm
        if [ "$confirm" = "yes" ]; then
            remove_packages "$DANGEROUS_PACKAGES" "DANGEROUS"
        fi
    fi
}

main() {
    print_header
    interactive_removal
}

main