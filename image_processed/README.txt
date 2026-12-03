Processed images (EDF projections) for mitotic-index quantification

Folders: 	
20260928_GF_AP_NCT_MitoticIndex_BF_Hoechst.zip (HCT116) and
20261104_GF_AP_NCT_MitoticIndex_BF_Hoechst_Redo.zip (HT29)

Each contains 9 dish folders named <cell line>_<condition><A/B/C>
(e.g. HT29_AS2B; conditions EV, AS2, AS3), each with 12 fields x 2 channels.
File name ends: _ch00.tif = brightfield, _ch01.tif = Hoechst.

Images: 2048 x 2048, 16-bit, 0.32 um/pixel; Leica STELLARIS, 20x NA 0.75;
extended-depth-of-field projection from z-stacks (step 0.74 um) made in LAS X.
To reproduce the analysis, unzip both folders into the directory "image_processed"
and set MI_DATA_ROOT to it.

Code: https://github.com/gunar-f/Mitotic_Index_Analysis