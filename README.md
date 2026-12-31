# Interoceptomics

In the 3D atlas, choose **Exercise and arterial pressure**. Trace feedback from a working muscle and from pressure sensors to the brainstem. The route shows where a signal could travel. To see what an instrument actually recorded, open the mouse gut recording. A mark on the pelvic nerve channel falls between two pressure samples. You can read the pressure on either side of the mark. Its value at the mark is unknown. [Follow the exercise route](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/#route=exercise&step=0) · [Replay the mouse recording](https://eliminatenoise.github.io/Interoceptomics/visceral-clock/)

Interoceptomics is a proposed field combining *interoception* (how the body senses its own interior) with *connectomics* (how nerve cells connect). The Allen human brain atlas supplies named regions, published tissue sections show the brainstem, and the Human Reference Atlas supplies organ models. You can follow a proposed path across these sources. Each retains its original coordinates. [Anatomical sources](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/sources.html)

## Start here

### [Open the 3D atlas](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/)

Turn the models and trace routes between muscles, organs and the brain.

[Explore the 74-region map](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/study.html) · [Compare the two arches](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/study.html#callosal/arches)

### [Explore the experiments](https://eliminatenoise.github.io/Interoceptomics/stages/)

Follow the proposed stages and compare example forecasts with recorded movement.

### [Download offline copies](#offline-copies)

Save the atlas or experiment guide with its desktop launcher.

<details>
<summary>Browse recordings, guides and project links</summary>

<!-- Add new study and download links here. -->

### Compare touch and grip

- [Compare a forecast with measured pad pressure](https://eliminatenoise.github.io/Interoceptomics/stages/#handler/pressurePad)
- [Compare camera movement and measured touch](https://eliminatenoise.github.io/Interoceptomics/stages/#handler/cameraContact)
- [Compare grip force and bottle height](https://eliminatenoise.github.io/Interoceptomics/stages/#handler/graspLoad)
- [Play recorded hand grips](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/gripCues). Choose a muscle to see its recorded signal and the forecast 0.2 seconds ahead.
- [Open grasp forecasts](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/graspSignals). Follow brain, muscle and movement measurements from the same recorded trial.

### Test finger forecasts

- [Open the finger recording](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/fingerFeedback) · [Simple guide](https://eliminatenoise.github.io/Interoceptomics/stages/finger-feedback/simple.html) · [Technical guide](https://eliminatenoise.github.io/Interoceptomics/stages/finger-feedback/technical.html)
- [Compare a partly visible hand](https://eliminatenoise.github.io/Interoceptomics/stages/finger-feedback/partial.html) · [Compare five and eight passes](https://eliminatenoise.github.io/Interoceptomics/stages/finger-feedback/recurrence.html)
- [Finger movement and pressing force](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/continuousHand)
- [Hand instructions and measured finger movement](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/gloveStudy)
- [Test a forecast on a recorded hand](https://eliminatenoise.github.io/Interoceptomics/stages/simple.html#recorded-feedback)

### Replay body movement

- [Replay elbows and knees](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/jointBendReplay). Rotate the recorded body and compare a camera estimate with the measured bend.
- [Compare phone and optical knee movement](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/phoneKneeMotion). Rotate a recorded body, forecast knee travel and reveal the later measurement.
- [Open the 3D movement forecast](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/spatialMotion). Compare predicted and measured body positions and inspect the paired muscle recordings.

### Follow brain and body recordings

- [Scalp signals and movement cues](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/motorCues)
- [Compare recorded movements](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/jointRecordedMovement). Choose a recording from a person, macaque or zebra finch and compare the forecast with the later measured outcome.
- [Open birdsong forecasts](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/birdsongForecasts). Compare recorded song and brain activity with a model you can run in the browser.
- [Shin muscle forecasts during walking](https://eliminatenoise.github.io/Interoceptomics/stages/#0.1/shinLength). Compare five forecasts across eleven walking paces.

### Read the guides and atlas

- Experiment guide · [Simple guide](https://eliminatenoise.github.io/Interoceptomics/stages/simple.html) · [Technical guide](https://eliminatenoise.github.io/Interoceptomics/stages/technical.html)
- Programme word flows · [Simple guide](https://eliminatenoise.github.io/Interoceptomics/stages/simple.html#word-flows) · [Technical guide](https://eliminatenoise.github.io/Interoceptomics/stages/technical.html#word-flows)
- [Read the illustrated atlas PDF](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/atlas.pdf)
- [Open the Interoceptomics dashboard](https://eliminatenoise.github.io/NeuroTranslation/projects/?project=interoceptomics) · [Technical index](https://eliminatenoise.github.io/NeuroTranslation/projects/technical.html?project=interoceptomics)

<img src="docs/atlas/backslash/brain/medial.webp" width="480" alt="Inner view of the left hemisphere. The whole corpus callosum runs in teal beneath the two violet parts of the cingulate gyrus.">

The front of this hemisphere is on your right. Follow the lighter violet fold around the rounded back of the teal arch on the left.

</details>

## Offline copies

[Download Backslash-Atlas.zip for the two arches and the illustrated PDF](https://github.com/eliminatenoise/Interoceptomics/releases/download/backslash-2027-01-01/Backslash-Atlas.zip)

[Download the offline experiment guide](https://github.com/eliminatenoise/Interoceptomics/releases/download/backslash-2027-01-01/Interoceptomics-Stage-Guide.zip)

For the offline experiment guide, extract the ZIP and run the launcher for your computer with Python 3.10 or newer installed. It prints the address you can open in your browser.

## Try one wrist forecast

[Open the right-wrist trial](https://eliminatenoise.github.io/Interoceptomics/stages/#map-brain2body). Under **Last input, after the cue**, choose the last moment the model could use. Compare its saved forecast with the two wrist angles the sensors measured a quarter of a second later.

The [experiment guide](https://eliminatenoise.github.io/Interoceptomics/stages/) also contains earlier recordings of a walk and a rat on a W-shaped track. The 3D sketches show the planned setups. Interoceptomics has yet to run its proposed experiments.

## Open an atlas or read the proposal

Read [NeuroTranslation](https://github.com/eliminatenoise/Papers-and-Publications#neurotranslation) for the movement forecasts and [Brain2Body](https://github.com/eliminatenoise/Papers-and-Publications#brain2body) for the proposed skill-retention experiments. Each paper has a Technical and a Simple edition.

- **[Backslash of the Brain](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/)** lets you trace pathways from muscles and organs through the brain and spinal cord. Turn the anatomical models or open a slice. [About this atlas](#backslash-of-the-brain)
- **[Interoceptomics Atlas Viewer](https://eliminatenoise.github.io/Interoceptomics/atlas/)** lets you turn, cut and measure a 3D model of the left half of a reference brain. The regions come from the Allen Institute's published atlas. [About this viewer](#the-atlas-viewer-a-brain-map-you-can-turn-cut-and-measure)
- **[Recorded cortex](https://eliminatenoise.github.io/Interoceptomics/recorded-cortex/)** shows where electrodes sat on one person's brain surface and how the electrical signals changed around a finger cue.
- **[The two scripts of I Know Kung Fu](#the-talk-is-paused-its-scripts-are-published)** are available as PDF and Word documents. The 111-slide talk uses *The Matrix* to ask what a real test of skill transfer would have to measure. Slides 87 and 88 introduce Interoceptomics.

**[Between two pressure readings](https://eliminatenoise.github.io/Interoceptomics/visceral-clock/).** Read the pressure inside a mouse colon just before and just after a marked nerve event. The gauge took a reading every tenth of a second. The pressure at the mark itself is unknown. [Offline reader](downloads/visceral-clock.zip) · [Recording and credits](docs/visceral-clock/SOURCE.txt)

**[After the reach](https://eliminatenoise.github.io/Interoceptomics/reach-feedback/).** A macaque reaches for a target while a camera tracks its hand and elbow and a robot measures where the handle goes. Follow four recorded reaches, then compare the spikes counted in sensory cortex with the counts forecast from the earlier recording. [Offline reader and eight animated models](downloads/reach-feedback.zip) · [Methods and attribution](docs/reach-feedback/NOTICE.md)

**[When glass slips under a fingertip](https://eliminatenoise.github.io/Interoceptomics/fingertip-touch/).** Turn the finger above the glass, scrub an invented load curve and spike counts, or change the width of a patch of skin. The illustration takes its total of six spikes across 71 windows from a human recording. A separate macaque replay shows what one fibre actually did as satin passed across the fingertip. Read four 20 ms counts, then check the forecast against the fifth. [Offline model](downloads/fingertip-touch.zip) · [Methods and primary sources](https://eliminatenoise.github.io/Interoceptomics/fingertip-touch/methods.html)

**[One wrist reach](https://eliminatenoise.github.io/Interoceptomics/human-wrist/).** Compare the voltage at a selected contact with two tracked arms, one electrical sample at a time. Practice with an invented trace, then [download the local reader and AJILE12 converter](https://github.com/eliminatenoise/Interoceptomics/raw/main/downloads/human-wrist.zip).

**[Compare wrist movements](https://eliminatenoise.github.io/Interoceptomics/cross-person-wrist/)** Turn an invented reach in 3D. Switch the implant side, mirror the camera and compare both wrists eight or fifteen frames later. [Download the offline model](https://github.com/eliminatenoise/Interoceptomics/raw/main/downloads/cross-person-wrist.zip).

**[One week later](https://eliminatenoise.github.io/Interoceptomics/reach-feedback/one-week/).** Follow one macaque on two recording dates. Compare freshly measured positions with the earlier forecast, then inspect later spikes by acquisition contact and local sort. [Offline reader and ten animated models](downloads/reach-feedback-one-week.zip) · [Methods and attribution](docs/reach-feedback/one-week/NOTICE.md)

**[How the cylinder turns](https://eliminatenoise.github.io/Interoceptomics/cylinder-rotation/).** A sensor on the lid records each twist as a person carries the object to one of nine targets. Compare its 100 Hz readings with a forecast of the next tenth of a second. [Offline atlas and 18 animated models](downloads/cylinder-rotation.zip) · [Methods and attribution](docs/cylinder-rotation/METHODS.md)

**[Carry the cylinder](https://eliminatenoise.github.io/Interoceptomics/target-reach/).** One person carries a cylinder to nine visual targets with each hand. Turn the measured optical paths in three dimensions, compare two recordings and export their motion. [Offline reader and 18 animated models](downloads/target-reach.zip) · [Recording and apparatus](docs/target-reach/METHODS.md)

**[Grasping and balancing](https://eliminatenoise.github.io/Interoceptomics/cross-limb-movement/).** Trace one person’s wrist after a go light and another person’s sacrum as the view turns during a walk. Overlay a forecast on each measured path, turn the view and step through 125 ms to see when the paths separate. Choose a scalp contact, read its voltage and compare the forecast to one trained with the scalp values replaced by averages. The muscle electrodes give a separate measurement. [Offline reader and both measured paths](downloads/cross-limb-movement.zip)

**[When the view turns](https://eliminatenoise.github.io/Interoceptomics/muscle-and-motion/).** Follow the same person’s lower-back marker through a visual rotation while standing and walking. Compare eight lower-leg voltage recordings before the cutoff with their amplitude over the next 125 ms. [Download the offline atlas and both measured paths](downloads/muscle-and-motion.zip).

**[When the room tilts](https://eliminatenoise.github.io/Interoceptomics/visual-balance/).** A walker sees the room turn. Read the scalp, eye and muscle voltages and follow the head and sacrum through the same recorded moment. [Download the offline reader and both measured models](downloads/visual-balance.zip).

**[One walker, two instructions](https://eliminatenoise.github.io/Interoceptomics/walking-instructions/).** Compare the same person walking “as usual” and “fast but not running”. Match elapsed time or stride fraction, turn both figures and compare the pelvis and right-leg muscle recordings. [Download the offline reader and both animated models](downloads/walking-instructions.zip).

**[Heel and force](https://eliminatenoise.github.io/Interoceptomics/heel-and-force/).** Follow the measured skin markers over two floor plates during a barefoot walk. At three points in one stance, compare how far the right heel moved in 100 milliseconds with the upward force recorded under that foot. [Offline atlas](downloads/heel-and-force.zip) · [Target pose at 0.39 s](docs/heel-and-force/pose-39.glb)

**[When the pedal holds still](https://eliminatenoise.github.io/Interoceptomics/pedal-load/).** Follow the muscle and pedal load recordings as two people attempt to lift a secured foot. Read the change over the next 100 samples and inspect the reference setup in 3D. [Offline atlas](downloads/pedal-load.zip) · [Standalone model](docs/pedal-load/neutral-pedal.glb)

**[Inside a lifting foot](https://eliminatenoise.github.io/Interoceptomics/muscle-tracking/).** Turn the reference shin to find the tibialis anterior. Follow a bundle of muscle fibres through recorded ultrasound estimates of its length and angle. [Download the offline reader](downloads/muscle-tracking.zip).

**[How far does the back sensor turn?](https://eliminatenoise.github.io/Interoceptomics/back-rotation/)** Replay measured rotation and skin voltages during walking and standing. Turn the reference vertebrae beneath the neck and lower-back patches and compare the readings from four people. [Download the offline reader](downloads/back-rotation.zip).

**[One wrist stimulus, five recordings](https://eliminatenoise.github.io/Interoceptomics/cervical-signals/).** Read the voltage at the axilla, neck, scalp, thumb muscle and chest before and after a left wrist stimulus. Compare four people, inspect the study montage and turn the reference anatomy. [Download the offline reader](downloads/cervical-signals.zip).

**[Follow one stride in 3D](https://eliminatenoise.github.io/Interoceptomics/stride-signals/).** Rotate the figure from one right footfall to the next and compare skin-marker movement with eight right-leg muscle recordings and the loads on two floor plates. Select a marker to see where it moved over the next 200 ms. The figure averages 89 slow barefoot strides from 30 people. [Offline reader](downloads/stride-signals.zip) · [Measurements and methods](models/stride-signals/OVERGROUND-STRIDE.md)

**[Compare electrode coverage in five people](https://eliminatenoise.github.io/Interoceptomics/cortex-coverage/).** Choose an anatomical region, then load a participant’s own surface to inspect the recording contacts. [Both readers offline](downloads/recorded-cortex.zip)

**[Explore the recorded cortex](https://eliminatenoise.github.io/Interoceptomics/recorded-cortex/).** See how electrical power changed at 46 recording sites when a person was cued to move a finger. The 3D viewer joins the contacts to the original participant’s own brain surface. [Offline reader](downloads/recorded-cortex.zip)

## Scalp and arm

Rotate the scalp to find any of 61 electrode sites from the Ofner upper-limb study. Choose a right-arm cue to see how the scalp, eye electrodes and movement sensors changed in one person across 18 repeats. Switch to seven people to count whose readings rose, fell or stayed level in each of four windows after the cue. Compare six scalp electrodes with the eye channels just before and after the cue, then swap in the eye trace from the next repetition. The head uses standard coordinates. The arm pose illustrates the instruction. The authors’ published equipment photograph, cue diagram and channel table are included offline. [Open the companion](https://eliminatenoise.github.io/Interoceptomics/scalp-and-arm/) · [Download the ZIP](downloads/scalp-and-arm.zip)

## Backslash of the Brain

A labelled region tells you where to look. The Backslash atlas adds an ordered route through the structures involved in a response. Follow a signal from a working muscle towards the brainstem, then switch to the return path that regulates the heart and blood vessels. You can inspect the original brainstem plates and organ shapes along the way. They come from separate reference sources. [Allen human brain atlas](https://community.brain-map.org/t/allen-human-reference-atlas-3d-2020-new/405) · [Coulombe brainstem sections](https://doi.org/10.3389/fnana.2021.627656) · [Human Reference Atlas organs](https://humanatlas.io/3d-reference-library)

[Open the interactive atlas](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/) · [Read the illustrated PDF](docs/atlas/backslash/atlas.pdf) · [Download Backslash-Atlas.zip](https://github.com/eliminatenoise/Interoceptomics/releases/download/backslash-2027-01-01/Backslash-Atlas.zip)

To open the download, extract the entire ZIP and run **Windows.cmd**, **macOS.command** or **Linux.sh** with Python 3.10 or newer installed. The model runs on your own computer. Each anatomical source retains its own frame, species or donor information and reuse terms. The guide shows structural anatomy and explanatory routes. [Sources and licences](https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/sources.html)


[One push, two recording days](https://eliminatenoise.github.io/Interoceptomics/contact-forecast/) pairs ten arm landmarks with the measured and predicted counts at 26 sensory-cortex contacts. [Download both animated 3D models and the offline atlas](downloads/contact-forecast/Interoceptomics-Contact-Forecast.zip).

[The bump and the reach](https://eliminatenoise.github.io/Interoceptomics/cortical-reach/) follows ten tracked arm sites and 30 area 2 units during one macaque’s imposed perturbation and subsequent cued reach. [Download the offline atlas, working forecasts and animated 3D markers](downloads/cortical-reach/Interoceptomics-Cortical-Reach.zip).

[Muscle pressure and nerve firing](https://eliminatenoise.github.io/Interoceptomics/stages/muscle-pressure/) compares human spindle responses with the hand still or moving. Choose a phase and inspect each nerve fibre.

[Inside a muscle spindle](https://eliminatenoise.github.io/Interoceptomics/muscle-spindle/) pairs a rotatable tissue cutaway with a recording from a single rat sensory axon during passive calf stretch. [Download the offline reader and 3D model](downloads/muscle-spindle/Interoceptomics-Muscle-Spindle.zip).

## Follow the experiments

[Open the interactive experiment guide](https://eliminatenoise.github.io/Interoceptomics/stages/). Choose **Human movement** (Small vision) for the movement tasks in people and their available game, camera and recording evidence. Choose **Animal learning** (Big vision) for the six proposed animal stages. In [Stage 0.2 · Spatial Navigation](https://eliminatenoise.github.io/Interoceptomics/stages/#0.2), predict a rat’s next position on a W-shaped track, first from its past positions and then with the electrical pulses of its brain cells (spikes) added. Reveal what the camera recorded. An earlier trip from the same published study has a separate frame-by-frame replay. Scrub through an original 3D sketch, turn the view, and open the relevant page of the technical script. A link to a particular step keeps that step selected when someone else opens it.

In [Stage 0.4 · Spatial Orientation](https://eliminatenoise.github.io/Interoceptomics/stages/#0.4), compare where one rat’s head faced with where it travelled on two recording dates. The replay and the 3D drawing of the proposed course both work in the offline guide.

[Compare walking force forecasts with missing readings](https://eliminatenoise.github.io/Interoceptomics/stages/#movement-model/walkingForceGaps). Choose one of seven gaps in past force readings and compare the errors on 677 intervals when the plate stayed loaded. The blend missed the replacement criteria.

Open [Treadmill step and floor force](https://eliminatenoise.github.io/Interoceptomics/stages/#0.1) under NeuroTranslate to replay marker motion and check five force forecasts against the same plate measurement.

In Small vision, a participant steers a cursor towards a target with their right wrist. Scrub the recordings of electrical activity at the scalp and in the forearm muscles, choose the last instant a model can see, then check its forecast against the two measured wrist angles a quarter-second later. [Wrist recording and model credits](docs/stages/recording/WRIST-NOTICE.md)

Select **Open the walking recording** farther down the guide to try a different measurement. Choose either arm, either leg or the torso and compare a saved forecast with the sensor’s later acceleration. This walking clip was part of model training. Both examples run in the browser. If you downloaded the separate set of 3D models of the proposed experiments from the [4 November prerelease](RIGHTS.md#the-withdrawn-4-november-prerelease), since withdrawn, they also open from the guide. [Walking recording and model credits](docs/stages/recording/NOTICE.md)

Three short human recordings let you follow a heartbeat alongside chest vibration and breathing. Pick a time to see what each sensor measured. Only the first recording has heartbeat marks that match its waveform. [Open the heart and breathing recordings](https://eliminatenoise.github.io/Interoceptomics/inside/)

The heartbeat forecast study compares a rule that repeats the last interval with rules fitted to heart timing and breathing. Move the forecast clock to see where its inputs end and which future interval it predicts. The study stopped at its development check with the outcome “pipeline not sensitive”: in the 42 development people the breathing belt lowered the typical forecast error by 0.33% where the protocol required 2%, and nobody kept apart for testing was scored. [Open the heartbeat forecast](https://eliminatenoise.github.io/Interoceptomics/heartbeat-ahead/)

## The atlas viewer: a brain map you can turn, cut and measure

A brain atlas is a published map that divides the brain into named regions. The viewer turns the Allen Institute's human reference atlas into a 3D model of the left half of the brain: all 141 regions the atlas draws there are in the model, twenty of them shown only when you ask, and all 141 can also be read in flat cuts through its grid of half-millimetre cubes. It colours the regions this project links to moving and feeling the body, to running its organs, or to both. The colours describe published associations.

**[Open the Interoceptomics Atlas Viewer](https://eliminatenoise.github.io/Interoceptomics/atlas/)** · [Download the separate Atlas Viewer from 13 December 2026](https://github.com/eliminatenoise/Interoceptomics/raw/main/downloads/atlas-viewer/Interoceptomics-Atlas-Viewer.zip) (ZIP, 65.2 MB) · [What it is not](#an-illustration-not-a-measurement) · [Licences and credits](RIGHTS.md)

It opens in any current browser that can show 3D graphics (WebGL). The website sends about 37 MB for the compressed model. The local copy reads 66 MB from disk. The viewer's own guide, linked from its panel, explains every control.

### Three linked cuts in one file

[Open the sections](https://eliminatenoise.github.io/Interoceptomics/brain-sections.html). Select a point to find it in all three planes. A region search takes you to a labelled cube. Its number lets you check which cubes count towards the region’s volume. The notes include references for 99 of the 141 regions.

The atlas ZIP includes **brain-sections.html**. The Stage Guide ZIP has the same file in **www**. Open either copy directly in a browser with JavaScript. The file contains its own labels and grid.

<a id="use-it-offline-download-it"></a>

### The 3D viewer offline

You need Python 3.10 or newer and a browser with WebGL.

1. [Download Interoceptomics-Atlas-Viewer.zip](https://github.com/eliminatenoise/Interoceptomics/raw/main/downloads/atlas-viewer/Interoceptomics-Atlas-Viewer.zip) and extract all of it into a folder.
2. In that folder, start the viewer with the file for your system:

   | Your computer | Start file |
   | --- | --- |
   | Windows | open `Windows.cmd` |
   | macOS | open `macOS.command` |
   | Linux | run `sh Linux.sh` in a terminal |

3. The start file runs in a terminal window and opens your browser on the viewer, at an address on your own computer. If the browser stays closed, copy the address the terminal shows into it. Keep the terminal open while you explore. To stop, press Ctrl+C in the terminal.

The viewer runs on your computer without installing anything. The website and this download use the same 141 atlas labels. The 13 December download uses the earlier colours. For the two arches and the illustrated PDF, choose **Backslash-Atlas.zip** under **Offline copies**. The download adds start files and arranges the guides in a separate folder from the viewer. Links to papers, the project website and other online studies need an internet connection.

So far the viewer has been run on Linux, in Chromium. The Windows and macOS start files have not yet been tried on those systems, and the viewer has not been tried on a phone. If something fails for you, [say so here](https://github.com/eliminatenoise/Interoceptomics/issues).

## The parts that move you and the parts that run your organs overlap

Running changes leg movement, balance, breathing and heart activity together. Some brain regions contribute to both movement and the control of internal organs.

The atlas colours regions associated with movement and touch (*somatic*), automatic organ control (*autonomic*) or both (*integration*). The colours represent this project’s interpretation of the literature. The viewer lists 54 sources, including 49 cited for individual regions.

| You want to | In the viewer |
| --- | --- |
| Look around | Drag to turn, scroll to zoom. **Starting view** offers four: **Inner face (medial)**, where the two halves of the brain meet; **Outer face (lateral)**; **Insula exposed**, which shows the insula, a stretch of the brain's outer layer (the cortex) folded deep inside the side of the brain; and **Deep regions**. |
| See what goes with what | **Colour groups** shows the somatic, autonomic or integration colours, or all three. |
| Ask why a region is coloured | Select it and open **Evidence and limits**: why it is coloured or left plain, what its outline leaves out, and links to the sources. |
| Find a region | Type a name, an abbreviation or an atlas number into **Find a region**: `insula`, `VPL`, `13230`. |
| Lift a region out | **Show it alone** hides everything else. It works for the 54 regions drawn with a surface of their own. Of the other 87 in the model, 82 are merged into larger surfaces and 5 are listed by name only; none of those can be lifted out alone. **Show the whole brain** brings the rest back. |
| See the atlas under the surface | **Open three flat cuts** shows three flat slices through the atlas grid that cross at one point. Step with the arrow keys, one half-millimetre cube (a *voxel*) at a time, or type a position in millimetres. **Find a region** there jumps to any of the 141 regions. |
| Measure | The ruler lives in two places: search for `PaO` (the parietal operculum, the fold that covers the insula from above) and choose **Show cuts through the parietal operculum**, or compare VPL with VPM and choose **Show cuts through VPL and VPM**. Mark two points there with **Set A** and **Set B** to read the straight-line distance in millimetres; **Follow the ruler through the cuts** then lists how much of that line lies in each region. In the flat cuts, **Volume of the selected region** gives a region's volume in cubic millimetres. |
| Come back to the same place | **Copy saved view** gives you a short piece of text. Paste it into **Open saved view** next time. |

To inspect the insula, choose **Insula exposed**, and the outer surface of the brain steps aside to show the insula. Search for `PaO` and choose **Show it alone**: the fold over the insula, on its own. Then search for `VPL`, choose **Compare VPL and VPM**, and **Show the faces they share**: two clusters of sensory nerve cells (nuclei) in the thalamus, deep in the middle of the brain, and in gold the 481 grid faces (120.25 mm²) where the atlas has them touch.

The viewer's guide has every control: [on the website](https://eliminatenoise.github.io/Interoceptomics/atlas/README.html), or `README.html` in the download.

<a id="an-illustration-not-a-measurement"></a>

## How to read the atlas

The viewer shows where a published atlas draws each region. It does not show what any region does.

- **One reference brain, left half.** The atlas was drawn on an averaged reference brain (the ICBM 2009b nonlinear symmetric MNI152 average), not on a person. It is nobody's brain. And it labels almost only the left side: all 141 regions have cubes on the left, 22 have some on the midline, 7 have some on the right. The 3D model draws the left. The little there is on the right can be read in the flat cuts.
- **The colours are a reading, not a recording.** A region can belong to more than one group, and a region with no colour is not idle: 81 of the 141 regions in the 3D model carry none.
- **The grid is half a millimetre.** Borders follow the atlas's cubes, so small regions look blocky. The small brainstem and hypothalamic nuclei that regulate the organs are not drawn separately. Most surfaces were smoothed a little: no point moved more than 0.125 mm.
- **A third of the atlas is drawn only when you ask.** The white matter of the forebrain (the bundles of nerve fibres that join regions) and five of its named bundles, nine fluid spaces (the ventricles and canals), the four regions of the smell pathway and the claustrum (a thin sheet of grey matter between the insula and the putamen) hold 2,255,724 of the atlas's 6,999,201 labelled voxels. **Show white matter and fluid spaces** draws fifteen of them in place, the white matter of the forebrain and the fluid spaces see-through; each of the twenty can be shown alone.
- **Nothing here has been validated**, scientifically or clinically. Distances and volumes describe the atlas's reference brain, not a patient. The viewer holds anatomy and code, and no recordings.

## The anatomy is the Allen Institute's

The regions, their names and their numbers come from the *Allen Human Reference Atlas — 3D, 2020* (version 1.0.0) by Song-Lin Ding, Joshua J. Royall, Susan M. Sunkin, Benjamin A. C. Facer, Phil Lesnar, Amy Bernard, Lydia Ng and Ed S. Lein, © 2019 Allen Institute for Brain Science, used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project kept the labelled left half, built the surfaces, and added the colours and the controls. The Allen Institute has not endorsed any of it.

The 3D drawing is done by [Three.js](https://github.com/mrdoob/three.js) (MIT licence). Everything this project wrote itself is dedicated to the public domain under [CC0 1.0](LICENSE), to the extent the project holds the rights.

[Licences and credits](RIGHTS.md) has the full credit, the list of changes, and what you must keep when you reuse any part.

<a id="the-talk-is-paused-its-scripts-are-published"></a>

## Presentation scripts

*I Know Kung Fu* takes its title from *The Matrix*. It begins with a test of whether recorded signals predict an independently measured movement. Later slides set out the evidence a claim of skill transfer would require. Slides 87 and 88 of 111 introduce Interoceptomics as a proposed field.

- **Technical script**, 114 pages: [PDF](docs/current/Interoceptomics-Script-Technical.pdf) · [DOCX](docs/current/Interoceptomics-Script-Technical.docx). Every step argued in full, with references.
- **Simple script**, 36 pages: [PDF](docs/current/Interoceptomics-Script-Simple.pdf) · [DOCX](docs/current/Interoceptomics-Script-Simple.docx). The essential spoken lines for the same slides.

[Follow the talk in either script](docs/current/README.md). In the Stage Guide, choose **Simple** or **Technical** under **Evidence and limits**. The links give the page number in each PDF.

The scripts describe the slides. We have withheld the slide deck because the rights to its illustrations remain unresolved.

<a id="three-projects-one-question"></a>

## The Brain2Body projects

Brain2Body studies how the brain directs movement and receives feedback from muscles and organs. Its three projects approach that problem through recordings, simulation and anatomical maps.

- **[NeuroTranslation](https://github.com/eliminatenoise/NeuroTranslation)** predicts one recording of the body from another, most of them of a movement: brain, nerve, muscle, force or motion, recorded by scientists who share their data openly. Every prediction is checked against what was actually recorded, and so far a signal's own recent past, above all a hand's own recent movement, has been the forecast to beat. [Open its pages in your browser](https://eliminatenoise.github.io/NeuroTranslation/START.html)
- **[NeuroSurge](https://github.com/eliminatenoise/NeuroSurge)** is a game for learning which part of the brain moves which part of the body. You look out from inside a body without skin. Turn your view to a coloured area of the brain in front of you, and the body part it controls moves; click a muscle and its area lights up. What the game's brain does is made up by the game's rules, not read from anyone's brain. [Play NeuroSurge in your browser](https://eliminatenoise.github.io/NeuroSurge/)
- **Interoceptomics**, this project, is a proposed field of science that would measure what the body senses of its own interior, a heartbeat or a breath, and then ask which nerve connections carry it. The experimental roadmap describes proposed studies. [The experiment guide](https://eliminatenoise.github.io/Interoceptomics/stages/) walks through the proposed experiments one step at a time, each beside a 3D sketch you can turn. [The atlas viewer](https://eliminatenoise.github.io/Interoceptomics/atlas/) is a 3D model of the left half of a human brain that you can turn, cut and measure. It is built from the Allen Institute's published map of the brain's regions: a map, not a measurement.

- The [original game integration proposal](https://github.com/eliminatenoise/NeuroSurge/pull/2) for NeuroTranslate 0.0 describes typed or spoken action commands, a camera-driven limb and access to movement recordings and fitted models. The separate [Movement mirror preview](https://eliminatenoise.github.io/NeuroTranslation/previews/neurosurge/) lets you choose a supported action and follow a visible limb with a camera. Using NeuroTranslate to drive the body across tasks remains a research goal.
- The experiment guide lays out the proposed experiments step by step, in two halves. Human movement (the “Small vision”) holds the movement tasks in people, where NeuroTranslation and the game meet; Animal learning (the “Big vision”) is Interoceptomics' road map: six proposed stages of experiments in animals, in 22 numbered steps. Several of NeuroTranslation's examples already sit inside the guide, among them two forecasts a quarter of a second ahead: the two angles of a person's right wrist as they steer a cursor to a target, from three of its models, and where a rat on a W-shaped track will be.

---

[Project page](https://eliminatenoise.github.io/Interoceptomics/) · [Atlas viewer](https://eliminatenoise.github.io/Interoceptomics/atlas/) · [Atlas Viewer release notes](downloads/atlas-viewer/RELEASE-NOTES.md) · [Atlas Viewer checksum](downloads/atlas-viewer/Interoceptomics-Atlas-Viewer.zip.sha256) · [Desktop shortcuts](LAUNCHERS.md) · [Repository facts in machine-readable form](PROJECT-CONTEXT.json)

[Machine-readable resources (JSON)](https://eliminatenoise.github.io/Interoceptomics/agent-resources.json)
