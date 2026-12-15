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
    print_colored $BLUE "Nothing Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.nothing.camera:Nothing Camera (if using alternative)
com.nothing.weather:Nothing Weather
com.google.android.apps.docs:Google Drive
com.google.android.apps.photos:Google Photos
com.google.android.apps.youtube.music:YouTube Music
com.google.android.music:Google Play Music
com.google.android.videos:Google Play Movies
com.google.android.youtube:YouTube
com.google.android.keep:Google Keep
com.google.ar.lens:Google Lens
com.android.wallpaperbackup:Wallpaper Backup
com.android.wallpapercropper:Wallpaper Cropper
com.facebook.katana:Facebook (if pre-installed)
com.facebook.orca:Facebook Messenger (if pre-installed)
com.instagram.android:Instagram (if pre-installed)
com.netflix.mediaclient:Netflix (if pre-installed)
com.spotify.music:Spotify (if pre-installed)
com.twitter.android:Twitter (if pre-installed)
com.nothing.experimental:Nothing experimental features
com.nothing.applocker:App locker
com.nothing.experience:Experience/feedback program
com.nothing.logkit:Log collection
"

CAUTION_PACKAGES="
com.nothing.launcher:Nothing Launcher (if using alternative)
com.nothing.smartcenter:Nothing Smart Center
com.google.android.apps.wellbeing:Digital Wellbeing
com.google.android.apps.maps:Google Maps
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search
com.google.android.inputmethod.latin:Gboard
com.google.android.calendar:Google Calendar
com.android.bips:Built-in Print Service
com.android.bookmarkprovider:Bookmark Provider
com.android.printspooler:Print Spooler
com.android.chrome:Chrome Browser
com.android.mms.service:MMS Service
com.nothing.soundrecorder:Sound recorder
com.nothing.cardservice:Card service
"

DANGEROUS_PACKAGES="
com.google.android.gms:Google Play Services
com.google.android.gsf:Google Services Framework
com.google.android.tts:Text-to-speech
com.android.cellbroadcastreceiver:Emergency Alerts
com.android.emergency:Emergency Information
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