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
    print_colored $BLUE "Huawei Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.huawei.appmarket:Huawei AppGallery
com.huawei.browser:Huawei Browser
com.huawei.calculator:Huawei Calculator
com.huawei.camera:Huawei Camera (if using alternative)
com.huawei.compass:Compass app
com.huawei.desktop.explorer:File Manager
com.huawei.gameassistant:Game Assistant
com.huawei.gamebox:Game Center
com.huawei.health:Huawei Health
com.huawei.himovie:Huawei Video
com.huawei.magazine:Magazine Unlock
com.huawei.mirror:Mirror app
com.huawei.notepad:Notepad
com.huawei.parentcontrol:Parental Control
com.huawei.scanner:AI Scanner
com.huawei.screenrecorder:Screen Recorder
com.huawei.search:Huawei Search
com.huawei.tips:Tips app
com.huawei.vassistant:Voice Assistant
com.huawei.wallet:Huawei Wallet
com.huawei.android.chr:User Experience Program
com.huawei.android.karaoke:Karaoke feature
com.huawei.bd:Big Data service
com.huawei.hiaction:HiAction automation
com.huawei.hicard:HiCard service
com.huawei.hifolder:HiFolder
com.huawei.hitouch:HiTouch
com.huawei.livewallpaper.paradise:Live wallpapers
com.huawei.motionservice:Motion service
com.huawei.nearby:Huawei Share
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
"

CAUTION_PACKAGES="
com.huawei.android.thememanager:Theme Manager
com.huawei.android.launcher:Huawei Launcher
com.huawei.contacts:Contacts app
com.huawei.deskclock:Clock app
com.huawei.phoneservice:Phone app
com.huawei.android.internal.app:Internal apps
com.huawei.fastapp:Quick App Center
com.huawei.intelligent:HiAssistant
com.huawei.powergenie:Power Genie
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search
"

DANGEROUS_PACKAGES="
com.huawei.android.hwaps:Huawei Mobile Services
com.huawei.systemserver:System Server
com.huawei.android.pushagent:Push service
com.huawei.hwid:Huawei ID (required for many features)
com.huawei.systemmanager:System Manager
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