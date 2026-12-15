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
    print_colored $BLUE "Motorola Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.motorola.camera3:Motorola Camera (if using alternative)
com.motorola.ccc.notification:CCC Notification
com.motorola.demo:Demo mode
com.motorola.faceunlock:Face Unlock
com.motorola.gamemode:Game Mode
com.motorola.help:Motorola Help
com.motorola.moto:Moto app
com.motorola.motocare:Moto Care
com.motorola.motodisplay:Moto Display
com.motorola.personalize:Moto Personalize
com.motorola.timeweatherwidget:Time Weather Widget
com.motorola.actions:Moto Actions
com.motorola.dolby.dolbyui:Dolby Audio
com.motorola.omadm.service:OMA DM Service
com.google.android.apps.docs:Google Drive
com.google.android.apps.photos:Google Photos
com.google.android.apps.youtube.music:YouTube Music
com.google.android.music:Google Play Music
com.google.android.videos:Google Play Movies
com.google.android.youtube:YouTube
com.google.android.keep:Google Keep
com.google.ar.lens:Google Lens
com.verizon.mips.services:Verizon Services
com.verizon.services:Verizon Services
com.vzw.hss.myverizon:My Verizon
com.vcast.mediamanager:Verizon Media Manager
com.att.android.attsmartwifi:AT&T Smart Wi-Fi
com.att.dh:AT&T Device Help
com.att.dtv.shaderemote:AT&T TV Remote
com.att.myWireless:myAT&T
com.att.tv:AT&T TV
com.facebook.katana:Facebook
com.facebook.orca:Facebook Messenger
com.facebook.services:Facebook Services
com.facebook.system:Facebook System
com.instagram.android:Instagram
com.netflix.mediaclient:Netflix
com.spotify.music:Spotify
com.twitter.android:Twitter
com.amazon.mShop.android.shopping:Amazon Shopping
com.amazon.mp3:Amazon Music
com.amazon.venezia:Amazon Prime Video
com.audible.application:Audible
com.microsoft.office.excel:Microsoft Excel
com.microsoft.office.powerpoint:Microsoft PowerPoint
com.microsoft.office.word:Microsoft Word
com.microsoft.skydrive:OneDrive
com.skype.raider:Skype
com.motorola.android.fmradio:FM Radio
com.motorola.email:Motorola Email
com.motorola.mototour:Moto tour
com.motorola.genie:Moto help
com.motorola.discovery:Moto app discovery
com.motorola.spaces:Moto Spaces
com.motorola.mobiledesktop:Ready For desktop
com.motorola.demo.env:Retail demo
com.motorola.handwritingcalculator:Handwriting calculator
com.motorola.livewallpaper3:Live wallpapers
com.motorola.bug2go:Bug2Go (bug reports)
com.motorola.iqimotmetrics:IQI metrics
com.motorola.lifetimedata:Lifetime data stats
com.motorola.wifi.motowifimetrics:Wi-Fi metrics
"

CAUTION_PACKAGES="
com.motorola.launcher3:Motorola Launcher (if using alternative)
com.motorola.motocare.internal:Moto Care Internal
com.motorola.motosignature.app:Moto Signature
com.motorola.ccc.ota:OTA Updates
com.google.android.apps.maps:Google Maps
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search
com.google.android.inputmethod.latin:Gboard
com.verizon.obdm:Verizon Device Management
com.vzw.apnlib:Verizon APN Library
com.motorola.fmplayer:FM Radio player
com.motorola.audiorecorder:Audio recorder
com.motorola.securevault:Secure folder
com.motorola.photoeditor:Photo editor
com.motorola.screenshoteditor:Screenshot editor
com.motorola.brapps:Brazil preloaded apps
"

DANGEROUS_PACKAGES="
com.motorola.android.providers.settings:Settings provider
com.google.android.gms:Google Play Services
com.google.android.gsf:Google Services Framework
com.google.android.tts:Text-to-speech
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