"""Build draft NEMA17 6810 holder book from the production CAD."""
import argparse
from collections import Counter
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
import yaml
import working_3mf
from working_tt_book import screw, nut, move

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'components'))
from motor_book import assembly_booklet, assembly_viewer
TOOLS=ROOT/'components/motor_book'
REPO='https://github.com/oomlout/oomlout_oobb_part_holder_motor_version_5'


def socket_screw(diameter,length,head_diameter,head_height):
    shaft=trimesh.creation.cylinder(radius=diameter/2,height=length,sections=32)
    shaft.apply_translation([0,0,-length/2])
    head=trimesh.creation.cylinder(radius=head_diameter/2,height=head_height,sections=32)
    head.apply_translation([0,0,head_height/2])
    return trimesh.util.concatenate([shaft,head])


def hex_nut(diameter,flats,height):
    mesh=trimesh.creation.annulus(r_min=diameter/2,r_max=flats/math.sqrt(3),height=height,sections=6)
    mesh.apply_transform(trimesh.transformations.rotation_matrix(math.pi/6,(0,0,1)))
    return mesh


def main(**kwargs):
    selected=kwargs.get('filter_text','')
    designs=[(ident,option) for ident,option in working_3mf.active_designs()
             if option['motor_type']=='stepper' and option.get('bearing_size')=='6810' and selected in ident]
    if not designs:raise ValueError('No NEMA17 6810 design matches filter')
    for ident,option in designs: build(ident,option)


def build(ident,option):
    import working_scad as cad
    folder=ROOT/'parts'/ident;output=ROOT/'build/draft_books'/ident;raw=output/'render/raw';cache=ROOT/'build/motor_books'/ident
    cache.mkdir(parents=True,exist_ok=True);raw.mkdir(parents=True,exist_ok=True)
    import oobb
    record=yaml.safe_load((folder/'working.yaml').read_bytes());detail=record['oobb_details']
    draft_thing=oobb.get_default_thing(type='nema17_book_placements')
    cad.get_holder_motor_stepper_nema17_assembly(draft_thing,**dict(detail,mode='3dpr'))
    places=draft_thing['piece_placements']
    checks=json.loads((ROOT/'source_file/nema17_6810_oomp_checks.json').read_bytes())
    definitions={
        'holder':('Motor plate',1,ident+'/holder',True),
        'housing':('Lower bearing shell',1,ident+'/bearing_housing',True),
        'cap':('Upper bearing shell',1,ident+'/bearing_cap',True),
        'disc':('Coupler nut disc',1,ident+'/coupler_nut_lid',True),
        'output':('Output base and journal',1,ident+'/output',True),
        'output_lid':('Output lid',1,ident+'/output_lid',True),
        'motor':('NEMA17 motor',1,'nema17_soyo_reference',False),
        'bearing':('6810 bearing',1,'hardware_bearing_6800_series_6810_size_50_mm_id_65_mm_od_7_mm_depth',False),
        'coupler':('5 mm flange coupler',1,'mechanical_coupler_flange_name_5_mm_bore',False),
        'nut_m3':('M3 nut',36,'hardware_nut_m3',False),
        'nut_m6':('M6 nut',32,'hardware_nut_m6',False),
        'motor_screw':('M3 × 6 countersunk',4,'hardware_screw_countersunk_hex_head_black_m3_diameter_6_mm_length',False),
        'stack_screw':('M3 × 10 countersunk',20,'hardware_screw_countersunk_hex_head_black_m3_diameter_10_mm_length',False),
        'lid_screw':('M3 × 12 countersunk',4,'hardware_screw_countersunk_hex_head_black_m3_diameter_12_mm_length',False),
        'flange_screw':('M3 × 15 countersunk',4,'unresolved_m3_countersunk_15_mm',False),
    }
    parts={}
    for key,(name,quantity,pid,printed) in definitions.items():
        item=dict(key=key,id=pid,name=name,quantity=quantity)
        if key=='motor':item['identity_source']='https://www.pololu.com/file/0J714/SY42STH38-1684A.pdf'
        elif key=='flange_screw':item['unresolved']='No verified OOMP record found for the specified M3 × 15 countersunk screw.'
        elif not printed:
            info=checks[pid]
            if not info['short_verified']:raise ValueError('Unverified OOMP link '+pid)
            item.update(identity_source=info['github'],md5=hashlib.md5(pid.encode()).hexdigest(),
                        md5_6_alpha=info['short_code'],short_url='https://oom.lt/a/'+info['short_code'])
        parts[key]=item
    objects=[]
    def add(key,mesh,role):
        path=cache/f'object_{len(objects):03}.stl';mesh.export(path)
        objects.append(dict(key=key,path=path,role=role));return len(objects)-1
    def add_printed(key,filename):
        spec=places[filename];rot=trimesh.transformations.euler_matrix(*np.radians(spec['print_rot']),axes='sxyz')
        matrix=trimesh.transformations.translation_matrix(spec['print_pos']) @ rot
        mesh=trimesh.load_mesh(folder/(filename+'.stl'));mesh.apply_transform(np.linalg.inv(matrix));mesh.apply_translation([0,0,spec['assembly_z']])
        return add(key,mesh,'black' if key in ('disc','output','output_lid') else 'teal')
    indices={}
    for key,filename in [('holder','holder'),('housing','bearing_housing'),('cap','bearing_cap'),('disc','coupler_nut_lid'),('output','output'),('output_lid','output_lid')]:indices[key]=[add_printed(key,filename)]
    for key,file in [('motor','reference_motor'),('bearing','reference_bearing'),('coupler','reference_coupler')]:indices[key]=[add(key,trimesh.load_mesh(folder/(file+'.stl')),'steel')]
    pitch=detail['motor_pitch_mm']/2
    indices['motor_screw']=[add('motor_screw',move(screw(6),(x,y,3)),'black') for x in (-pitch,pitch) for y in (-pitch,pitch)]
    m3=hex_nut(3,5.5,2.4);m6=hex_nut(6,10,5)
    lower=cad.nema17_6810_plate_joins();upper=cad.nema17_6810_shell_joins();flange=cad.nema17_flange_centers(**detail)
    output_nuts=cad.nema17_6810_output_nuts();lid_joins=cad.nema17_6810_output_lid_joins()
    indices['nut_m3']=[add('nut_m3',move(m3,(x,y,7.2)),'steel') for x,y in lower+upper]
    indices['nut_m3'] += [add('nut_m3',move(m3,(x,y,25.5)),'steel') for x,y in flange]
    indices['nut_m3'] += [add('nut_m3',move(m3,(x,y,33)),'steel') for x,y in output_nuts]
    indices['nut_m3'] += [add('nut_m3',move(m3,(x,y,27.8)),'steel') for x,y in lid_joins]
    indices['nut_m6']=[add('nut_m6',move(m6,(x,y,8.75)),'steel') for x,y in cad.nema17_6810_perimeter_nuts()]
    indices['nut_m6'] += [add('nut_m6',move(m6,(x,y,33)),'steel') for x,y in cad.nema17_6810_central_m6_nuts()]
    indices['stack_screw']=[add('stack_screw',move(screw(10),(x,y,0),True),'black') for x,y in lower]
    indices['stack_screw'] += [add('stack_screw',move(screw(10),(x,y,15)),'black') for x,y in upper]
    indices['lid_screw']=[add('lid_screw',move(screw(12),(x,y,37)),'black') for x,y in lid_joins]
    indices['flange_screw']=[add('flange_screw',move(screw(15),(x,y,37)),'black') for x,y in flange]
    groups=[
        ('Fasten the motor plate','Attach the plate to the NEMA17 motor with four M3 × 6 countersunk screws.',indices['holder']+indices['motor']+indices['motor_screw']),
        ('Prepare the lower shell','Load the twenty M3 joining nuts and twenty-four perimeter M6 nuts; fasten the lower shell with eight M3 × 10 screws from below.',indices['housing']+indices['nut_m3'][:20]+indices['nut_m6'][:24]+indices['stack_screw'][:8]),
        ('Prepare the flange coupler','Load four M3 nuts in the disc and press the disc onto the coupler barrel.',indices['coupler']+indices['disc']+indices['nut_m3'][20:24]),
        ('Assemble the output','Load eight M3 and eight M6 output nuts. Fit the lid using four M3 × 12 screws and four loose nuts underneath.',indices['output']+indices['output_lid']+indices['nut_m3'][24:36]+indices['nut_m6'][24:32]+indices['lid_screw']),
        ('Fasten the flange','Attach the flange to the output using four M3 × 15 countersunk screws into the disc nuts.',indices['flange_screw']),
        ('Fit the bearing and shell','Seat the 6810 bearing, slide the journal into it and place the upper shell loosely.',indices['bearing']+indices['cap']),
        ('Close the bearing housing','Lift the shell for access, tighten the coupler grub screw, lower the shell and fit the twelve upper M3 × 10 screws.',indices['stack_screw'][8:]),
    ]
    steps=[];jobs=[];acc=[]
    def job(name,used,introduced=()):
        scene=[]
        for i in used:
            item=objects[i];below=item['key']=='motor' or (item['key']=='stack_screw' and i in indices['stack_screw'][:8])
            offset=[0,0,-20 if below else 20] if i in introduced else [0,0,0]
            scene.append([str(item['path'].resolve()),item['role'],offset,[0,0,0]])
        jobs.append(dict(target=str((raw/(name+'.png')).resolve()),objects=scene,eye=[1.15,-1.55,1.35],size=820))
    for number,(title,action,group) in enumerate(groups,1):
        acc.extend(group)
        counts=dict(Counter(objects[i]['key'] for i in group))
        if len(counts)>5:raise ValueError('Too many distinct component types in one step')
        steps.append(dict(key=f'step_{number:02}',title=title,action=action,loose_parts=counts))
        job(f'step_{number:02}',acc,group if number>1 else ())
    if sorted(acc)!=list(range(len(objects))):raise ValueError('Missing or duplicate physical items')
    for key,item in parts.items():
        if sum(s['loose_parts'].get(key,0) for s in steps)!=item['quantity']:raise ValueError('Incorrect count '+key)
        job('part_'+key,[indices[key][0]])
    job('book_cover',acc)
    title='NEMA17 6810 bearing holder'
    book=dict(cover_title=title,cover_subtitle=f"{detail['width']} × {detail['height']} OOBB / 6810 bearing",
              logo_svg='source_file/assembly/oomlout-logo.svg',logo_symbol_subpaths=3,project_url=REPO,project_name=ident,
              details_title='Print and assembly',details=['Print all six pieces across both supplied plates.',
                  'The 6810 bearing is 50 × 65 × 7 mm; the flange coupler has a 5 mm bore.',
                  'The shell uses eight underside and twelve upper M3 × 10 joining screws.',
                  'Draft: the specified M3 × 15 countersunk screw has no verified OOMP record. Check its source before publication.',
                  'Physical fit, strength and load capacity are untested.', 'AI-generated CAD images and instructions. Errors possible.'],
              summary_title='Printed pieces',hardware_title='Motor and hardware',summary_step=True,summary_view='book_cover',
              signature_pages=4,viewer_layout='a4-landscape-four-step',viewer_start='page-01')
    dependencies=[folder/'3dpr.stl',folder/'working.yaml',ROOT/'working_nema17_6810_book.py',ROOT/'working_scad.py',ROOT/'NEMA17.md',ROOT/'source_file/nema17_6810_oomp_checks.json',ROOT/'source_file/assembly/oomlout-logo.svg']
    dependencies += [folder/(x+'.stl') for x in ('holder','bearing_housing','bearing_cap','coupler_nut_lid','output','output_lid','reference_motor','reference_bearing','reference_coupler')]
    dependencies += [ROOT/'working_tt_book.py', ROOT/'working_3mf.py', ROOT/'scad_help.py']
    dependencies += [TOOLS/x for x in ('render.py','style.json','assembly_booklet.py','assembly_book_sheets.py','assembly_book_pages.py','assembly_viewer.py','assembly_viewer.html','layout.py')]
    hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies}
    data=dict(style=json.loads((TOOLS/'style.json').read_bytes()),parts=parts,source_hashes=hashes,
              printed_keys=['holder','housing','cap','disc','output','output_lid'],configuration_title=title,
              steps=steps,physical_item_count=len(objects),source_sha256=hashes[f'parts/{ident}/3dpr.stl'],book=book)
    exe=shutil.which('blender')
    if not exe:raise FileNotFoundError('Blender is required')
    cachefile=cache/'render_hashes.json';prior=json.loads(cachefile.read_bytes()) if cachefile.is_file() else {}
    worker=hashlib.sha256((TOOLS/'render.py').read_bytes()).hexdigest()
    def digest(j):return hashlib.sha256((worker+json.dumps(j,sort_keys=True)+''.join(hashlib.sha256(Path(x[0]).read_bytes()).hexdigest() for x in j['objects'])).encode()).hexdigest()
    current={j['target']:digest(j) for j in jobs};pending=[j for j in jobs if prior.get(j['target'])!=current[j['target']] or not Path(j['target']).is_file()]
    if pending:
        spec=cache/'jobs.json';spec.write_text(json.dumps(pending),encoding='utf-8')
        with (cache/'render.log').open('w',encoding='utf-8') as log:subprocess.run([exe,'--background','--python-exit-code','1','--python',str(TOOLS/'render.py'),'--',str(spec)],stdout=log,stderr=subprocess.STDOUT,check=True)
    cachefile.write_text(json.dumps(current,indent=2),encoding='utf-8')
    assembly_booklet.publish(output=output,data=data);assembly_booklet.review_outputs(output=output,data=data);assembly_viewer.publish(output=output,data=data)
    with (output/'parts.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.writer(stream);writer.writerow(['part','quantity','id','md5','md5_6_alpha','short_url','identity_source'])
        for p in parts.values():writer.writerow([p['name'],p['quantity'],p['id'],p.get('md5',''),p.get('md5_6_alpha',''),p.get('short_url',''),p.get('identity_source','')])
    from PIL import Image
    thumbs=output/'thumbnails';thumbs.mkdir(exist_ok=True)
    for n in range(1,len(steps)+1):
        with Image.open(output/'cards'/f'step_{n:02}.png') as im:
            im=im.convert('RGB');im.thumbnail((480,480),Image.Resampling.LANCZOS);im.save(thumbs/f'step_{n:02}.png')
    print('Built',ident,'with',len(steps),'steps and',len(objects),'physical items',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--filter',dest='filter_text',default='');main(**vars(parser.parse_args()))
