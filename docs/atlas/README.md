# Interoceptomics Atlas Viewer files

Viewer version of 13 December 2026

[Open the three cuts together](../brain-sections.html). Choose a region or click a point. Each cross marks the same location. The file also runs on its own in a browser with JavaScript, without Python or WebGL.

Open the atlas at <https://eliminatenoise.github.io/Interoceptomics/atlas/> without installing anything. To start the 3D viewer offline, extract the whole ZIP and use the start file for your computer in the folder that contains `launch.py`. The [Simple](simple.html) guide walks through the steps. The [Technical](technical.html) guide gives the shorter instructions.

Here the guides and the viewer share a folder. The downloaded copy puts the viewer in `viewer/` and the guides one level above it.

If the model waits for you to start it, the website shows **Load the 3D model (37 MB)** for the compressed file. The download shows **Load the 3D model (66 MB)** for the local file. Both progress counters follow the 66 MB file.

## Run the downloaded copy from a terminal

You can also start a local server yourself with Python 3.10 or newer. Open a terminal in the folder that contains `launch.py`. Keep the entire folder together so the links to the guide and licences work.

If your Python command is `python`, replace `python3` with `python` in this command.

    python3 -m http.server 8765 --bind 127.0.0.1

Leave the terminal open. In your browser, go to `http://127.0.0.1:8765/viewer/index.html`. When you finish, press Ctrl+C in the terminal to stop the server.

Opening `index.html` from the folder gives you a choice. **Open three linked cuts** takes you to the single file. The 3D model needs the local server or the project website.

## What is here

| File | What it is |
| --- | --- |
| `index.html` | The page you open: the control panel beside the 3D model. |
| `render.html`, `viewer.js` | The 3D model: loading, drawing, the camera. |
| `ui.js` | The control panel. |
| `annotation-planes.js`, `annotation-planes.css`, `region-finder.js`, `atlas-label-runs.js` | The three flat cuts through the whole atlas grid, the finder, and the reader of the packed grid. |
| `source-sections.js`, `parietal-sections.js`, `section-coordinates.js` | The cuts through VPL and VPM, and through the parietal operculum. |
| `location-comparison.js`, `ruler-walk.js`, `shared-faces.js` | The two-point ruler, the walk along it, and the faces VPL and VPM share. |
| `registry.json` | The list of the atlas's 141 regions: names, numbers, colours, notes, cited sources. |
| `variants.json`, `camera-r4-bounds.json`, `source-provenance.json` | Settings and records of how the main model file was made. |
| `assets/` | The anatomy: surfaces (`.glb`; `surface-N.glb` is the surface of the region with atlas number N), the region number of each surface point (`identity/*.bin`), the whole atlas grid repacked (`atlas-label-runs.*`), the data for those cuts, the overview picture. |
| `vendor/three/` | Three.js, the 3D drawing library, with its licence. |
| `source.html`, `source-technical.html` | Where the anatomy comes from and how to read its coordinates: the Simple edition and the Technical edition. |
| `omissions.html`, `omissions-technical.html` | The twenty regions drawn only when you ask, and why: the Simple edition and the Technical edition. Both pages, like the guide, take their style from `editions.css` in this folder. |

## Whose work this is

The anatomy in `assets/` and the names and numbers in `registry.json` are adapted from the *Allen Human Reference Atlas — 3D, 2020*, version 1.0.0, by Song-Lin Ding, Joshua J. Royall, Susan M. Sunkin, Benjamin A. C. Facer, Phil Lesnar, Amy Bernard, Lydia Ng and Ed S. Lein, © 2019 Allen Institute for Brain Science, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Three.js is © 2010–2026 Three.js authors, under the MIT licence.

If you copy this folder anywhere, take [Licences and credits](THIRD-PARTY-NOTICES.html) and the `licenses` and `sources` folders with it: the credit, the list of changes made to the atlas and the licence texts have to travel with the files.
