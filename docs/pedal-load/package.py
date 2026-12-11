"""Create the offline reader from its explicit inventory, including executable launchers."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import sys

HERE = Path(__file__).resolve().parent
def product_bytes(name):
    if name == 'recording-camera.js':
        local = HERE / name
        return (local if local.is_file() else HERE.parent / 'viewer' / name).read_bytes()
    data = (HERE / name).read_bytes()
    if name in ('index.html', 'technical.html'):
        return data.replace(b'../viewer/recording-camera.js', b'recording-camera.js')
    return data

FILES = [
    "recording-camera.js",
    "index.html", "technical.html", "style.css", "reader.js", "scene.js", "apparatus.js", "neutral-pedal.glb", "build_scene.py", "measurements.js", "sources.json",
    "NOTICE.txt", "README.txt", "build_data.py", "package.py", "Open on Linux.sh",
    "Open on macOS.command", "Open on Windows.cmd", "reference/leg.js", "reference/renderer.js",
    "reference/build_leg.py", "reference/Z-Anatomy-LICENSE.txt", "reference/CC-BY-4.0.txt",
    "reference/CC0-1.0.txt",
]

if __name__ == "__main__":
    with ZipFile(sys.argv[1], "w") as archive:
        for name in sorted(FILES):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type, info.create_system = ZIP_DEFLATED, 3
            info.external_attr = (0o100755 if name.endswith((".sh", ".command")) else 0o100644) << 16
            archive.writestr(info, product_bytes(name), compresslevel=9)
