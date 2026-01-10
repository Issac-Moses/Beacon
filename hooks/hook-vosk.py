# PyInstaller hook for vosk
# This hook ensures that vosk and its dependencies are properly bundled

from PyInstaller.utils.hooks import collect_dynamic_libs, collect_data_files, collect_submodules, copy_metadata

# Collect all dynamic libraries (.dll, .so, .dylib) from vosk
datas = collect_data_files('vosk')
binaries = collect_dynamic_libs('vosk')

# Collect all submodules
hiddenimports = collect_submodules('vosk')

# Copy metadata
datas += copy_metadata('vosk')
