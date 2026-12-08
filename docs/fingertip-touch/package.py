"""Build a deterministic standalone atlas using only the listed public products."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
FILES = (
    "recording-camera.js",
    "index.html", "technical.html", "style.css", "finger.js", "shading.js", "scene.js", "viewer.js", "clock.js",
    "methods.html", "LICENSE.txt", "MAKEHUMAN-CC0.txt", "derive_finger.py",
    "BENSMAIA-DATA-CC-BY.txt", "check_recorded_bins.py",
    "Open on Linux.sh", "Open on macOS.command", "Open on Windows.cmd",
)


def offline_contents(name):
    if name == 'recording-camera.js':
        return (HERE.parent/'viewer'/name).read_bytes()
    data = (HERE / name).read_bytes()
    if name in ('index.html', 'technical.html'):
        data = data.replace(b'../viewer/recording-camera.js', b'recording-camera.js')
    link = (b'<a href="https://raw.githubusercontent.com/eliminatenoise/'
            b'Interoceptomics/main/downloads/fingertip-touch.zip">'
            b'Download the fingertip atlas (ZIP)</a>')
    if name in ("index.html", "technical.html"):
        return data.replace(b'<p class="lead">' + link + b'</p>\n', b'', 1)
    if name == "methods.html":
        hosted = (link + b' and extract all the files. Open the launcher for Windows, '
                  b'macOS or Linux, or open <code>index.html</code> in your browser.')
        standalone = (b'Extract the entire download and open the launcher for Windows, '
                      b'macOS or Linux. Opening index.html also works.')
        return data.replace(hosted, standalone, 1)
    return data


def build():
    dest = HERE.parents[1] / "downloads/fingertip-touch.zip"
    with ZipFile(dest, "w") as archive:
        for name in FILES:
            item = ZipInfo("fingertip-touch/" + name, (2026, 11, 21, 0, 0, 0))
            item.create_system = 3
            item.external_attr = (0o100755 if name.endswith((".sh", ".command")) else 0o100644) << 16
            item.compress_type = ZIP_DEFLATED
            archive.writestr(item, offline_contents(name), compresslevel=9)
    digest = sha256(dest.read_bytes()).hexdigest()
    dest.with_suffix(".zip.sha256").write_text(digest + "  " + dest.name + "\n")
    return dest


if __name__ == "__main__":
    print(build().name)
