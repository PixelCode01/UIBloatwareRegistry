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
    print_colored $BLUE "Oppo Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.finshell.fin:FinShell Pay
com.heytap.market:App Market
com.heytap.browser:Browser
com.heytap.cloud:HeyTap Cloud
com.heytap.themestore:Theme Store
com.heytap.pictorial:Lock screen magazine
com.heytap.speechassist:Breeno voice assistant
com.nearme.gamecenter:Game Center
com.coloros.gamespaceui:Game Space
com.coloros.childrenspace:Kid Space
com.coloros.video:Video player
com.oppo.music:Music
com.oppo.quicksearchbox:Global search
com.coloros.smartsidebar:Smart Sidebar
com.coloros.ocrscanner:Scanner
com.oplus.games:Games
com.heytap.openid:HeyTap OpenID (ad identifier)
com.facebook.appmanager:Facebook App Manager
com.facebook.services:Facebook Services
com.facebook.system:Facebook App Installer
"

CAUTION_PACKAGES="
com.heytap.usercenter:HeyTap account
com.coloros.compass2:Compass
com.coloros.soundrecorder:Sound Recorder
com.coloros.filemanager:File Manager
com.coloros.assistantscreen:Smart Assistant screen
com.coloros.backuprestore:Backup & Restore
com.coloros.oshare:OShare
com.coloros.calculator:Calculator
com.coloros.floatassistant:Assistive Ball
com.coloros.phonemanager:Phone Manager
com.nearme.statistics.rom:ColorOS usage statistics
"

DANGEROUS_PACKAGES="
com.coloros.weather2:Weather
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