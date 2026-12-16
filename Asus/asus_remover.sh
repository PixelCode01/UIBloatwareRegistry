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
    print_colored $BLUE "Asus Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.asus.filemanager:Asus File Manager
com.facebook.katana:Facebook client
com.instagram.android:Instagram client
com.netflix.partner.activation:Netflix activation
com.asus.tips:Tips
com.asus.ia.asusapp:MyASUS
com.asus.weathertime:Weather & clock widget
com.asus.calculator:Calculator
com.asus.soundrecorder:Sound recorder
com.asus.livedemoservice:Retail demo service
com.asus.easylauncher:Easy Mode launcher
com.asus.zenmotion:ZenMotion gestures
com.asus.smartreading:Smart reading
com.asus.openbeta2:Beta program
com.asus.gallery:Gallery
com.asus.imagesearch:Image search
com.asus.taskwidget:Task widget
com.asus.userfeedback:MyASUS feedback
com.asus.loguploader:Log uploader
com.asus.loguploaderproxy:Log uploader proxy
"

CAUTION_PACKAGES="
com.asus.launcher:ZenUI launcher
com.asus.mobilemanager:Mobile Manager optimizer
com.asus.screenrecorder:Screen recorder
com.asus.deskclock:Clock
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