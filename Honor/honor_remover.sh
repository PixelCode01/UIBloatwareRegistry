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
    print_colored $BLUE "Honor Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.hihonor.appmarket:Honor AppGallery
com.hihonor.calculator:Honor Calculator
com.hihonor.camera:Honor Camera (if using alternative)
com.hihonor.compass:Compass app
com.hihonor.filemanager:File Manager
com.hihonor.gameassistant:Game Assistant
com.hihonor.notepad:Notepad
com.hihonor.screenrecorder:Screen Recorder
com.hihonor.search:Honor Search
com.hihonor.android.chr:User Experience Program
com.hihonor.android.thememanager:Theme Manager
com.hihonor.motionservice:Motion service
com.hihonor.nearby:Honor Share
com.google.android.apps.docs:Google Drive
com.google.android.apps.photos:Google Photos
com.google.android.music:Google Play Music
com.google.android.videos:Google Play Movies
com.google.android.youtube:YouTube
com.facebook.katana:Facebook
com.facebook.orca:Facebook Messenger
com.instagram.android:Instagram
com.netflix.mediaclient:Netflix
com.spotify.music:Spotify
com.twitter.android:Twitter
com.whatsapp:WhatsApp (if pre-installed)
com.booking:Booking.com
com.tripadvisor.tripadvisor:TripAdvisor
"

CAUTION_PACKAGES="
com.hihonor.android.launcher:Honor Launcher
com.hihonor.contacts:Contacts app
com.hihonor.deskclock:Clock app
com.hihonor.powergenie:Power Genie
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search
"

DANGEROUS_PACKAGES="
com.hihonor.systemserver:System Server
com.hihonor.systemmanager:System Manager
com.google.android.gms:Google Play Services (if present)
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