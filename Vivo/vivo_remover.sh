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
    print_colored $BLUE "Vivo Bloatware Remover for Shizuku"
    print_colored $BLUE "Version 1.0"
    echo "=================================================="
    echo ""
    print_colored $YELLOW "WARNING: This script will remove applications from your device."
    print_colored $YELLOW "Always create a backup before proceeding."
    echo ""
}

SAFE_PACKAGES="
com.android.bbklog:Log collection service
com.android.bbkmusic:i Music player
com.bbk.photoframewidget:Photo widget
com.bbk.theme:i Theme customization
com.baidu.duersdk.opensdk:ViVoice assistant
com.baidu.input_vivo:Chinese keyboard
com.ibimuyu.lockscreen:Glance Lockfeed
com.vivo.compass:Compass app
com.vivo.doubleinstance:App Clone feature
com.vivo.doubletimezoneclock:Timezone widget
com.vivo.dream.clock:Screensaver clock
com.vivo.dream.music:Screensaver music
com.vivo.dream.weather:Screensaver weather
com.vivo.easyshare:Easy Share
com.vivo.ewarranty:E-warranty service
com.vivo.favorite:Favorites app
com.vivo.floatingball:Floating ball assistant
com.vivo.fuelsummary:Fuel summary
com.vivo.gamewatch:Game monitoring
com.vivo.globalsearch:Global search
com.vivo.hiboard:Hi Board service
com.vivo.vivokaraoke:Mobile KTV
com.vivo.livewallpaper.coffeetime:Coffee time live wallpaper
com.vivo.livewallpaper.coralsea:Coral sea live wallpaper
com.vivo.livewallpaper.floatingcloud:Floating cloud wallpaper
com.vivo.livewallpaper.silk:Silk live wallpaper
com.vivo.magazine:Lockscreen Magazine
com.vivo.minscreen:Mini screen feature
com.vivo.numbermark:Number marking service
com.vivo.video.floating:Video floating widget
com.vivo.videoeditor:Video editor
com.vlife.vivo.wallpaper:Vivo live wallpaper
com.facebook.appmanager:Facebook App Manager
com.facebook.services:Facebook Services
com.facebook.system:Facebook System Service
com.google.android.apps.docs:Google Drive
com.google.android.apps.photos:Google Photos
com.google.android.apps.tachyon:Google Duo
com.google.android.feedback:Google Feedback
com.google.android.music:Google Play Music
com.google.android.printservice.recommendation:Mobile Printing
com.google.android.syncadapters.calendar:Calendar sync
com.google.android.syncadapters.contacts:Contacts sync
com.google.android.videos:Google Play Movies & TV
com.google.android.youtube:YouTube
com.google.ar.lens:Google Lens
com.qti.qualcomm.deviceinfo:Device information
com.qualcomm.embms:Enhanced multimedia broadcast
"

CAUTION_PACKAGES="
com.bbk.theme.resources:Theme Store
com.vivo.smartshot:Smart screenshot
com.android.BBKClock:Clock app
com.bbk.account:Vivo account service
com.bbk.calendar:Vivo Calendar
com.bbk.cloud:Vivo Cloud storage
com.bbk.SuperPowerSave:Power saver mode
com.iqoo.engineermode:Engineering Mode
com.iqoo.secure:i Manager security
com.vivo.appstore:Vivo App Store
com.vivo.assistant:Jovi Smart Scene
com.vivo.browser:Vivo Web Browser
com.vivo.email:Email app
com.vivo.gallery:Gallery app
com.vivo.safecenter:Security center
com.vivo.setupwizard:Setup wizard
com.vivo.smartmultiwindow:Multi-window feature
com.vivo.unionpay:Vivo Pay
com.vivo.weather:Weather app
com.vivo.weather.provider:Weather service
com.google.android.apps.maps:Google Maps
com.google.android.gm:Gmail
com.google.android.googlequicksearchbox:Google Search widget
com.qti.qualcomm.datastatusnotification:Data status notifications
com.qualcomm.qti.lpa:Local profile assistant
com.qti.confuridialer:Conference dialer
com.qti.dpmserviceapp:Data protection manager
com.qualcomm.qti.autoregistration:Auto registration service
com.qualcomm.qti.callfeaturessetting:Call features settings
com.qualcomm.qti.uim:User identity module
"

DANGEROUS_PACKAGES="
com.bbk.iqoo.logsystem:System logging
com.vivo.appfilter:App filtering service
com.vivo.pushservice:Push notification service
com.google.android.marvin.talkback:Accessibility service
com.google.android.tts:Text-to-speech engine
com.qualcomm.qti.ims:IMS service for VoLTE calls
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