from .bloatware_remover import BloatwareRemover


class GenericRemover(BloatwareRemover):
    """For phones without a package list.

    There's nothing to suggest, but listing every installed app and removing
    packages by name work the same on any Android phone.
    """

    def __init__(self, brand: str = 'Generic', test_mode: bool = False):
        super().__init__(brand, test_mode=test_mode, use_registry=False)

    def _get_default_packages(self):
        return {'categories': {}}

    # Test mode normally pretends the brand's list is installed; there isn't
    # one here, so use a few common apps instead.
    TEST_PACKAGES = [
        'com.facebook.katana',
        'com.facebook.appmanager',
        'com.netflix.mediaclient',
        'com.google.android.youtube',
        'com.google.android.apps.maps',
        'com.android.chrome',
    ]

    def get_installed_packages(self):
        if self.test_mode:
            return list(self.TEST_PACKAGES)
        return super().get_installed_packages()
