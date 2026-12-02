"""Build the two-piece N20 through-plate holder's illustrated assembly book."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import trimesh
import yaml
import working_3mf
import n20_holders
from working_tt_book import screw, nut, move

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'components'))
from motor_book import assembly_booklet, assembly_viewer

IDENT='oobb_part_holder_motor_gear_n20_3_width_3_height_6_depth_through_plate_front_screw_clamp'
REPO='https://github.com/oomlout/oomlout_oobb_part_holder_motor_version_5'
TOOLS=ROOT/'components/motor_book'
CACHE=ROOT/'build/motor_books'/IDENT


def main(**kwargs):
    folder=ROOT/'parts'/IDENT;output=folder/'assembly';raw=output/'render/raw'
    CACHE.mkdir(parents=True,exist_ok=True);raw.mkdir(parents=True,exist_ok=True)
    detail=yaml.safe_load((folder/'thing.yaml').read_bytes())
    placements=detail['thing']['piece_placements']; params=detail['oobb_details']
    checks=json.loads((ROOT/'source_file/n20_assembly_oomp_checks.json').read_bytes())
    definitions={
        'holder':('Front holder',1,IDENT+'/holder',True),
        'rear_clamp':('Rear clamp',1,IDENT+'/rear_clamp',True),
        'motor':('N20 gear motor',1,'n20_pololu_reference',False),
        'face_screw':('M1.6 × 4 countersunk',2,'hardware_screw_countersunk_philips_black_m1_6_diameter_4_mm_length',False),
        'clamp_screw':('M3 × 35 countersunk',2,'hardware_screw_countersunk_hex_head_black_m3_diameter_35_mm_length',False),
        'nut':('M3 nut',2,'hardware_nut_m3',False),
    }
    parts={}
    for key,(name,qty,ident,printed) in definitions.items():
        row=dict(key=key,id=ident,name=name,quantity=qty)
        if key=='motor':
            row['identity_source']='https://www.pololu.com/category/60/micro-metal-gearmotors'
        elif not printed:
            c=checks[ident];row['identity_source']=c['github']
            if not c['short_verified']: raise ValueError('Unverified short link '+ident)
            row.update(md5=hashlib.md5(ident.encode()).hexdigest(),md5_6_alpha=c['short_code'],short_url='https://oom.lt/a/'+c['short_code'])
        parts[key]=row
    objects=[]
    def add(key,mesh,role):
        path=CACHE/f'object_{len(objects):02}.stl';mesh.export(path)
        objects.append(dict(key=key,path=path,role=role));return len(objects)-1
    for key in ('holder','rear_clamp'):
        spec=placements[key]; rotation=trimesh.transformations.euler_matrix(*np.radians(spec['print_rot']),axes='sxyz')
        transform=trimesh.transformations.translation_matrix(spec['print_pos']) @ rotation
        mesh=trimesh.load_mesh(folder/(key+'.stl'));mesh.apply_transform(np.linalg.inv(transform));add(key,mesh,'teal')
    add('motor',trimesh.load_mesh(folder/'reference_motor.stl'),'steel')
    faces=trimesh.load_mesh(folder/'reference_face_fasteners.stl').split(only_watertight=False)
    if len(faces)!=2:raise ValueError('Expected two separate M1.6 face screws')
    for mesh in faces:add('face_screw',mesh,'black')
    rear_bottom=-n20_holders.contact_length(params)-params['rear_clamp_depth_mm']+params['rear_nut_recess_mm']
    for x in params['clamp_centers_x_mm']:add('nut',move(nut(),(x,0,rear_bottom)),'steel')
    for x in params['clamp_centers_x_mm']:add('clamp_screw',move(screw(params['rear_clamp_screw_length_mm']),(x,0,3)),'black')
    groups=[
        ('Fit the motor to the face plate','Place the motor behind the front holder and fit two M1.6 × 4 countersunk face screws.',[0,2,3,4]),
        ('Fit the rear clamp','Seat two M3 nuts in the rear clamp and fit it to the motor end.',[1,5,6]),
        ('Tighten the clamp','Insert two M3 × 35 countersunk screws from the front and snug evenly.',[7,8]),
    ]
    steps=[];jobs=[];acc=[]
    def job(name,indices,introduced=()):
        scene=[]
        for i in indices:
            obj=objects[i];below=obj['key'] in ('motor','rear_clamp','nut')
            shift=[0,0,-15 if below else 15] if i in introduced else [0,0,0]
            scene.append([str(obj['path'].resolve()),obj['role'],shift,[0,0,0]])
        jobs.append(dict(target=str((raw/(name+'.png')).resolve()),objects=scene,eye=[1.15,-1.55,1.35],size=820))
    for n,(title,action,group) in enumerate(groups,1):
        counts={}
        for i in group:counts[objects[i]['key']]=counts.get(objects[i]['key'],0)+1
        acc.extend(group);steps.append(dict(key=f'step_{n:02}',title=title,action=action,loose_parts=counts))
        job(f'step_{n:02}',acc,group if n>1 else ())
    if sorted(acc)!=list(range(len(objects))):raise ValueError('Steps differ from inventory')
    for key,p in parts.items():
        if sum(s['loose_parts'].get(key,0) for s in steps)!=p['quantity']:raise ValueError('Incorrect quantity '+key)
        job('part_'+key,[next(i for i,o in enumerate(objects) if o['key']==key)])
    job('book_cover',acc)
    book=dict(cover_title='N20 motor holder',cover_subtitle='3 × 3 OOBB / front and rear clamp',
              logo_svg='source_file/assembly/oomlout-logo.svg',logo_symbol_subpaths=3,project_url=REPO,
              project_name=IDENT,details_title='Print and assembly',
              details=['Print the front holder and rear clamp in the supplied orientations.',
                       'The default rear clamp fits the 25–30 mm motor length range.',
                       'Check the motor and shaft fit with the separate test coupons first.',
                       'Use M1.6 face screws of the specified length; avoid bottoming in the gearbox.',
                       'Physical fit, clamp torque and strength are untested.',
                       'AI-generated CAD images and instructions. Errors possible.'],
              summary_title='Printed pieces',hardware_title='Motor and hardware',summary_step=True,summary_view='book_cover',
              signature_pages=4,viewer_layout='a4-landscape-four-step',viewer_start='page-01')
    dependencies=[folder/'3dpr.stl',folder/'thing.yaml',ROOT/'working_n20_book.py',ROOT/'n20_holders.py',ROOT/'source_file/n20_assembly_oomp_checks.json',ROOT/'source_file/assembly/oomlout-logo.svg']
    dependencies += [folder/(x+'.stl') for x in ('holder','rear_clamp','reference_motor','reference_face_fasteners')]
    dependencies += [ROOT/'working_tt_book.py', ROOT/'working_3mf.py', ROOT/'n20.py']
    dependencies += [ROOT/'working_scad.py', ROOT/'scad_help.py']
    dependencies += [TOOLS/x for x in ('render.py','style.json','assembly_booklet.py','assembly_book_sheets.py','assembly_book_pages.py','assembly_viewer.py','assembly_viewer.html','layout.py')]
    hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies}
    data=dict(style=json.loads((TOOLS/'style.json').read_bytes()),parts=parts,source_hashes=hashes,
              printed_keys=['holder','rear_clamp'],configuration_title='N20 motor holder',steps=steps,
              physical_item_count=len(objects),source_sha256=hashes[f'parts/{IDENT}/3dpr.stl'],book=book)
    exe=shutil.which('blender')
    if not exe:raise FileNotFoundError('Blender is required')
    cache=CACHE/'render_hashes.json';prior=json.loads(cache.read_bytes()) if cache.is_file() else {}
    worker=hashlib.sha256((TOOLS/'render.py').read_bytes()).hexdigest()
    def digest(j):return hashlib.sha256((worker+json.dumps(j,sort_keys=True)+''.join(hashlib.sha256(Path(x[0]).read_bytes()).hexdigest() for x in j['objects'])).encode()).hexdigest()
    current={j['target']:digest(j) for j in jobs};pending=[j for j in jobs if prior.get(j['target'])!=current[j['target']] or not Path(j['target']).is_file()]
    if pending:
        spec=CACHE/'jobs.json';spec.write_text(json.dumps(pending),encoding='utf-8')
        with (CACHE/'render.log').open('w',encoding='utf-8') as log:subprocess.run([exe,'--background','--python-exit-code','1','--python',str(TOOLS/'render.py'),'--',str(spec)],stdout=log,stderr=subprocess.STDOUT,check=True)
    cache.write_text(json.dumps(current,indent=2),encoding='utf-8')
    assembly_booklet.publish(output=output,data=data);assembly_booklet.review_outputs(output=output,data=data);assembly_viewer.publish(output=output,data=data)
    with (output/'parts.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream);writer.writerow(['part','quantity','id','md5','md5_6_alpha','short_url','identity_source'])
        for p in parts.values():writer.writerow([p['name'],p['quantity'],p['id'],p.get('md5',''),p.get('md5_6_alpha',''),p.get('short_url',''),p.get('identity_source','')])
    from PIL import Image
    thumbs=output/'thumbnails';thumbs.mkdir(exist_ok=True)
    for n in range(1,len(steps)+1):
        with Image.open(output/'cards'/f'step_{n:02}.png') as im:
            im=im.convert('RGB');im.thumbnail((480,480),Image.Resampling.LANCZOS);im.save(thumbs/f'step_{n:02}.png')
    print('Built',output,'with',len(steps),'steps and',len(objects),'physical items')


if __name__=='__main__':main()
