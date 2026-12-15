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
    print_colored $BLUE "Infinix Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.infinix.xshare:XShare transfer
com.transsion.calculator:Palm Calculator
com.transsion.aivoiceassistant:AI voice assistant
com.transsion.carlcare:Carlcare (service centre app)
com.transsion.childmode:Kids mode
com.transsion.datatransfer:Phone clone / data transfer
com.transsion.health:Health
com.transsion.healthlife:Health Life
com.transsion.hiparty:HiParty
com.transsion.magazineservice.hios:Lock screen magazine (HiOS)
com.transsion.magazineservice.xos:Lock screen magazine (XOS)
com.transsion.manualguide:User manual
com.transsion.phonemaster:Phone Master (cleaner)
com.transsion.plat.appupdate:App updater
com.transsion.soundrecorder:Sound recorder
com.transsion.tips:Tips
com.transsion.wezone:WeZone
com.transsion.aiwallpaper:AI wallpaper
com.transsion.avatar:Avatar
com.transsion.beezedit:Video editor
com.transsion.notebook:Notes
com.transsion.iotservice:IoT service
com.transsion.letswitch:LetSwitch (data transfer)
com.transsion.infinix.xclub:XClub (Infinix community)
com.transsion.statisticalsales:Sales statistics
com.transsion.stasticalsales:Sales statistics (old)
com.transsion.teop:Usage statistics
com.transsion.uxdetector:UX detector
"

CAUTION_PACKAGES="
com.transsion.smartpanel:Smart panel overlay
com.transsion.phoenix:Phoenix browser
com.transsion.fmradio:FM Radio
com.transsion.smartmessage:Smart message
com.transsion.calendar:Calendar
"

DANGEROUS_PACKAGES="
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