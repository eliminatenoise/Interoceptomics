# Treadmill forecasts

The viewer shows camera marker positions and upward force recorded in the same treadmill trial. The outlined plates come from the recording. The highlighted plate supplies the forecast and the measured outcome. The viewer lines connect markers to help you read the pose.

Expand **Treadmill step and floor force** at [NeuroTranslate](../../#0.1) or [Large Movement Models](../../#movement-model). The replay uses the same three clips and exports as NeuroSurge’s Recorded steps viewer.

## Recorded excerpts

| Recording | Plate | Forecast time in source file |
| --- | --- | --- |
| WBDS02walkT05.c3d | A | 200 ms |
| WBDS22walkT05.c3d | B | 5000 ms |
| WBDS42walkT05.c3d | B | 15400 ms |

The excerpts come from Claudiane A. Fukuchi, Reginaldo K. Fukuchi and Marcos Duarte's *A public dataset of overground and treadmill walking kinematics and kinetics in healthy individuals* (2018). The WBDS excerpts are adapted from the authors’ Figshare archive, release 2, under CC BY 4.0. The file names, source hashes, marker data, measured plate corners and force values appear in the supplied [replay data](treadmill-switch/data.json). [Study](https://pubmed.ncbi.nlm.nih.gov/29707431/) · [Dataset](https://doi.org/10.6084/m9.figshare.5722711.v2) · [Data licence](https://creativecommons.org/licenses/by/4.0/)

## Timing and coordinates

Each excerpt contains 40 frames at 150 Hz, from 24 frames before the forecast through 15 frames after it. A frame at native index i aligns with the force sample at 2i on the 300 Hz clock. The viewer shows that sample in newtons (N). The measured impulse sums the 30 calibrated, signed force samples starting at the forecast, then divides by 300 to give newton-seconds (N·s). The endpoint at +100 ms is the first frame after that sum.

The recorded marker coordinates and plate corners are in millimetres. The plot transforms a point in the laboratory coordinate system to (−z, −x, y) so that +Z is up on the treadmill. Empty marker positions remain empty in the plot. The WBDS42 excerpt has 24 recorded missing positions. Plate A and B identify plates in the recording.

## Forecast methods

The input is a sequence of eight means, one per 20 ms, immediately preceding the forecast. The gap removes the last four means and hides the corresponding force in the viewer. **Hold steady** multiplies the last mean, clipped to zero, by 0.1 s. **Recent trend** fits a line to the last three available means and extends it through the next five 20 ms intervals, clipping predicted force to zero.

**Force Switch** uses the recent trend with the full history. With the 80 ms gap, it uses hold steady when the last available mean is below 20 N and the trained model otherwise. Marker positions are provided for playback. The executable runtime and weights are copied from the published NeuroTranslation revision linked below. [Force Switch in the browser](https://eliminatenoise.github.io/NeuroTranslation/delayed-floor-force/switch/) · [Runtime and weights at the published revision](https://github.com/eliminatenoise/NeuroTranslation/tree/f184a0784df232b66f4101a071293a646e88582e/docs/delayed-floor-force/switch) · [Evaluation](https://github.com/eliminatenoise/NeuroTranslation/tree/main/benchmarks/delayed-floor-force/treadmill-switch)

The two **Recurrent** rows use the same input means. One checkpoint continued training on GaitRec. The other used a mixture of 75% GaitRec and 25% Lencioni. Both began with the same Lencioni-trained model. If the last available raw mean is below 20 N, both use the nonnegative hold estimate. Otherwise a recurrent block updates its summary at each pass with the same 19,681 FP32 parameters. It runs for six passes with full history and three with the 80 ms gap. [Published runtime and weights](https://github.com/eliminatenoise/NeuroTranslation/tree/ff0ae3e6c353451702477132a6b4164640f5a393/docs/delayed-floor-force/recurrent) · [GaitRec recordings](https://doi.org/10.1038/s41597-020-0481-z) · [Lencioni recordings](https://doi.org/10.6084/m9.figshare.c.4494755.v1)

The viewer reveals each model’s absolute error when you reveal the measured impulse. These three treadmill excerpts illustrate the comparison. A separate test used 70,878 windows from 350 Gutenberg participants. The validation-selected model gave higher errors than the previous trained model in the group where earlier force rose or stayed steady with the last 80 ms hidden. [Recurrent benchmark](https://github.com/eliminatenoise/NeuroTranslation/tree/ff0ae3e6c353451702477132a6b4164640f5a393/benchmarks/delayed-floor-force/recurrent)
