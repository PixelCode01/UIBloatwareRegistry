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
    print_colored $BLUE "Xiaomi Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.mi.android.globalpersonalassistant:Mi Assistant
com.mi.globalTrendNews:Mi News
com.mi.health:Mi Health
com.miui.hybrid:Quick Apps
com.miui.hybrid.accessory:Quick Apps accessory
com.miui.yellowpage:Yellow Pages
com.miui.cleaner:Cleaner
com.miui.videoplayer:Mi Video
com.miui.player:Mi Music
com.mi.globalbrowser:Mi Browser
com.miui.weather2:Weather
com.xiaomi.mipicks:GetApps
com.xiaomi.glgm:Games
com.miui.compass:Compass
com.miui.fm:FM Radio
com.miui.notes:Notes
com.miui.calculator:Calculator
com.miui.screenrecorder:Screen recorder
com.miui.android.fashiongallery:Wallpaper Carousel
com.mi.globalminusscreen:App Vault
com.miui.miservice:Services & feedback
com.xiaomi.payment:Mi Pay
com.mipay.wallet.in:Mi Pay (India)
com.miui.cloudservice:Xiaomi Cloud
com.miui.cloudbackup:Xiaomi Cloud backup
com.miui.touchassistant:Quick Ball
com.xiaomi.midrop:ShareMe
com.miui.huanji:Mi Mover
com.xiaomi.scanner:Scanner
com.duokan.phone.remotecontroller:Mi Remote
com.miui.backup:Backup
com.google.android.apps.docs:Google Docs
com.google.android.apps.photos:Google Photos
com.google.android.apps.meetings:Google Meet
com.google.android.music:Google Play Music
com.miui.analytics:MIUI Analytics
com.miui.msa.global:MIUI System Ads
com.miui.daemon:MIUI daemon (usage stats)
com.miui.bugreport:Bug report
com.facebook.appmanager:Facebook App Manager
com.facebook.services:Facebook Services
com.facebook.system:Facebook App Installer
com.facebook.katana:Facebook
com.netflix.partner.activation:Netflix partner activation
"

CAUTION_PACKAGES="
com.mi.android.globalFileexplorer:Mi File Manager
com.milink.service:MiLink (casting)
com.google.android.apps.maps:Google Maps
com.google.android.gm:Gmail
com.google.android.youtube:YouTube
"

DANGEROUS_PACKAGES="
com.mi.android.globallauncher:Mi Launcher
com.xiaomi.discover:System apps updater
com.xiaomi.joyose:Joyose (cloud config / analytics)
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