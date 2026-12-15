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
    print_colored $BLUE "Realme Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.android.calllogbackup:Call log backup service
com.android.providers.partnerbookmarks:Chrome bookmarks
com.android.wallpaperbackup:Wallpaper backup service
com.caf.fmradio:FM Radio application
com.coloros.avastofferwall:Avast promotional content
com.coloros.childrenspace:Kids Space mode
com.coloros.compass2:Compass application
com.coloros.focusmode:Focus Mode for productivity
com.coloros.gamespace:Game Space
com.coloros.gamespaceui:Game Space UI
com.coloros.healthcheck:Device health checker
com.coloros.ocrscanner:OCR text scanner
com.coloros.oppomultiapp:App cloning feature
com.coloros.phonenoareainquire:Phone number area inquiry
com.coloros.safesdkproxy:Phone Cleaner (contains tracking)
com.coloros.sauhelper:SAU helper service
com.coloros.sceneservice:Scene recognition service
com.coloros.screenrecorder:Screen recording app
com.coloros.smartdrive:Smart drive service
com.coloros.speechassist:Voice assistant
com.coloros.translate.engine:Translation service
com.coloros.video:Video player
com.coloros.wallet:Digital wallet
com.coloros.widget.smallweather:Weather widget
com.facebook.appmanager:Facebook App Manager
com.facebook.services:Facebook Services
com.facebook.system:Facebook System Service
com.google.android.apps.docs:Google Drive
com.google.android.apps.magazines:Google News
com.google.android.apps.photos:Google Photos
com.google.android.apps.tachyon:Google Duo
com.google.android.apps.youtube.music:YouTube Music
com.google.android.feedback:Google Feedback
com.google.android.keep:Google Keep
com.google.android.music:Google Play Music
com.google.android.videos:Google Play Movies & TV
com.google.android.youtube:YouTube
com.google.ar.core:Google Play Services for AR
"

CAUTION_PACKAGES="
com.android.bips:Built-in Print Service
com.android.bookmarkprovider:Browser bookmark storage
com.android.printspooler:Mobile printing service
com.android.sharedstoragebackup:Shared storage backup
com.android.chrome:Google Chrome browser
com.android.mms:SMS/MMS messaging
com.android.mms.service:SMS/MMS service
com.coloros.activation:Device activation service
com.coloros.athena:System optimization service
com.coloros.oshare:Oppo Share file sharing
com.coloros.wifibackuprestore:WiFi backup service
com.coloros.appmanager:App Manager
com.coloros.assistantscreen:Smart Assistant
com.coloros.backuprestore:Clone Phone backup
com.coloros.calculator:Calculator app
com.coloros.encryption:Encryption service
com.coloros.filemanager:File Manager
com.coloros.floatassistant:Floating assistant
com.coloros.phonemanager:Phone Manager
com.coloros.securepay:Secure payment service
com.coloros.soundrecorder:Voice recorder
com.google.android.apps.restore:Google Restore
com.google.android.apps.wellbeing:Digital Wellbeing
com.google.android.apps.maps:Google Maps
com.google.android.calendar:Google Calendar
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search Widget
com.google.android.inputmethod.latin:Gboard keyboard
"

DANGEROUS_PACKAGES="
com.android.statementservice:Digital asset links
com.android.cellbroadcastreceiver:Emergency alerts system
com.android.cellbroadcastreceiver.overlay.common:Emergency alerts overlay
com.android.stk:SIM Toolkit (required for carrier services)
com.coloros.bootreg:Boot registration service
com.coloros.pictorial:Pictorial wallpapers
com.google.android.marvin.talkback:Accessibility service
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