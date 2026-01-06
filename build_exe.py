# Build script for creating standalone executable
# Run this to create .exe for itch.io distribution

import PyInstaller.__main__
import os

# Get the current directory
current_dir = os.path.dirname(os.path.abspath(__file__))

PyInstaller.__main__.run([
    'vortex_game.py',
    '--name=Vortex',
    '--onefile',
    '--windowed',
    '--icon=NONE',
    '--add-data=vortex_game.py;.',
    '--clean',
    '--noconfirm',
])

print("\n✅ Build complete! Check the 'dist' folder for Vortex.exe")
print("📦 You can now upload this to itch.io!")
