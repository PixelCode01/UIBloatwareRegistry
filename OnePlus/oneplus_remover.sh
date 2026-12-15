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
    print_colored $BLUE "OnePlus Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.oneplus.account:OnePlus Account service
com.oneplus.backuprestore:OnePlus Clone Phone
com.oneplus.brickmode:Brick mode service
com.oneplus.calculator:OnePlus Calculator
com.oneplus.camera:OnePlus Camera (if using alternative)
com.oneplus.card:OnePlus Card service
com.oneplus.deskclock:Clock and alarm app
com.oneplus.filemanager:OnePlus File Manager
com.oneplus.gallery:OnePlus Gallery
com.oneplus.gamespace:Game Space
com.oneplus.iconpack.circle:Circle icon pack
com.oneplus.iconpack.square:Square icon pack
com.oneplus.note:OnePlus Notes
com.oneplus.soundrecorder:Sound recorder
net.oneplus.commonlogtool:Common log tool
net.oneplus.odm:ODM service
net.oneplus.push:OnePlus push service
net.oneplus.weather:Weather service
com.google.android.apps.docs:Google Drive
com.google.android.apps.photos:Google Photos
com.google.android.apps.youtube.music:YouTube Music
com.google.android.music:Google Play Music
com.google.android.videos:Google Play Movies
com.google.android.youtube:YouTube
com.google.android.keep:Google Keep
com.google.android.apps.tachyon:Google Duo
com.google.ar.lens:Google Lens
com.google.android.feedback:Google Feedback
com.netflix.mediaclient:Netflix (if pre-installed)
com.netflix.partner.activation:Netflix activation
com.facebook.katana:Facebook
com.facebook.orca:Facebook Messenger
com.facebook.services:Facebook Services
com.facebook.system:Facebook System
com.instagram.android:Instagram
com.spotify.music:Spotify
com.qualcomm.qti.devicestatisticsservice:Device statistics
com.android.wallpaperbackup:Wallpaper backup
com.android.wallpapercropper:Wallpaper cropper
"

CAUTION_PACKAGES="
com.oneplus.screenshot:Screenshot service
com.oneplus.skin:OnePlus themes
com.oneplus.contacts:OnePlus Contacts
com.oneplus.dialer:OnePlus Phone app
com.oneplus.mms:OnePlus Messages
com.oneplus.setupwizard:Setup wizard
net.oneplus.launcher:OxygenOS Launcher
com.google.android.apps.maps:Google Maps
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search
com.google.android.inputmethod.latin:Gboard
com.google.android.calendar:Google Calendar
com.qualcomm.qti.workloadclassifier:Workload classifier
com.qualcomm.qti.poweroffalarm:Power off alarm
com.qualcomm.qti.callenhancement:Call enhancement
com.qualcomm.qti.callfeaturessetting:Call features
com.qualcomm.qti.dynamicddsservice:Dynamic DDS service
com.qualcomm.qti.simsettings:SIM settings
com.android.bips:Built-in Print Service
com.android.bookmarkprovider:Bookmark provider
com.android.printspooler:Print spooler
com.android.chrome:Chrome browser
com.android.mms.service:MMS service
"

DANGEROUS_PACKAGES="
com.oneplus.opbugreportlite:Bug reporting service
com.oneplus.security:Security framework
com.google.android.gms:Google Play Services
com.google.android.gsf:Google Services Framework
com.google.android.tts:Text-to-speech
com.qualcomm.qti.ims:IMS service for VoLTE
com.qualcomm.qti.telephonyservice:Telephony service
com.android.cellbroadcastreceiver:Emergency alerts
com.android.emergency:Emergency information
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