# Head direction and travel

The replay uses archived observations from one adult Lister Hooded rat, R222. An overhead camera followed two lights on the head at 50 Hz. Both excerpts come from the `light1` part of a session in a lighted open arena. The Stage 0.4 winding course is a separate proposal.

- Kate Jeffery (2023), *Data + code for Lomi et al., 2023*, version 1. [Dataset and files](https://doi.org/10.6084/m9.figshare.22802861.v1) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Lomi, Jeffery and Mitchell (2023), *Convergence of location, direction, and theta in the rat anteroventral thalamic nucleus*. [Study and camera methods](https://doi.org/10.1016/j.isci.2023.106993).

## Rebuild the replay

1. Download [DATA r222.zip](https://ndownloader.figshare.com/files/40535951) from dataset version 1. Its SHA-256 is `4a8efadd0be3a70ec5927b0fd8550da3044a653627c95e9dc74ef37dab9ee7f9`.
2. Save it beside `build-packet.py`. With Python and the `h5py` and `numpy` packages installed, run `python build-packet.py "DATA r222.zip"` from this folder. This writes `packet.json` beside the script.
3. The Stage Guide checks the byte hash of the packet before displaying it. For a new data edition, review the extracted rows and update that hash in `docs/stages/guide.js`.

The script reads `sdata/light1/{pot,pox,poy,poh}` from `DATA r222/R222_050319_T1_sdata.mat` and `DATA r222/R222_060319_T1_sdata.mat`. The excerpts contain all 600 rows per day with source time in [22, 34) seconds. The packet preserves source time, X and Y position and the authors’ head angle in degrees. Each clip stores a starting sample number, position changes including ten earlier frames, and the head angles in their original 32-bit format. The player recreates the source timestamps and calculates travel direction when it opens the packet. The display uses original tracking units for both sessions. The authors’ analysis file uses the supplied `poh` values in degrees and plots the source position with Y increasing upwards. [Supplied MATLAB code](https://ndownloader.figshare.com/files/40536269).

## Calculate direction from the path

For each current row, subtract the position ten original rows earlier, including source rows before the excerpt where needed. If the length of that displacement is at least eight tracking units, calculate `atan2(Δy, Δx)` in degrees and wrap to [0, 360). The viewer shows the smaller angle between this direction and the supplied head angle. A missing dashed arrow means the net displacement is below the threshold over that interval. Arrow lengths are fixed.

Both arrows assume zero along positive X, turning anticlockwise towards positive Y. Across the first lighted trial on each date, we calculated the circular mean of head angle minus travel angle for displacements of at least eight tracking units. The signed means were −3.3° across 9,678 samples on 5 March and −1.7° across 12,231 samples on 6 March. Means over whole trials allow individual frames to differ widely. That empirical check used the supplied values directly and left the camera’s absolute angular alignment uncalibrated. Position and head angle also share the same camera.

The example buttons choose a frame with a difference of at most 20° and the largest displacement within those frames, the largest angle difference of at least 90°, and the smallest net displacement with no dashed arrow. Those selections illustrate individual movements from the two recordings.
