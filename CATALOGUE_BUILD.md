# Motor-holder catalogue build

The editable source catalogue is `working_oomp_populate.py`; its records flow through `working_oomp.py` and `working_scad.py`. The generated production STL is `parts/<id>/3dpr.stl`. Keep existing specialist design and fit notes beside these general instructions.

## Print projects

Install `components/print_profiles/requirements.txt` and Bambu Studio. To rebuild the editable printer files and slice them:

```powershell
python working_3mf.py --slice
```

The combined catalogue is `output/main/`; per-design projects and `plates.yaml` are in each part folder. The publisher groups no more than nine plates in one 3MF. Each physical printed piece is an independent object. It keeps the production orientation and layout when they fit; oversized layouts are packed onto additional plates with safe margins. A full build updates both scopes. A filtered build changes only matching per-design projects and leaves the combined catalogue intact:

```powershell
python working_3mf.py --filter bearing_6705_clamshell_square --slice
```

The standard-servo kit has nine plates to retain the original print-by-object settings without a toolhead clearance conflict. The two square 6705 kits have two plates each because Studio reports a G-code conflict when all their pieces share one plate. Print every listed plate for a complete kit. The combined projects use the common P1S profile; the standard-servo and 6810 per-design projects retain their own saved profile settings. Historical hand-saved projects are retained as `working-original.3mf` in their part folders and are documented with their hashes in `source_file/print_profiles/README.md`. The historical 6810 geometry is not current.

The common profile allows tree supports on the model and for small overhangs, needed by the TT pinch-adapter trial. Check and remove supports carefully. Slicer validation records archive hashes, plate/object counts and warnings in `plates.yaml`; it is not a physical fit or strength test.

## Catalogue and CAD

```powershell
python working_navigation.py
python working_tt_book.py
python working_n20_book.py
python working_n20_bearing_book.py
python working_nema17_6705_books.py
python working_servo_standard_book.py
python working_servo_micro_book.py
python working_catalogue.py
python -m unittest -q test_print_projects
```

`working_navigation.py` uses the active populate definitions, copies each production STL byte for byte to its OOBB taxonomy leaf and preserves text outside generated markers. The `working_*_book*.py` scripts render their authored holder assembly books; `working_nema17_6705_books.py` covers both circular 6705 sizes. `working_catalogue.py` regenerates the project and part READMEs and links any completed assembly books.

For a full CAD export followed by print, navigation and README generation, with Bambu slicing:

```powershell
python action_make_all.py --slice
```

This build entry point does not launch Roboclick or CorelDRAW by default. It needs the OOBB version-five libraries, OpenSCAD and the project's Python dependencies. TT, NEMA17, N20 and servo plate generators explicitly retain the original 5 mm OOBB corner radius. Isolated rebuilds of representative direct and bearing mounts, N20 and both servo sizes matched the published meshes; the 6810 rebuild had identical triangles in a different STL face order. Check production geometry and specialist validation scripts after changing dimensions. Do not remove, recreate or overwrite the archived reference projects when updating print profiles.

## Unpublished NEMA17 drafts

`working_nema17_square_books.py` and `working_nema17_6810_book.py` write review drafts under `build/draft_books/`, outside the part folders. The square 6705 designs specify M3 × 15 socket-cap screws; the 6810 design specifies M3 × 15 countersunk screws. No matching OOMP records or working short links were found on 2 December 2026. Do not invent codes or publish these drafts as verified until the records are available or the user explicitly accepts the missing-record exception. These scripts deliberately stay out of the normal publication build.
