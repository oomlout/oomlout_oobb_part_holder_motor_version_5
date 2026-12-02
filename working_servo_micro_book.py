"""Build the micro-servo V2 holder book from its installed-position CAD."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import trimesh
import servo_micro_v2 as servo
from working_tt_book import screw, nut, move
from working_nema17_6705_books import socket_screw

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'components'))
from motor_book import assembly_booklet, assembly_viewer
TOOLS=ROOT/'components/motor_book'
REPO='https://github.com/oomlout/oomlout_oobb_part_holder_motor_version_5'
IDENT='oobb_part_holder_motor_servo_micro_4_width_3_height_14d2_depth_bearing_6704_version2'


def main(**kwargs):
    folder=ROOT/'parts'/IDENT;output=folder/'assembly';raw=output/'render/raw';cache=ROOT/'build/motor_books'/IDENT
    cache.mkdir(parents=True,exist_ok=True);raw.mkdir(parents=True,exist_ok=True)
    checks=json.loads((ROOT/'source_file/servo_assembly_oomp_checks.json').read_bytes());d=servo.dimensions(); grid=[site for site in servo.grid_layout('retainer') if site['embedded_nut']]; ngrid=len(grid)
    definitions={
      'holder':('Main holder',1,IDENT+'/holder',True),
      'retainer':('Bearing retainer',1,IDENT+'/bearing_retainer',True),
      'rotor':('Female rotor',1,IDENT+'/female_rotor',True),
      'lid':('Output lid',1,IDENT+'/output_lid',True),
      'shell':('Clamshell',1,IDENT+'/clamshell',True),
      'clamp':('Ear bracket',2,IDENT+'/clamp_pair',True),
      'nut_block':('Nut block',2,IDENT+'/nut_block_pair',True),
      'support':('Bearing support ring',1,IDENT+'/bearing_support',True),
      'motor':('Micro servo',1,'servo_sg90_reference',False),
      'bearing':('6704 bearing',1,'hardware_bearing_6700_series_6704_size_20_mm_id_27_mm_od_4_mm_depth',False),
      'horn_screw':('Servo horn screw',1,'servo_supplied_horn_screw',False),
      'nut':('M3 nut',14+ngrid,'hardware_nut_m3',False),
      'output_screw':('M3 × 10 countersunk',2,'hardware_screw_countersunk_hex_head_black_m3_diameter_10_mm_length',False),
      'mount_screw':('M3 × 30 countersunk',4,'hardware_screw_countersunk_hex_head_black_m3_diameter_30_mm_length',False),
      'cover_screw':('M3 × 25 socket',4,'hardware_screw_socket_cap_hex_head_black_m3_diameter_25_mm_length',False),
    }
    parts={}
    for key,(name,quantity,pid,printed) in definitions.items():
        item=dict(key=key,id=pid,name=name,quantity=quantity)
        if key in ('motor','horn_screw'):item['identity_source']='https://towerpro.com.tw/product/sg90-7/'
        elif not printed:
            c=checks[pid]
            if not c['short_verified']:raise ValueError('Unverified hardware '+pid)
            item.update(identity_source=c['github'],md5=hashlib.md5(pid.encode()).hexdigest(),md5_6_alpha=c['short_code'],short_url='https://oom.lt/a/'+c['short_code'])
        parts[key]=item
    objects=[]
    def add(key,mesh,role):
        p=cache/f'object_{len(objects):03}.stl';mesh.export(p);objects.append(dict(key=key,path=p,role=role));return len(objects)-1
    indices={}
    for key,files,role in [
      ('holder',['installed_holder'],'teal'),('retainer',['installed_bearing_retainer'],'teal'),
      ('rotor',['installed_female_rotor'],'black'),('lid',['installed_output_lid'],'black'),
      ('shell',['installed_clamshell'],'black'),('clamp',['installed_clamp_left','installed_clamp_right'],'black'),
      ('nut_block',['installed_nut_block_left','installed_nut_block_right'],'black'),
      ('support',['installed_bearing_support'],'teal'),
      ('motor',['reference_servo_sg90'],'black'),('bearing',['reference_bearing'],'steel'),
      ('horn_screw',['reference_retention_sg90'],'steel')]:
        indices[key]=[]
        for name in files:
            mesh=trimesh.load_mesh(folder/(name+'.stl'))
            if key in ('clamp','nut_block'):
                # SG90 ears are 1 mm thinner than the nominal 2.5 mm datum.
                mesh.apply_translation([0,0,2.5-servo.reference()['profiles']['sg90']['tab_thickness']])
            indices[key].append(add(key,mesh,role))
    indices['nut']=[]
    cover_bottom=d['cover_screw_head']+d['cover_screw_length']-2.7
    indices['nut'] += [add('nut',move(nut(),(x,y,cover_bottom)),'steel') for x,y in servo.cover_joins()]
    indices['nut'] += [add('nut',move(nut(),(site['x'],site['y'],d['retainer_bottom']+.1)),'steel') for site in grid]
    indices['nut'] += [add('nut',move(nut(),(x,y,d['nut_bottom']+.1)),'steel') for x,y in servo.mechanics.output_positions()]
    clamp_nuts=trimesh.load_mesh(folder/'reference_clamp_nuts_sg90.stl').split(only_watertight=False)
    if len(clamp_nuts)!=4:raise ValueError('Expected four SG90 clamp nuts')
    indices['nut'] += [add('nut',mesh,'steel') for mesh in clamp_nuts]
    diagonal=servo.mechanics.output_joins()
    indices['nut'] += [add('nut',move(nut(),(x,y,d['output_join_nut_top']-2.5)),'steel') for x,y in diagonal]
    indices['output_screw']=[add('output_screw',move(screw(10),(x,y,d['output_top'])),'black') for x,y in diagonal]
    indices['mount_screw']=[add('mount_screw',move(screw(30),(x,y,d['servo_head_top'])),'black') for x,y in servo.clamp_joins()]
    cap=socket_screw(3,25,5.5,3)
    indices['cover_screw']=[add('cover_screw',move(cap,(x,y,d['cover_screw_head']),True),'black') for x,y in servo.cover_joins()]
    nuts=indices['nut'];offset=4+ngrid
    clamp_nut_indices=nuts[offset+4:offset+8]
    groups=[
      ('Load the bearing plate nuts','Load four cover nuts and the available captive grid nuts into the bearing retainer.',indices['retainer']+nuts[:offset]),
      ('Assemble the rotor','Load the four output nuts and two connector nuts; join the rotor and lid with two M3 × 10 countersunk screws.',indices['rotor']+indices['lid']+nuts[offset:offset+4]+nuts[offset+8:offset+10]+indices['output_screw']),
      ('Seat the bearing','Fit the 6704 bearing, support ring and lower holder to the assembled rotor and retainer.',indices['bearing']+indices['support']+indices['holder']),
      ('Fit the servo and brackets','Fit the servo, two ear brackets and two nut blocks with four M3 nuts.',indices['motor']+indices['clamp']+indices['nut_block']+clamp_nut_indices),
      ('Secure the servo','Fit four M3 × 30 countersunk servo screws and the servo-supplied horn screw; check socket engagement.',indices['mount_screw']+indices['horn_screw']),
      ('Close the clamshell','Route the cable and fit the clamshell with four M3 × 25 socket screws. Check free rotation.',indices['shell']+indices['cover_screw']),
    ]
    jobs=[];steps=[];acc=[]
    def job(name,used,introduced=()):
        scene=[]
        for i in used:
            item=objects[i];below=item['key'] in ('motor','clamp','nut_block','shell','cover_screw') or (item['key']=='nut' and i in clamp_nut_indices)
            shift=[0,0,-18 if below else 18] if i in introduced else [0,0,0]
            scene.append([str(item['path'].resolve()),item['role'],shift,[0,0,0]])
        jobs.append(dict(target=str((raw/(name+'.png')).resolve()),objects=scene,eye=[1.15,-1.55,1.35],size=820))
    for n,(title,action,group) in enumerate(groups,1):
        acc.extend(group);counts=dict(Counter(objects[i]['key'] for i in group))
        if len(counts)>5:raise ValueError('Too many part types in a step')
        steps.append(dict(key=f'step_{n:02}',title=title,action=action,loose_parts=counts));job(f'step_{n:02}',acc,group if n>1 else ())
    if sorted(acc)!=list(range(len(objects))):raise ValueError('Physical items do not reconcile')
    for key,item in parts.items():
        if sum(s['loose_parts'].get(key,0) for s in steps)!=item['quantity']:raise ValueError('Wrong quantity '+key)
        job('part_'+key,[indices[key][0]])
    job('book_cover',acc)
    book=dict(cover_title='Micro servo holder',cover_subtitle='4 × 3 OOBB / 6704 bearing',logo_svg='source_file/assembly/oomlout-logo.svg',logo_symbol_subpaths=3,
              project_url=REPO,project_name=IDENT,details_title='Print and assembly',
              details=['Print all ten pieces, including the bearing support ring and two nut blocks.',
                       'Select a female rotor for the servo spline. The illustration uses the SG90 reference.',
                       'Use the horn screw supplied with the servo; verify its size and avoid bottoming. The servo lead is omitted from the illustration.',
                       'The upper plate has four optional captive M3 grid nuts as illustrated.',
                       'Physical fit, clamp force and load capacity are untested.',
                       'AI-generated CAD images and instructions. Errors possible.'],summary_title='Printed pieces',hardware_title='Servo and hardware',
              summary_step=True,summary_view='book_cover',signature_pages=4,viewer_layout='a4-landscape-four-step',viewer_start='page-01')
    files=['installed_holder','installed_bearing_retainer','installed_female_rotor','installed_output_lid','installed_clamshell','installed_clamp_left','installed_clamp_right','installed_nut_block_left','installed_nut_block_right','installed_bearing_support','reference_servo_sg90','reference_bearing','reference_retention_sg90','reference_clamp_nuts_sg90']
    deps=[folder/'3dpr.stl',folder/'working.yaml',ROOT/'working_servo_micro_book.py',ROOT/'servo_micro_v2.py',ROOT/'servo_shared.py',ROOT/'working_tt_book.py',ROOT/'working_nema17_6705_books.py',ROOT/'SERVO_MICRO_V2.md',ROOT/'source_file/servo_micro_v2_reference/mechanical.json',ROOT/'source_file/servo_assembly_oomp_checks.json',ROOT/'source_file/assembly/oomlout-logo.svg']
    deps += [folder/(x+'.stl') for x in files]+[TOOLS/x for x in ('render.py','style.json','assembly_booklet.py','assembly_book_sheets.py','assembly_book_pages.py','assembly_viewer.py','assembly_viewer.html','layout.py')]
    hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in deps}
    data=dict(style=json.loads((TOOLS/'style.json').read_bytes()),parts=parts,source_hashes=hashes,
              printed_keys=['holder','retainer','rotor','lid','shell','clamp','nut_block','support'],configuration_title='Micro servo holder',steps=steps,
              physical_item_count=len(objects),source_sha256=hashes[f'parts/{IDENT}/3dpr.stl'],book=book)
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
    print('Built',IDENT,'with',len(steps),'steps and',len(objects),'physical items',flush=True)


if __name__=='__main__':main()
