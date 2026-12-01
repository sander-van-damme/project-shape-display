"""Independently read Bambu geometry, settings and deposited paths (including reopen).
Pass the plates.py scratch directory. Uses repository 3MF/relative-extrusion reader.
"""
from pathlib import Path
import sys,json,zipfile,importlib.util,collections
import numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.affinity import translate
import trimesh
from scipy.spatial import cKDTree
from matplotlib import pyplot as plt
from plates import ROOT,PLATES

spec=importlib.util.spec_from_file_location('bambu_reader',ROOT.parent/'validate-bambu-project.py')
reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
def one(n,path,draw=False):
    with zipfile.ZipFile(path) as z:
        bounds,instances,verts,tris=reader.project_bounds(z)
        cfg=json.loads(z.read('Metadata/project_settings.config'))
        paths,_=reader.parse(z.read('Metadata/plate_1.gcode').decode())
        thumbnails=[k for k in z.namelist() if k.endswith('.png') and 'plate_1' in k]
    objs=json.loads((ROOT/'metadata'/(n+'.json')).read_text())['objects']
    assert len(instances)==len(objs)
    assert bounds[0,2]>-.001 and min(bounds[0,:2])>2 and max(bounds[1,:2])<254
    clouds=cKDTree(verts);err=0
    for v in objs.values():
        t=trimesh.load(ROOT/'components'/(v['part']+'.stl'))
        err=max(err,clouds.query(t.vertices+[*v['xy'],0])[0].max())
    assert err<.0002,err
    layers=collections.defaultdict(list)
    for p in paths:
        if p['role'] not in ['Brim','Skirt','Custom']:layers[p['z']].append(p)
    stats={'largest_stl_vertex_error_mm':round(err,7),'layers_with_model_extrusion':len(layers),
           'thumbnails':thumbnails,'support_extrusions':sum('support' in p['role'].lower() for p in paths),'sections':{}}
    assert stats['support_extrusions']==0
    fig,ax=plt.subplots(1,3,figsize=(10,3.8))
    def section(name,z,lim):
        offset=cfg['extruder_offset'][0]
        tx,ty=np.array(objs[name+'-1']['xy'])-np.array([float(i) for i in offset.split('x')])
        pp=[p for p in layers[z] if abs((p['x']+p['x1'])/2-tx)<lim and abs((p['y']+p['y1'])/2-ty)<lim]
        assert pp,(name,z)
        return translate(reader.footprint(pp),-tx,-ty)
    def plot(i,z,name,fp,r):
        a=ax[i]
        for poly in getattr(fp,'geoms',[fp]):
            if poly.geom_type!='Polygon':continue
            a.fill(*poly.exterior.xy,color='#569ca0')
            for ring in poly.interiors:a.fill(*ring.xy,color='white')
        t=trimesh.load(ROOT/'components'/(name+'.stl'))
        cs=t.section(plane_normal=[0,0,1],plane_origin=[0,0,z-.06])
        if cs:
            for e in cs.entities:
                curve=e.discrete(cs.vertices);a.plot(curve[:,0],curve[:,1],color='#463c3b',lw=.6)
        a.set(xlim=(-r,r),ylim=(-r,r),aspect='equal',title=f'{name}\nZ {z:.2f} mm');a.set_xlabel('mm')
    if n.startswith('01'):
        critical=[]
        for z in sorted(layers):
            if .24<=z<=9.84:
                fp=section('pin-10',z,2.4)
                core=fp.intersection(Point(0,0).buffer(.52)).area
                hoop=fp.buffer(.04)
                closed=any(Polygon(q.exterior).contains(Point(0,0)) and not q.contains(Point(0,0)) for q in getattr(hoop,'geoms',[hoop]) if q.geom_type=='Polygon')
                critical.append([z,round(core,4),closed])
        stats['sections']['pin']={'sampled_layers':len(critical),'core_intrusion_mm2':max(c[1] for c in critical),
                                   'hoop_open_after_004mm_buffer_layers':[c[0] for c in critical if not c[2]]}
        for z in [.48,.84,1.08]:
            fp=section('screw-dual-rim',z,2.6)
            stats['sections'][f'cup_bore_core_{z}']=round(fp.intersection(Point(0,0).buffer(.75)).area,5)
        fp=section('guide-base',3.60,17)
        stats['sections']['guide_web_uncovered_mm']=[round(LineString([(-2.1,y),(2.1,y)]).difference(fp.buffer(.04)).length,4) for y in [-2.54,2.54]]
        for z in [12.0,12.72,13.44,14.16,15.0]:
            fp=section('screw-dual-rim',z,2.4)
            stats['sections'][f'thread_{z}_area_mm2']=round(fp.area,4)
        for i,(name,z,r) in enumerate([('pin-10',1.44,2.7),('screw-dual-rim',13.44,2.2),('screw-dual-rim',4.08,2.8)]):
            plot(i,z,name,section(name,z,r+.1),r)
    for part,teeth,z,angle in [('screw-dual-rim',10,4.08,0),('cone-pinion',10,10.8,0),('common-drive',24,10.8,0),
                               ('gear-spindle-standard',14,1.20,0),('gear-spindle-relieved',14,1.20,0)]:
        if part+'-1' not in objs:continue
        r=teeth*.2+.085
        fp=section(part,z,r+1)
        def probe(offset):
            return sum(fp.contains(Point(r*np.cos(a),r*np.sin(a))) for a in 2*np.pi*(np.arange(teeth)+offset)/teeth)
        stats['sections'][part+'_teeth']={'r_mm':r,'z_mm':z,'tooth_centres_covered':probe(0),'gaps_filled':probe(.5),'count':teeth}
    if n.startswith('01') and draw:
        fig.suptitle('Slicerbanen in groen · doorsnede van de STL in zwart')
        fig.tight_layout();fig.savefig(ROOT/'images'/'slicer-details.png',dpi=150)
    for name,value in stats['sections'].items():
        if name.endswith('_teeth'): assert value['tooth_centres_covered']==value['count'] and value['gaps_filled']==0
        if name.startswith('cup_bore_core'): assert value==0
    if n.startswith('01'):
        assert stats['sections']['guide_web_uncovered_mm']==[0,0]
        assert critical and all(core==0 and closed for _,core,closed in critical)
    plt.close(fig)
    return stats

if __name__=='__main__':
    dest=Path(sys.argv[1]);report={}
    for n in sys.argv[2:] or PLATES:
        report[n]={}
        for stage in ['original','reopened']:
            print(n,stage,flush=True)
            report[n][stage]=one(n,dest/n/stage/(n+'.3mf'),stage=='original')
        (ROOT/'metadata'/(n+'-paths.json')).write_text(json.dumps(report[n],indent=2)+'\n')
