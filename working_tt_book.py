"""Build the TT V2 holder assembly book from its authored production geometry."""
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import trimesh
import working_3mf

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'components'))
from motor_book import assembly_booklet, assembly_viewer

IDENT = 'oobb_part_holder_motor_gear_tt_5_width_3_height_23d5_depth_bearing_6704_version2'
REPO = 'https://github.com/oomlout/oomlout_oobb_part_holder_motor_version_5'
TOOLS = ROOT / 'components/motor_book'
CACHE = ROOT / 'build/motor_books' / IDENT


def move(mesh, position=(0, 0, 0), flipped=False):
    mesh = mesh.copy()
    if flipped:
        mesh.apply_transform(trimesh.transformations.rotation_matrix(math.pi, (1, 0, 0)))
    mesh.apply_translation(position)
    return mesh


def screw(length):
    # Nominal M3 countersunk outline, matching render_tt_holder.py's head,
    # shaft and head-at-Z-zero convention; threads and hex socket are omitted.
    profile = [[0, -length], [1.28, -length], [1.5, .25-length],
               [1.5, -1.7], [2.9, -.15], [2.9, 0], [0, 0]]
    return trimesh.creation.revolve(profile, sections=40)


def nut():
    part = trimesh.creation.annulus(r_min=1.5, r_max=3.175, height=2.4, sections=6)
    part.apply_transform(trimesh.transformations.rotation_matrix(math.pi/6, (0, 0, 1)))
    part.apply_translation([0, 0, 1.2])
    return part


def main(**kwargs):
    option = dict(working_3mf.active_designs())[IDENT]
    folder = ROOT / 'parts' / IDENT
    output = folder / 'assembly'; raw = output / 'render/raw'
    CACHE.mkdir(parents=True, exist_ok=True); raw.mkdir(parents=True, exist_ok=True)
    checks = json.loads((ROOT/'source_file/tt_assembly_oomp_checks.json').read_text(encoding='utf-8'))
    definitions = {
        'holder': ('Holder', 1, IDENT+'/holder', True),
        'clamshell': ('Clamshell', 1, IDENT+'/clamshell', True),
        'bridge': ('Bearing bridge', 1, IDENT+'/bridge', True),
        'bearing_retainer': ('Bearing retainer', 1, IDENT+'/bearing_retainer', True),
        'motor': ('TT gear motor', 1, 'motor_dc_gearmotor_tt_plastic_gear_6_volt_48_to_1_reduction', False),
        'bearing': ('6704 bearing', 1, 'hardware_bearing_6700_series_6704_size_20_mm_id_27_mm_od_4_mm_depth', False),
        'nut': ('M3 nut', 10, 'hardware_nut_m3', False),
    }
    for n, count in ((16, 1), (20, 3), (25, 4), (30, 2)):
        definitions[f'screw_{n}'] = (f'M3 × {n} countersunk', count,
                                    f'hardware_screw_countersunk_hex_head_black_m3_diameter_{n}_mm_length', False)
    parts = {}
    for key, (name, qty, ident, printed) in definitions.items():
        part = dict(key=key, id=ident, name=name, quantity=qty)
        if not printed:
            check=checks[ident]; part['identity_source']=check['github']
            if check['short_verified']:
                part.update(md5=hashlib.md5(ident.encode()).hexdigest(), md5_6_alpha=check['short_code'],
                            short_url='https://oom.lt/a/'+check['short_code'])
        parts[key]=part
    objects=[]
    def add(key, mesh, role):
        path = CACHE / f'object_{len(objects):02}.stl'
        mesh.export(path)
        objects.append(dict(key=key, path=path, role=role))
        return len(objects)-1
    for key in ('holder','clamshell','bridge','bearing_retainer'):
        spec=option['pieces'][key]
        rot=trimesh.transformations.euler_matrix(*np.radians(spec['print_rot']), axes='sxyz')
        matrix=trimesh.transformations.translation_matrix(spec['print_offset']) @ rot
        mesh=trimesh.load_mesh(folder/(key+'.stl')); mesh.apply_transform(np.linalg.inv(matrix))
        add(key,mesh,'black' if key=='bridge' else 'teal')
    add('motor',trimesh.load_mesh(folder/'reference_motor.stl'),'yellow')
    add('bearing',trimesh.load_mesh(folder/'reference_bearing.stl'),'steel')
    axes=[(-18,0),(18,0),(0,-18),(0,18)]
    for x,y in axes: add('nut',move(nut(),(x,y,3.5 if x==-18 else .6)),'steel')
    for x in (-37.5,7.5):
        for y in (-15,15): add('nut',move(nut(),(x,y,4)),'steel')
    for y in (-8.8,8.8): add('nut',move(nut(),(-20.6,y,-22.9)),'steel')
    for x in (-37.5,7.5):
        for y in (-15,15): add('screw_25',move(screw(25),(x,y,-18),True),'black')
    for y in (-8.8,8.8): add('screw_30',move(screw(30),(-20.6,y,7)),'black')
    for x,y in axes:
        length=16 if x==-18 else 20
        add(f'screw_{length}',move(screw(length),(x,y,19.4 if x==-18 else 20)),'black')
    stages = [
        ('Load the upper nuts', 'Place the holder and load four bridge nuts and four shell nuts.', ['holder'], list(range(6,14))),
        ('Fit the motor and shell', 'Fit the TT motor, lower clamshell and two motor nuts; keep the lead exit and shafts clear.', ['motor','clamshell'], list(range(14,16))),
        ('Fasten the motor and shell', 'Fit four M3 × 25 shell screws from below and two M3 × 30 motor screws from above.', [], list(range(16,22))),
        ('Fit the bearing bridge', 'Place the bridge and seat the 6704 bearing.', ['bridge','bearing'], []),
        ('Fit the retainer', 'Add the bearing retainer and its three M3 × 20 screws and one rear M3 × 16 screw; check free rotation.', ['bearing_retainer'], list(range(22,26))),
    ]
    steps=[]; jobs=[]; all_so_far=[]
    def job(name, indices, introduced=()):
        scene=[]
        for i in indices:
            item=objects[i]
            # Only the newly introduced items are displaced, never arrows.
            below = item['key'] in ('clamshell', 'motor', 'screw_25') or (item['key'] == 'nut' and i in (14, 15))
            offset=[0,0,-18 if below else 18] if i in introduced and all_so_far else [0,0,0]
            scene.append([str(item['path'].resolve()),item['role'],offset,[0,0,0]])
        jobs.append(dict(target=str((raw/(name+'.png')).resolve()),objects=scene,eye=[1.15,-1.55,1.35],size=820))
    for n,(title,action,keys,extra) in enumerate(stages,1):
        group=[next(i for i,obj in enumerate(objects) if obj['key']==key) for key in keys]+extra
        counts={}
        for i in group: counts[objects[i]['key']]=counts.get(objects[i]['key'],0)+1
        if len(counts)>5: raise ValueError('Too many component types in one panel')
        all_so_far.extend(group)
        steps.append(dict(key=f'step_{n:02}',title=title,action=action,loose_parts=counts))
        job(f'step_{n:02}',all_so_far,group if n>1 else ())
    if sorted(all_so_far)!=list(range(len(objects))): raise ValueError('Physical inventory and steps differ')
    for key,p in parts.items():
        if sum(s['loose_parts'].get(key,0) for s in steps)!=p['quantity']: raise ValueError('Wrong quantity: '+key)
        job('part_'+key,[next(i for i,obj in enumerate(objects) if obj['key']==key)])
    job('book_cover',all_so_far)
    book=dict(cover_title='TT motor holder',cover_subtitle='5 × 3 OOBB / 6704 bearing',
              logo_svg='source_file/assembly/oomlout-logo.svg',logo_symbol_subpaths=3,
              project_url=REPO,project_name=IDENT,details_title='Print and assembly',
              details=['Print all four pieces in the supplied orientations.',
                       'Check the motor fit with the separate mounting trial before assembly.',
                       'The motor shown represents the Adafruit 3777 family; check the actual motor.',
                       'Optional shaft couplings are a separate print and are not included in this holder kit.',
                       'Physical fit and load capacity are untested.',
                       'AI-generated CAD images and instructions. Errors possible.'],
              summary_title='Printed pieces',hardware_title='Motor and hardware',summary_step=True,
              summary_view='book_cover',signature_pages=4,viewer_layout='a4-landscape-four-step',viewer_start='page-01')
    sources={}
    dependencies = [folder/'3dpr.stl', folder/'working.yaml', ROOT/'working_tt_book.py', ROOT/'working_oomp_populate.py', ROOT/'TT_V2.txt', ROOT/'source_file/tt_assembly_oomp_checks.json', ROOT/'source_file/assembly/oomlout-logo.svg']
    dependencies += [folder/(key+'.stl') for key in ('holder','clamshell','bridge','bearing_retainer','reference_motor','reference_bearing')]
    dependencies += [ROOT/'working_scad.py', ROOT/'scad_help.py']
    dependencies += [TOOLS/name for name in ('render.py','style.json','assembly_booklet.py','assembly_book_sheets.py','assembly_book_pages.py','assembly_viewer.py','assembly_viewer.html','layout.py')]
    for path in dependencies:
        sources[path.relative_to(ROOT).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    data=dict(style=json.loads((TOOLS/'style.json').read_bytes()),parts=parts,source_hashes=sources,
              printed_keys=['holder','clamshell','bridge','bearing_retainer'],configuration_title='TT motor holder',
              steps=steps,physical_item_count=len(objects),source_sha256=sources[f'parts/{IDENT}/3dpr.stl'],book=book)
    exe=shutil.which('blender')
    if not exe: raise FileNotFoundError('Blender is required for assembly renders')
    cache_file=CACHE/'render_hashes.json'
    previous=json.loads(cache_file.read_text(encoding='utf-8')) if cache_file.is_file() else {}
    worker=hashlib.sha256((TOOLS/'render.py').read_bytes()).hexdigest()
    def digest(job):
        return hashlib.sha256((worker + json.dumps(job,sort_keys=True) + ''.join(hashlib.sha256(Path(item[0]).read_bytes()).hexdigest() for item in job['objects'])).encode()).hexdigest()
    hashes={j['target']:digest(j) for j in jobs}
    pending=[j for j in jobs if previous.get(j['target'])!=hashes[j['target']] or not Path(j['target']).is_file()]
    if pending:
        spec=CACHE/'jobs.json'; spec.write_text(json.dumps(pending),encoding='utf-8')
        with (CACHE/'render.log').open('w',encoding='utf-8') as log:
            subprocess.run([exe,'--background','--python-exit-code','1','--python',str(TOOLS/'render.py'),'--',str(spec)],stdout=log,stderr=subprocess.STDOUT,check=True)
    cache_file.write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    assembly_booklet.publish(output=output,data=data)
    assembly_booklet.review_outputs(output=output,data=data)
    assembly_viewer.publish(output=output,data=data)
    with (output/'parts.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream);writer.writerow(['part','quantity','id','md5','md5_6_alpha','short_url','identity_source'])
        for item in parts.values(): writer.writerow([item['name'],item['quantity'],item['id'],item.get('md5',''),item.get('md5_6_alpha',''),item.get('short_url',''),item.get('identity_source','')])
    from PIL import Image
    thumbs=output/'thumbnails';thumbs.mkdir(exist_ok=True)
    for n in range(1,len(steps)+1):
        with Image.open(output/'cards'/f'step_{n:02}.png') as im:
            im=im.convert('RGB');im.thumbnail((480,480),Image.Resampling.LANCZOS);im.save(thumbs/f'step_{n:02}.png')
    print('Built',output,'with',len(steps),'steps and',len(objects),'physical items')


if __name__=='__main__':main()
