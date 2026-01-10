# PyInstaller hook for pystray
# This hook ensures that pystray and its dependencies are properly bundled

from PyInstaller.utils.hooks import collect_submodules, copy_metadata

# Collect all submodules
hiddenimports = collect_submodules('pystray')

# Copy metadata
datas = copy_metadata('pystray')
