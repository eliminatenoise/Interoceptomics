# Backslash of the Brain

This directory builds the illustrated neuroanatomy atlas. The [plate register](plates.json) lists the published figures, credits, licences and image checksums. Select a published figure in the PDF to open its source online. Select the cover or a companion image to find the corresponding view in the offline directions. The cover shows three structures on their own. The companion starts with the surrounding brain in view. Extract Backslash-Atlas.zip and run Linux.sh, macOS.command or Windows.cmd with Python 3.10+. The launcher prints the loopback address.

## Build

Use Python 3.10 or newer, ReportLab 4, Pillow and Liberation Sans. Supply the directory containing `LiberationSans-Regular.ttf` and `LiberationSans-Bold.ttf`.

```sh
python -m pip install reportlab Pillow
python -B build.py --font-dir /usr/share/fonts/liberation backslash-neuroanatomy-atlas.pdf
```

The build uses the local assets supplied here. The independent axial, coronal, sagittal, donor and teaching figures retain their original orientations, labels and scale bars. PDF compression and resizing for the page are the only changes to those plates.

## Figure use

- The PDF and the plate register identify the authors and the published figures or plates. The hypothalamus illustration is [Figure 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC7492465/pdf/#page=7) from [Neudorfer and colleagues](https://doi.org/10.1038/s41597-020-00644-6). Their [template diagram](https://pmc.ncbi.nlm.nih.gov/articles/PMC7492465/pdf/#page=3) accounts for the ten scans excluded from the original 1,000. Where an article states Creative Commons Attribution without a version in its notice, the registry links that notice.
- OpenStax College, Rice University, supplies the three 2013 teaching figures under CC BY 3.0. Iacono and colleagues dedicated the MIDA paper to the public domain under CC0; their thalamic boundaries derive from the digitized Morel atlas.
- The cover uses [a separate view of the two arches](assets/view-arches.png). Interoceptomics isolated, smoothed, simplified, lit and coloured three surfaces from the left hemisphere and midline. Teal marks the corpus callosum (10561). Darker violet marks the anterior cingulate gyrus (12157) and lighter violet the posterior cingulate gyrus (12158). The other model images come from the offline Backslash companion. The earlier captures on page 3 retain their original colours.
- Brain surfaces and source sections come from Song-Lin Ding, Joshua J. Royall, Susan M. Sunkin, Benjamin A. C. Facer, Phil Lesnar, Amy Bernard, Lydia Ng and Ed S. Lein (© 2019 Allen Institute for Brain Science), [Allen Human Reference Atlas – 3D, 2020, version 1.0.0, RRID:SCR_017764](https://download.alleninstitute.org/informatics-archive/allen_human_reference_atlas_3d_2020/version_1/). See the [Allen atlas notes](https://download.alleninstitute.org/informatics-archive/allen_human_reference_atlas_3d_2020/version_1/README.pdf) and the [anatomical classification](https://doi.org/10.1002/cne.24080). The separate brainstem sections come from [Coulombe and colleagues](https://doi.org/10.3389/fnana.2021.627656). Plates 5, F and 37 carry their printed identifiers. The four organ groups come from [Browne and Schlehlein, 3D Reference Organ Set for Female v1.10](https://cdn.humanatlas.io/digital-objects/ref-organ/united-female/v1.10/metadata.json). Browse the sets in the [HRA 3D Reference Library](https://humanatlas.io/3d-reference-library). These anatomical sources use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The companion selects a view and colours visible landmarks. Each source keeps its own reference frame.
- The blood-pressure feedback diagram was drawn for this atlas. The prior StatPearls baroreflex image uses CC BY-NC-ND. Its source is linked on the pressure-feedback page. Hardy and Korstanje credit BioRender for their illustrations; their paper is linked. Hazart and colleagues’ gut illustration adapts an earlier figure. This edition uses Overton and colleagues’ human pelvic dissection and Sun and colleagues’ microscopy of mouse, macaque and human colon.
