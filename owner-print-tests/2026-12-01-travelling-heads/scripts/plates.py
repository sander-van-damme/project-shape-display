"""Write three independently openable X1C projects, then reopen and slice each again.
Usage: python scripts/plates.py /path/to/BambuStudio /path/to/scratch [plate ...]
The input geometry is the delivered STL. Source of the full X1C recipe is DES-010.
"""
from pathlib import Path
import sys, json, zipfile, subprocess, re, hashlib, shutil, io
import xml.etree.ElementTree as ET
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parents[1]
META=ROOT/'metadata'
PLATES={
 '01-roller-and-base':[['guide-base','bearing-L','bearing-R','handwheel','travel-grip'],
                       ['track-101','track-010','tyre-spindle-322','tyre-spindle-346'],
                       ['screw-dual-rim']*3+['pin-10']*3],
 '02-indexed-cones':[['index-bridge','press-bar','common-drive'],
                     ['return-fork-084','return-fork-108','cone-pinion','cone-pinion'],
                     ['selector-key','selector-key']],
 '03-passing-gears':[['gear-spindle-standard','gear-spindle-relieved']]
}
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ET.register_namespace('',NS)
def tag(name): return '{'+NS+'}'+name
def write_project(name,out):
    reference=ROOT.parent/'2026-11-15-central-cone-bank'/'actuator.3mf'
    with zipfile.ZipFile(reference) as z:
        settings=json.loads(z.read('Metadata/project_settings.config'))
        rels=z.read('_rels/.rels')
        types=z.read('[Content_Types].xml')
    settings.update(print_settings_id='Travelling heads - PLA X1C 0.12',enable_support='0',
                    brim_type='no_brim',brim_width='0',print_sequence='by layer')
    model=ET.Element(tag('model'),unit='millimeter')
    ET.SubElement(model,tag('metadata'),name='Application').text='BambuStudio-02.08.02.61'
    res=ET.SubElement(model,tag('resources')); build=ET.SubElement(model,tag('build'))
    cfg=ET.Element('config')
    placements={}; seq=0
    y=80.
    for row in PLATES[name]:
        x=65.; ymax=0
        for part in row:
            seq+=1; t=trimesh.load(ROOT/'components'/(part+'.stl'))
            tx,ty,_=np.array([x,y,0])-t.bounds[0]
            t.apply_translation([tx,ty,0]); x+=t.extents[0]+9; ymax=max(ymax,t.extents[1])
            label=part+'-'+str(sum(v['part']==part for v in placements.values())+1)
            placements[label]={'part':part,'xy':[round(tx,4),round(ty,4)]}
            obj=ET.SubElement(res,tag('object'),id=str(seq),type='model',name=label)
            m=ET.SubElement(obj,tag('mesh')); v=ET.SubElement(m,tag('vertices')); f=ET.SubElement(m,tag('triangles'))
            for px,py,pz in t.vertices:
                ET.SubElement(v,tag('vertex'),x=f'{px:.9g}',y=f'{py:.9g}',z=f'{pz:.9g}')
            for a,b,c in t.faces: ET.SubElement(f,tag('triangle'),v1=str(a),v2=str(b),v3=str(c))
            ET.SubElement(build,tag('item'),objectid=str(seq))
            ob=ET.SubElement(cfg,'object',id=str(seq))
            vals={'name':label,'extruder':'1','enable_support':'0'}
            if part in ['pin-10','common-drive','cone-pinion','screw-dual-rim'] or 'spindle' in part:
                vals.update(brim_type='outer_only',brim_width='2',brim_object_gap='0.12')
            if part in ['cone-pinion','common-drive','screw-dual-rim']:
                vals['detect_overhang_wall']='0'
            for k,val in vals.items(): ET.SubElement(ob,'metadata',key=k,value=val)
            ET.SubElement(ob,'part',id=str(seq),subtype='normal_part')
        y+=ymax+9
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('_rels/.rels',rels);z.writestr('[Content_Types].xml',types)
        z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
        z.writestr('Metadata/model_settings.config',ET.tostring(cfg,encoding='utf-8',xml_declaration=True))
        z.writestr('Metadata/project_settings.config',json.dumps(settings))
    return placements

def supply_preview(archive,placements):
    """Some Linux CLI builds omit previews. Add orthographic images of this plate."""
    with zipfile.ZipFile(archive) as z:
        if 'Metadata/plate_1.png' in z.namelist(): return
    from illustrate import panel
    from kit import M,md
    from PIL import Image
    objects=[]
    for row in placements.values():
        n=row['part']; t=trimesh.load(ROOT/'components'/(n+'.stl'))
        solid=M(md.Mesh(t.vertices.astype('float32'),t.faces.astype('uint32')))
        objects.append((n,solid.translate([*row['xy'],0])))
    thumb=panel(objects,[],[],(.4,-1,1.8),512,512)
    temp=archive.with_suffix('.tmp')
    with zipfile.ZipFile(archive) as old,zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as new:
        for record in old.infolist(): new.writestr(record,old.read(record))
        for filename,size in [('plate_1.png',512),('plate_1_small.png',128)]:
            data=io.BytesIO();thumb.resize((size,size),Image.Resampling.LANCZOS).save(data,format='PNG')
            new.writestr('Metadata/'+filename,data.getvalue())
    temp.replace(archive)

def run(name,exe,scratch):
    scratch=scratch/name
    scratch.mkdir(parents=True,exist_ok=True)
    source=scratch/'input.3mf'
    placements=write_project(name,source)
    outputs=[]
    for step in ['original','reopened']:
        dest=scratch/step; dest.mkdir(exist_ok=True)
        args=[exe,'--datadir',str(dest/'studio-data'),'--arrange','0','--orient','0','--slice','0',
              '--export-3mf',name+'.3mf','--outputdir',str(dest),str(source)]
        with (dest/'slice.log').open('w') as log:
            subprocess.run(args,cwd=scratch,stdout=log,stderr=log,check=True)
        source=dest/(name+'.3mf')
        if step=='original': supply_preview(source,placements)
        with zipfile.ZipFile(source) as z:
            gcode=z.read('Metadata/plate_1.gcode').decode()
            cfg=json.loads(z.read('Metadata/project_settings.config'))
            assert 'X1 Carbon' in cfg['printer_settings_id'] and cfg['enable_support']=='0'
            models=ET.fromstring(z.read('Metadata/model_settings.config'))
            labels=[next(t.get('value') for t in o.findall('metadata') if t.get('key')=='name') for o in models.findall('object')]
            assert set(labels)==set(placements),(labels,list(placements))
            clean='\n'.join(l for l in gcode.splitlines() if not l.startswith('; generated by'))
            stats=[l.strip('; ') for l in gcode.splitlines() if re.search('total estimated time|total filament (weight|length)|model printing time',l)]
            outputs.append((source,hashlib.sha256(clean.encode()).hexdigest(),cfg,stats))
    a,b=outputs
    assert a[2]==b[2],name
    shutil.copyfile(a[0],ROOT/(name+'.3mf'))
    report={'studio':'02.08.02.61','project_sha256':hashlib.sha256(a[0].read_bytes()).hexdigest(),
            'reopened_same_settings':True,'reopened_toolpath_identical':a[1]==b[1],
            'reopened_slicer':b[3],'reopened_normalized_gcode_sha256':b[1],'normalized_gcode_sha256':a[1],'slicer':a[3],'objects':placements}
    (META/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(name,a[3],flush=True)

if __name__=='__main__':
    exe=str(Path(sys.argv[1]).resolve()); scratch=Path(sys.argv[2]).resolve()
    for n in sys.argv[3:] or PLATES: run(n,exe,scratch)
