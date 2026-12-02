"""Contact sheet of the current straight NEMA17 mounts."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from working_oomp_populate import get_options, apply_taxonomy, build_oomp_id


def main():
    root = Path(__file__).resolve().parent
    output = root / "outputs/nema17"
    output.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (1500, 1400), "#f7f7f7")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 21)
    title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
    small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18)
    draw.text((28, 16), "Straight NEMA17 motor holders", fill="#19383b", font=title)
    draw.text((28, 66), "Base plates and bearing clamshells with flush M3 motor screws", fill="#46666a", font=font)
    for option in get_options():
        if option["motor_style"] != "nema17" or option["orientation"] != "straight":
            continue
        if option["support"] == "direct" and option["nut_pocket_style"] != "no_nut_pocket":
            continue
        apply_taxonomy(option)
        support = option["support"]
        if option["variant"] == "straight_slotted":
            row, column = 2, 2
        elif support == "direct":
            row = {(5, 3): 0, (5, 5): 1, (7, 3): 2}[option["width"], option["height"]]
            column = 0
        else:
            row = {3: 0, 5: 1, 7: 2}[option["height"]]
            column = 1 if support == "6810" or option["output_style"] == "circle" else 2
        folder = root / "parts" / build_oomp_id(option)
        preview = Image.open(folder / "assembly.png").convert("RGB")
        preview.thumbnail((496, 335))
        x, y = column * 500, 110 + row * 410
        sheet.paste(preview, (x + (500 - preview.width) // 2, y))
        label = {"direct": "Base plate", "6810": "6810 / 12 mm clamshell"}.get(support)
        if option["variant"] == "straight_slotted":
            label = "Slotted base plate"
        if support == "6705":
            label = "6705 circular" if option["output_style"] == "circle" else "6705 raised 3×3 square"
        draw.text((x + 20, y + 337), f'{option["width"]}×{option["height"]} / ' + label, fill="#19383b", font=font)
        if support == "direct":
            width, height = option["width"] * 15 - 1, option["height"] * 15 - 1
            draw.text((x + 20, y + 369), f"{width} × {height} × 6 mm", fill="#46666a", font=small)
        elif support == "6705":
            detail = "2-piece rotor • 4 embedded M3 output nuts" if option["output_style"] == "circle" else "3-piece rotor • 8 embedded M3 output nuts"
            draw.text((x + 20, y + 369), detail, fill="#46666a", font=small)
        elif support == "6810":
            draw.text((x + 20, y + 369), "Lip-free journal • M6 nuts on central 3×3", fill="#46666a", font=small)
    draw.text((28, 1370), "Reference hardware shown. Physical fit and load capacity remain untested.", fill="#46666a", font=small)
    sheet.save(output / "overview.png")
    print(output / "overview.png")


if __name__ == "__main__":
    main()
