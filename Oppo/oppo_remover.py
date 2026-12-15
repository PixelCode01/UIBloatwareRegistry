import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.bloatware_remover import BloatwareRemover

class OppoRemover(BloatwareRemover):
    """Oppo-specific bloatware remover"""
    
    def __init__(self, test_mode: bool = False, use_registry: bool = True):
        super().__init__('Oppo', 'Oppo/oppo_config.json', test_mode, use_registry=use_registry)
    
    def _get_default_packages(self):
        """Oppo bloatware configuration (fallback if registry unavailable)"""
        return {
            "categories": {
                "system_apps": [
                    {"name": "com.finshell.fin", "description": "FinShell Pay", "risk": "safe"},
                ],
            }
        }

def main():
    remover = OppoRemover()
    
    print("Oppo Bloatware Removal Tool")
    print("1. Interactive removal (recommended)")
    print("2. List all apps and select what to remove")
    print("3. Manually remove by package or app name")
    print("4. Remove all configured packages")
    print("5. Exit")
    
    choice = input("Select option (1-5): ").strip()
    
    if choice == '1':
        remover.interactive_removal()
    elif choice == '2':
        print("This will list all installed applications on your device.")
        if input("Continue? (y/n): ").lower() == 'y':
            remover.list_all_apps_removal()
    elif choice == '3':
        remover.manual_package_removal()
    elif choice == '4':
        if input("This will remove ALL configured packages. Continue? (y/n): ").lower() == 'y':
            remover.remove_packages()
    elif choice == '5':
        print("Exiting...")
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()