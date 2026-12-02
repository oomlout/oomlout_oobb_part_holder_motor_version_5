"""Generate concise motor-holder project and part pages from active records."""
from pathlib import Path
import re
import json
import sys
import yaml
import working_3mf
from working_navigation import rel, update

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'components/print_profiles'))
from print_project_readmes import render_part_print_summary

NOTICE = 'AI-generated CAD images and instructions. Errors possible.'
ORIGIN = ('This is an entirely AI-generated coding project. The source code is largely unreadable by humans, '
          'but usable generated files are included. It is published so others can use their own AI tools '
          'to understand, modify and regenerate the design.')
PAGES = 'https://oomlout.github.io/oomlout_oobb_part_holder_motor_version_5/'


def tidy(value):
    return re.sub(r'\s+', ' ', str(value)).replace('|', r'\|')


def guide_for(option):
    if option['motor_type'] == 'stepper': return 'NEMA17.md'
    if option['motor_type'] == 'servo': return 'SERVO_V2.md' if option['motor_style'] == 'standard' else 'SERVO_MICRO_V2.md'
    if option['motor_style'] == 'tt': return 'TT_V2.txt'
    return None


def main(**kwargs):
    records = list(working_3mf.active_designs())
    books = []
    for ident, option in records:
        folder = ROOT / 'parts' / ident
        part = yaml.safe_load((folder / 'working.yaml').read_text(encoding='utf-8'))
        title = tidy(part.get('name_proper', ident.replace('_', ' ').title()))
        lines = [f'# {title}', '', NOTICE, '', '## Summary', '',
                 'A 3D-printable OOBB motor-holder design or fit trial. Choose a version for the motor and mounting arrangement you need.', '', ORIGIN, '']
        image = folder / '3dpr.png'
        if image.is_file(): lines += [f'[![Print layout](3dpr.png)](./)', '']
        lines += ['## Details', '', f'**OOMP ID:** `{ident}`', '',
                  f"Motor: {tidy(option['motor_style'])} · Grid: {option['width']} × {option['height']} · Declared depth: {option['depth']} mm.", '']
        for key in ('fit_note', 'geometry_note'):
            if part.get(key): lines += [tidy(part[key]), '']
        lines += ['[Design description](working.yaml) · [Printable STL](3dpr.stl) · [Browse the catalogue](../../navigation_oobb/)', '', '## Parts', '']
        printed = render_part_print_summary(folder, folder, ROOT)
        if printed: lines += [printed, '']
        manifest_path = folder / 'assembly' / 'assembly_manifest.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.is_file() else None
        if manifest:
            lines += ['### Motor and hardware', '', '| Part | Quantity | OOMP |', '| --- | ---: | --- |']
            for key, item in manifest['parts'].items():
                if key in manifest['printed_keys']:
                    continue
                label = f"[{tidy(item['name'])}]({item['identity_source']})" if item.get('identity_source') else tidy(item['name'])
                code = f"[{item['md5_6_alpha']}]({item['short_url']})" if item.get('short_url') else 'See linked record'
                lines.append(f"| {label} | {item['quantity']} | {code} |")
            lines += ['', 'The motor link identifies the documented reference; check the dimensions of your own motor.', '']
        lines += ['## Assembly', '']
        book = folder / 'assembly' / 'assembly_instructions.pdf'
        html = book.with_suffix('.html')
        if book.is_file() and html.is_file():
            hosted = PAGES + f'parts/{ident}/assembly/assembly_instructions.html'
            lines += [f'[Open assembly instructions]({hosted}) · [Download PDF](assembly/assembly_instructions.pdf)', '']
            if manifest:
                for number, step in enumerate(manifest['steps'], 1):
                    lines += [f"{number}. **{tidy(step['title'])}** — {tidy(step['action'])}", '',
                              f"   [![Assembly step {number}](assembly/thumbnails/step_{number:02}.png)](assembly/cards/step_{number:02}.png)", '']
            books.append((title, ident, hosted))
        else:
            guide = guide_for(option)
            if guide and (ROOT / guide).is_file():
                lines += [f'[Motor-specific design and fitting notes](../../{guide})', '']
            else:
                lines += ['Select compatible motor and mounting hardware for the intended installation.', '']
        update(folder / 'README.md', '\n'.join(lines))
    sample = next((ident for ident, opt in records if opt['motor_type']=='servo' and opt['motor_style']=='standard' and opt['variant']=='version2'), records[0][0])
    lines = ['# OOBB motor holders', '',
             '3D-printable OOBB mounts, bearing holders and fit trials for NEMA17 steppers, standard and micro servos, and N20 and TT gear motors. The catalogue provides editable CAD, print-ready parts and project-specific fitting notes.', '', 'The designs use the [OOBB version 5 system and library](https://github.com/oomlout/oomlout_oobb_version_5). The TT holder references [Adafruit’s 3777 motor CAD](https://github.com/adafruit/Adafruit_CAD_Parts/tree/main/3777%20TT%20Motor).', '', ORIGIN, '', NOTICE, '',
             f'[![Motor-holder print layout](parts/{sample}/3dpr.png)](parts/{sample}/)', '',
             '## Browse', '', '[Browse motor-holder designs](navigation_oobb/)', '',
             'For dimensions, supported hardware and design assumptions, see [NEMA17](NEMA17.md), [standard servo V2](SERVO_V2.md), [micro servo V2](SERVO_MICRO_V2.md) and [TT V2](TT_V2.txt). Physical fit and load capacity have not been established by slicer checks.', '',
             '## 3D Print', '', 'The combined editable print projects are in [`output/main/`](output/main/), with the [readable plate index](output/main/README.md). Each design also has its own 3MF and `plates.yaml` in its part folder.', '']
    if books:
        lines += ['## Assembly', '', 'Open the guide for your chosen design.', '', '| Design | HTML guide | PDF |', '| --- | --- | --- |']
        for title, ident, hosted in books:
            lines += [f'| [{title}](parts/{ident}/) | [Open guide]({hosted}) | [Download PDF](parts/{ident}/assembly/assembly_instructions.pdf) |']
    update(ROOT/'README.md', '\n'.join(lines))
    print(f'Wrote project page and {len(records)} part pages; {len(books)} completed assembly books linked.')


if __name__ == '__main__': main()
