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
    print_colored $BLUE "Google Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.google.android.apps.videos:Google TV
com.google.android.apps.podcasts:Google Podcasts
com.google.android.apps.tachyon:Google Meet
com.google.ar.lens:Google Lens
com.google.android.apps.docs.editors.docs:Google Docs editor
com.google.android.apps.docs.editors.sheets:Google Sheets
com.google.android.apps.docs.editors.slides:Google Slides
com.google.android.apps.fitness:Google Fit
com.google.android.apps.kids.familylink:Family Link
com.google.android.apps.subscriptions.red:Google One
com.google.android.apps.tips:Pixel Tips
com.google.android.apps.chromecast.app:Google Home
com.google.android.apps.walletnfcrel:Google Wallet
com.google.android.apps.nbu.files:Files by Google
com.google.android.apps.pixel.support:Pixel support
com.google.android.apps.santatracker:Santa Tracker
com.google.android.apps.cultural:Arts & Culture
com.google.android.apps.dynamite:Google Chat
com.google.android.apps.weather:Weather
"

CAUTION_PACKAGES="
com.google.android.apps.wellbeing:Digital Wellbeing suite
com.google.android.apps.pixelmigrate:Pixel data transfer tool
com.google.android.apps.youtube.music:YouTube Music
com.google.android.apps.books:Google Play Books
com.google.android.apps.magazines:Google News
com.google.android.apps.meetings:Google Meet
com.google.android.apps.tasks:Google Tasks
com.google.android.apps.translate:Google Translate
com.google.android.apps.youtube.kids:YouTube Kids
com.google.android.apps.recorder:Recorder
com.google.android.apps.safetyhub:Personal Safety
com.google.android.apps.maps:Google Maps
com.google.android.apps.photos:Google Photos
"

DANGEROUS_PACKAGES="
com.google.android.apps.turbo:Google Pixel Adaptive Battery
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