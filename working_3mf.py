"""Build editable P1S projects from the current production motor-holder STLs.

The catalogue combines all active designs. Each physical component is a
selectable object, and oversize layouts are divided into multiple plates.
"""
import argparse
import copy
import json
from zipfile import ZipFile
from pathlib import Path
import sys

import numpy as np
import trimesh
import yaml
import working_oomp_populate as populate

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects
from project_summary import SummaryPlate, production_layout, xy

SERVO_STANDARD = "oobb_part_holder_motor_servo_standard_5_width_3_height_15_depth_bearing_6704_version2"
NEMA_6810 = "oobb_part_holder_motor_stepper_nema17_7_width_7_height_12_depth_bearing_6810_straight_6810"


def active_designs():
    for option in populate.get_options():
        option = copy.deepcopy(option)
        populate.apply_taxonomy(option)
        ident = populate.build_oomp_id(option)
        yield ident, option


def names_for(option, count):
    """Names follow the mesh order emitted by each production print exporter."""
    name = option["oobb_name"]
    variant = option["variant"]
    if option["motor_type"] == "servo" and variant == "version2":
        if option["motor_style"] == "standard":
            names = ["Bearing retainer", "Right clamp", "Left clamp", "Female rotor", "Clamshell", "Holder", "Output lid", "Right spacer", "Left spacer"]
        else:
            names = ["Bearing retainer", "Nut block 1", "Nut block 2", "Female rotor", "Bearing support", "Left clamp", "Right clamp", "Clamshell", "Holder", "Output lid"]
    elif option["motor_type"] == "stepper" and option.get("bearing_size") == "6705":
        names = (["Holder", "Output lid", "Output", "Bearing cap", "Bearing housing", "Hub"] if "square" in variant
                 else ["Holder", "Hub", "Output", "Bearing cap", "Bearing housing"])
        names += [f"Spacer {i}" for i in range(1, 5)]
    elif option["motor_type"] == "stepper" and option.get("bearing_size") == "6810":
        names = ["Holder", "Output lid", "Output", "Bearing cap", "Bearing housing", "Coupler nut lid"]
    elif option["motor_style"] == "tt" and variant == "version2":
        names = ["Bearing retainer", "Bridge", "Clamshell", "Holder"]
    elif option["motor_style"] == "tt" and variant == "testing_shaft_parts":
        names = ["Carrier", "Jaw B", "Jaw A", "Output lid"]
    elif option["motor_style"] == "tt" and variant == "testing_motor_mount":
        names = ["Seat C", "Seat A", "Seat B", "Nut bar"]
    elif option["motor_style"] == "tt" and variant == "shaft_fit_v2":
        names = ["Shaft D0 F0", "Shaft D2 F0", "Shaft D1 F0", "Shaft D0 F1", "Shaft D2 F1", "Shaft D1 F1", "Shaft D0 F2", "Shaft D2 F2", "Shaft D1 F2", "Depth 6", "Depth 7", "Depth 8", "Motor pocket"]
    elif option["motor_style"] == "tt" and variant == "coupling_tests_v2":
        names = ["Collet cap", "Jaw B", "Jaw A", "Plain adapter", "Pinch adapter", "Stock adapter", "Collet body", "Collet insert", "Carrier", "Output lid", "Legend"]
    elif option["motor_style"] == "n20" and option.get("holder_style") == "bearing_cassette":
        names = ["Holder", "Rear clamp", "Bearing cap", "Bearing lower", "Spacer 1", "Nut block 1", "Nut block 2", "Nut block 3", "Nut block 4", "Spacer 2", "Spacer 3", "Spacer 4"]
    elif option["motor_style"] == "n20" and option.get("holder_style") == "through_plate":
        names = ["Holder", "Rear clamp"]
    elif option["motor_style"] == "n20" and variant == "testing_taper_collet":
        names = ["Rotor", "Collet insert", "Collet cap"]
    elif option["motor_style"] == "n20" and variant == "fit_coupons":
        names = ["Shaft 0.00", "Shaft 0.05", "Shaft 0.10", "Shaft 0.15", "Motor 0.15", "Motor 0.25", "Motor 0.35", "M3 screw and nut", "M6 screw and nut"]
    elif count == 1:
        names = ["Printable part"]
    elif option["family"] == "fit_test" and option["motor_type"] == "servo":
        names = [f"Fit coupon {i}" for i in range(1, count + 1)]
    else:
        raise ValueError(f"No audited component names for {name}: {variant}, {count} pieces")
    if len(names) != count:
        raise ValueError(f"Mesh count changed for {name}: expected {len(names)}, got {count}")
    return names


def safe_shelf(pieces):
    """Pack bounding rectangles on 256 mm P1S beds, clear of exclusion zone."""
    plates = []
    remaining = list(pieces)
    while remaining:
        x, y, row_height = 23.0, 3.0, 0.0
        this = []
        next_remaining = []
        for label, mesh, filament in remaining:
            mesh = mesh.copy()
            width, height = mesh.extents[:2]
            if width > 230 or height > 250:
                raise ValueError(f"Object needs custom layout: {label}, {mesh.extents}")
            if x + width > 253:
                x, y, row_height = 23.0, y + row_height + 6, 0.0
            if y + height > 253:
                next_remaining.append((label, mesh, filament))
                continue
            mesh.apply_translation([x - mesh.bounds[0, 0], y - mesh.bounds[0, 1], -mesh.bounds[0, 2]])
            this.append((label, mesh, filament))
            x += width + 6
            row_height = max(row_height, height)
        if not this:
            raise ValueError("Unable to fit any remaining physical piece")
        plates.append(this)
        remaining = next_remaining
    return plates


def design_plates(ident, option):
    folder = ROOT / "parts" / ident
    source = folder / "3dpr.stl"
    description = yaml.safe_load((folder / "working.yaml").read_text(encoding="utf-8"))
    if description.get("id") != ident:
        raise ValueError(f"Description does not match {ident}")
    meshes = trimesh.load_mesh(source).split(only_watertight=False)
    if not meshes or any(not m.is_watertight or not m.is_volume for m in meshes):
        raise ValueError(f"Production mesh contains non-watertight pieces: {ident}")
    names = names_for(option, len(meshes))
    slots = [2 if ident == SERVO_STANDARD and name in ("Bearing retainer", "Holder") else 1 for name in names]
    if option["motor_style"] == "tt" and option["variant"] == "version2":
        # The documented TT render uses teal for the shell, holder and retainer;
        # its bridge is black. The yellow screw index is a surface finish only.
        slots = [1 if name == "Bridge" else 2 for name in names]
    pieces = list(zip(names, meshes, slots, strict=True))
    template = ROOT / "source_file/print_profiles/default.3mf"
    with ZipFile(template) as archive:
        settings = json.loads(archive.read("Metadata/project_settings.config"))
    bed = xy(settings["printable_area"]).max(axis=0)
    excluded = [(region.min(axis=0), region.max(axis=0))
                for region in xy(settings.get("bed_exclude_area", [])).reshape(-1, 4, 2)]
    try:
        production_layout([(label, mesh) for label, mesh, slot in pieces], bed, excluded,
                          float(settings["printable_height"]))
        groups, center_layout = [pieces], True
    except ValueError:
        groups, center_layout = safe_shelf(pieces), False
    if option["motor_type"] == "stepper" and option.get("bearing_size") == "6705" and "square" in option["variant"]:
        # A single ten-piece plate triggers a Studio G-code conflict even when
        # its mesh outlines do not overlap. Two tested groups slice cleanly.
        groups = safe_shelf(pieces[:5]) + safe_shelf(pieces[5:])
        center_layout = False
    if ident == SERVO_STANDARD:
        # The hand-saved profile prints by object. Separate the physical pieces
        # so the P1S toolhead-clearance check succeeds without changing it.
        groups = [[piece] for piece in pieces]
        center_layout = True
    rows = []
    for number, group in enumerate(groups, 1):
        name = description.get("name_proper", ident)
        if len(groups) > 1:
            name += f" — plate {number} of {len(groups)}"
        notes = "Print in the supplied orientation."
        if len(groups) > 1:
            notes += " Print every plate for the complete design."
        if ident == SERVO_STANDARD:
            notes += " Separate plates preserve the original print-by-object profile."
        if option["motor_style"] == "tt" and option["variant"] == "version2":
            notes += " Use black filament in slot 1 and teal in slot 2."
        rows.append(SummaryPlate(ident, name, [(label, mesh) for label, mesh, slot in group],
                                 [source.relative_to(ROOT).as_posix()], notes,
                                 filaments=[slot for label, mesh, slot in group],
                                 keep_layout=True, center_layout=center_layout))
    return rows


def main(*, filter_text="", slice_profiles=False):
    designs = list(active_designs())
    plates = []
    for ident, option in designs:
        if filter_text and filter_text not in ident:
            continue
        plates.extend(design_plates(ident, option))
    templates = {
        SERVO_STANDARD: ROOT / "source_file/print_profiles/servo-standard-original.3mf",
        NEMA_6810: ROOT / "source_file/print_profiles/nema17-6810-original.3mf",
    }
    indexes = publish_print_projects(plates=plates, repo_root=ROOT, title="OOBB motor holders",
                                     template=ROOT / "source_file/print_profiles/default.3mf",
                                     part_templates=templates, full_catalogue=not filter_text)
    if slice_profiles:
        slice_print_projects(indexes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", dest="filter_text", default="")
    parser.add_argument("--slice", dest="slice_profiles", action="store_true")
    main(**vars(parser.parse_args()))
