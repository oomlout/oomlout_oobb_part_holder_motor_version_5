"""Render a contact sheet of the vertical NEMA17 holders from production STLs."""
import math
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def render(folders):
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = 880
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .45
    scene.view_settings.view_transform = "AgX"

    def material(name, srgb, metallic, roughness):
        linear = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in srgb]
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*linear, 1)
        shader.inputs["Metallic"].default_value = metallic
        shader.inputs["Roughness"].default_value = roughness
        return mat

    teal = material("Bambu PLA Basic Turquoise 10605", (0, 177 / 255, 183 / 255), 0, .4)
    motor_body = material("Dark motor body", (.21, .22, .24), .35, .37)
    steel = material("Satin motor steel", (.67, .70, .73), .72, .31)

    def load_stl(path, mat):
        bpy.ops.wm.stl_import(filepath=str(path))
        obj = bpy.context.object
        obj.data.materials.append(mat)
        # Display Y as the vertical mounting direction and the shaft as horizontal.
        obj.rotation_euler.x = math.pi / 2
        return obj

    for name, position, power, size in [
        ("Key", (-65, -80, 100), 220000, 120),
        ("Front fill", (45, -100, -52), 110000, 100),
        ("Rim", (60, 70, 55), 165000, 85),
    ]:
        light = bpy.data.lights.new(name, "AREA")
        light.energy = power
        light.shape = "DISK"
        light.size = size
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        obj.location = position
        obj.rotation_euler = (-obj.location).to_track_quat("-Z", "Y").to_euler()

    camera = bpy.data.objects.new("Orthographic camera", bpy.data.cameras.new("Orthographic camera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.clip_end = 800
    aspect = scene.render.resolution_x / scene.render.resolution_y

    def capture(path, objects, direction):
        bpy.context.view_layer.update()
        rotation = Vector(direction).to_track_quat("Z", "Y")
        points = [rotation.inverted() @ (obj.matrix_world @ Vector(corner))
                  for obj in objects for corner in obj.bound_box]
        low = Vector(tuple(min(point[i] for point in points) for i in range(3)))
        high = Vector(tuple(max(point[i] for point in points) for i in range(3)))
        camera.location = rotation @ ((low + high) / 2 + Vector((0, 0, 220)))
        camera.rotation_euler = rotation.to_euler()
        camera.data.ortho_scale = 1.15 * max(high.x - low.x, (high.y - low.y) * aspect)
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    for folder in folders:
        holder = load_stl(folder / "holder.stl", teal)
        motor = load_stl(folder / "reference_motor.stl", motor_body)
        motor.data.materials.append(steel)
        for face in motor.data.polygons:
            if face.center.z >= -.01 or face.center.z <= -37.99:
                face.material_index = 1
        capture(folder / "vertical_installed.png", [holder, motor], (.7, -1, .43))
        motor.hide_render = True
        capture(folder / "vertical_edge.png", [holder], (.23, 1, -.55))
        for obj in (holder, motor):
            bpy.data.objects.remove(obj, do_unlink=True)


def main():
    from PIL import Image, ImageDraw, ImageFont
    from working_oomp_populate import NEMA17_NUT_POCKET_STYLES, apply_taxonomy, build_oomp_id, get_options

    options = [p for p in get_options() if p["motor_style"] == "nema17" and p["orientation"] == "vertical"]
    for option in options:
        apply_taxonomy(option)
    folders = [ROOT / "parts" / build_oomp_id(p) for p in options]
    subprocess.run(["blender", "-b", "-t", "8", "--python-exit-code", "1",
                    "-P", str(Path(__file__).resolve()), "--", *map(str, folders)], check=True)

    paper = "#f8f6f0"
    ink = "#19383b"
    sheet = Image.new("RGB", (1512, 1130), paper)
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 42)
    heading = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
    body = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 21)
    draw.text((36, 17), "NEMA 17 vertical and face plates", font=title, fill=ink)
    draw.text((36, 74), "Views from the rear motor face", font=body, fill=ink)
    draw.line((36, 109, 1476, 109), fill="#99aaa8", width=2)
    columns = list(NEMA17_NUT_POCKET_STYLES)
    rows = list(dict.fromkeys((p["width"], p["variant"]) for p in options))
    labels = ["No nut pockets", "M3 nut pockets", "M6 nut pockets"]
    for column, label in enumerate(labels):
        draw.text((420 + column * 418, 127), label, font=heading, fill=ink, anchor="mt")
    for option, folder in zip(options, folders):
        row = rows.index((option["width"], option["variant"]))
        column = columns.index(option["nut_pocket_style"])
        x, y = 242 + column * 418, 167 + row * 229
        if column == 0:
            layout = "Face plate" if option["variant"] == "face_direct" else "Vertical"
            draw.text((36, y + 77), f'{option["width"]}×{option["height"]} {layout.lower()}', font=heading, fill=ink)
            draw.text((36, y + 113), f'{option["depth"]:g} mm deep', font=body, fill=ink)
        with Image.open(folder / "vertical_edge.png") as source:
            panel = source.convert("RGBA")
            panel.thumbnail((390, 222), Image.Resampling.LANCZOS)
        sheet.paste(panel, (x + (356 - panel.width) // 2, y), panel)
    output = ROOT / "outputs/nema17/vertical_contact_sheet.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)
    print(output)


if __name__ == "__main__":
    if "--" in sys.argv:
        render([Path(folder) for folder in sys.argv[sys.argv.index("--") + 1:]])
    else:
        main()
