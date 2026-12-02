# Printer profiles and preserved references

`default.3mf` is the shared Bambu Lab P1S profile used for the new catalogue print projects. Automatic tree supports can start on the model, include non-critical regions and retain small overhangs; this supports the TT pinch-adapter test geometry. Inspect and remove supports carefully after printing.

The following are byte-for-byte copies of existing hand-saved projects. Keep these copies as references when updating the canonical per-part print projects:

- `servo-standard-original.3mf`: standard servo V2 project; SHA-256 `b91ebb65f326659ad0d4d56a4bd58996a90d3a83300c73ea70ab21cf3dd60a48`. Its original black/teal filament assignments and printing settings are design-specific.
- `nema17-6810-original.3mf`: NEMA17 6810 project; SHA-256 `edb1b8a660bcacc10df1d0aa33fd10ac69fca7ff587fc19cb2ca32a5e3f8331b`. This historical project does not match the current production STL and must not be used as the source of current geometry. Its printer settings remain useful as a reference.

Both originals are also preserved as `working-original.3mf` beside their respective part files. The new standard-servo kit uses nine separate plates to retain the original print-by-object setting while avoiding toolhead clearance conflicts. Do not treat these reference files as the current print kits.
