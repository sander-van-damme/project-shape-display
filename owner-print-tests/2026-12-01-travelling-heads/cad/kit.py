"""Parametric test fixture in millimetres. Z up, Y along the three fixed screws.
Run with Python, manifold3d, trimesh, numpy, shapely. Print poses are separate.
"""
from pathlib import Path
from math import sin, cos, tan, acos, atan, sqrt, pi, radians
import json
import numpy as np
import manifold3d as md
import trimesh
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent / "2026-11-15-central-cone-bank" / "components"
M = md.Manifold
PITCH = 5.08
ROWS = [-PITCH, 0, PITCH]
CORNERS = [(x,y) for x in [-12,14] for y in [-12,12]]
DRIVE_X = sqrt(6.87**2 - (PITCH/2)**2)
DRIVE_Y = -PITCH/2

def box(x0,x1,y0,y1,z0,z1):
    return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])

def cyl(x,y,z0,z1,r,r2=None):
    return M.cylinder(z1-z0,r,r if r2 is None else r2,72).translate([x,y,z0])

def join(items):
    return M.batch_boolean(list(items),md.OpType.Add)

def mesh(s):
    v=s.to_mesh()
    return trimesh.Trimesh(v.vert_properties[:,:3],v.tri_verts,process=False)

def read(name):
    t=trimesh.load(OLD/(name+'.stl'))
    return M(md.Mesh(t.vertices.astype('float32'),t.faces.astype('uint32')))

def gear(n,z0,z1,thin=0):
    # 30 degree involutes, m=.4, shortened tip, polygonal root land.
    r=n*.2
    rb=r*cos(radians(30)); rr=r-.49; tip=r+.375
    first=max(rb,rr+.001)
    def flank(rad):
        a=acos(min(1,rb/rad))
        return pi/(2*n)+(tan(radians(30))-radians(30))-(tan(a)-a)-(.016+thin)/r
    points=[]
    for i in range(n):
        centre=2*pi*i/n
        profile=[(rr,-pi/n),(rr,-flank(first))]
        profile += [(t,-flank(t)) for t in np.linspace(first,tip,8)]
        profile += [(t,flank(t)) for t in np.linspace(tip,first,8)]
        profile += [(rr,flank(first))]
        points.extend((t*cos(centre+a),t*sin(centre+a)) for t,a in profile)
    return md.CrossSection([points]).extrude(z1-z0).translate([0,0,z0])

def foot():
    s=box(-16,17,-16,16,0,8)
    # Open gallery on the front face for film/ruler. Four corner posts carry lids.
    s -= box(-17,-3.20,-8,8,2,8.1)
    for y in ROWS:
        s -= box(-2.35,2.35,y-2.35,y+2.35,-1,9)
        s -= box(-3.3,-2.2,y-1.25,y+1.25,2,8.1)
    for x,y in CORNERS:
        s += cyl(x,y,7.99,19.4,3.55)
        s -= cyl(x,y,4.0,20,1.31)
    return s

def bearing(right):
    s=box(0 if right else -16,17 if right else 0,-16,16,19.4,21.9)
    for y in ROWS: s -= cyl(0,y,19,23,1.46)
    for x,y in CORNERS: s -= cyl(x,y,19,23,1.68)
    return s

def receiver():
    # Keep an internal section of the already exported DES-010 helical mesh.
    thread=(read('screw') ^ box(-2,2,-2,2,9,21)).rotate([180,0,0]).translate([0,0,26.25])
    body=join([thread,cyl(0,0,16.9,18.05,1.62),cyl(0,0,17.45,18.1,1.62,2.22),
               cyl(0,0,18,19.24,2.22),cyl(0,0,19.14,22.17,1.30),
               gear(10,22.15,24.45),cyl(0,0,24.4,27.4,2.25)])
    return body-cyl(0,0,26.014,27.41,1.1,1.906)-cyl(0,0,25.75,26.07,1.14)

def pin():
    return (read('pin') ^ box(-2.26,2.26,-2.26,2.26,0,10)).rotate([180,0,0]).translate([0,0,12])

def lid(z,top,xlo=-16,xhi=17):
    s=box(xlo,xhi,-16,16,z,top)
    for x,y in CORNERS:
        s+=cyl(x,y,21.9,z+.01,3.45)
        s-=cyl(x,y,21.8,top+.1,1.68)
    return s

def track_points(active):
    p=[(6.7,-12)]
    for y,on in zip(ROWS,active):
        if on:
            p.extend([(6.7,y-2.48),(4.97,y-.48),(4.97,y+.48),(6.7,y+2.48)])
        else: p.append((6.7,y))
    return p+[(6.7,12)]

def mask(active):
    s=lid(28.0,32.8)
    curve=LineString(track_points(active)).buffer(1.85,quad_segs=20)
    cut=md.CrossSection([list(curve.exterior.coords)[:-1][::-1]])
    if cut.is_empty(): cut=md.CrossSection([list(curve.exterior.coords)[:-1]])
    s-=cut.extrude(5.2).translate([0,0,27.9])
    # Sight window, leaving a continuous inner edge along the slot.
    s-=box(-8.1,1.05,-10,10,27.9,33)
    # One or two through dots identify the masks after printing.
    for j in range(1 if active[0] else 2):
        s-=cyl(-6+2.6*j,-12.5,27.9,33,0.75)
    return s

def flywheel(kind,variant=False):
    if kind=='roller':
        s=join([cyl(0,0,21.9,24.57,1.32),cyl(0,0,24.55,27.35,1.73 if variant else 1.61),
                cyl(0,0,27.3,36.5,1.52)])
    else:
        s=gear(14,21.90,24.04,.047 if variant else 0) + cyl(0,0,24.01,36.5,1.71)
    return s+cyl(0,0,36.48,42.9,1.67)

def travel_grip():
    # Held still around the rotating spindle, outside the overhead guide.
    s=cyl(0,0,0,2.4,3.8)+box(0,17,-2.1,2.1,0,2.4)+cyl(17,0,0,2.4,3.5)
    return s-cyl(0,0,-.1,2.5,1.90)

def index_lid():
    s=lid(36.1,40.1,xlo=-21)
    for y in ROWS[:2]: s-=cyl(0,y,35.9,40.3,1.70)
    s-=cyl(DRIVE_X,DRIVE_Y,35.9,40.3,2.17)
    # Leaf clamp on underside, two bar-guide holes on opposite sides of its root.
    for y in [-7.8,3.0]:
        s+=cyl(-18,y,32.30,36.2,3.0)
        s-=cyl(-18,y,32.2,38.5,1.30)
    for y in [-8.7,3.7]: s-=cyl(-6.0,y,36.0,40.3,1.55)
    return s

def index_output():
    # Neutral return position. Translate by -2.40 for fully seated DES-010 cone.
    return join([cyl(0,0,28.414,29.8,1.09,1.89),cyl(0,0,29.79,30.68,1.89,1.05),
            cyl(0,0,30.58,32.08,1.05),gear(10,32.06,36.06),
            cyl(0,0,36.04,41.25,1.5),cyl(0,0,41.24,45.4,1.10)])

def driver():
    return join([cyl(0,0,21.9,30.8,1.52,4.27),gear(24,30.76,35.96),
                 cyl(0,0,35.94,40.6,2),cyl(0,0,40.59,47.0,1.67)])

def leaves(thick=.84):
    z=32.30
    s=box(-21,-16,-10.65,5.85,z-thick,z)
    for y in ROWS[:2]:
        s+=box(-16.2,1.75,y-2.12,y+2.12,z-thick,z)
        s-=cyl(0,y,z-thick-.1,z+.1,1.34)
        s-=box(0,2,y-1.34,y+1.34,z-thick-.1,z+.1)
    for y in [-7.8,3]: s-=cyl(-18,y,z-thick-.1,z+.1,1.67)
    return s

def bar():
    # Pose at seated nominal key height. Plain ends are open so either key pulls out.
    s=box(-8.4,2.18,-10.7,5.7,41.8,45.6)
    for y in ROWS[:2]:
        s-=cyl(0,y,41.7,45.7,1.45)
        s-=box(-8.5,2.3,y-2.25,y+2.25,42.71,44.20)
    for y in [-8.7,3.7]:
        s+=cyl(-6,y,34.3,41.82,1.30)
        s+=cyl(-6,y,40.71,41.82,1.95)
    return s

def key():
    return box(-19.0,1.95,-2.10,2.10,43.04,44.20)+box(-20,-18.95,-2.10,2.10,42.4,44.20)+box(-9.75,-8.60,-2.10,2.10,42.35,44.20)

def knob():
    # A reusable handwheel with a side slit; 3 mm ID hose is the friction bushing.
    s=cyl(0,0,0,4.0,7.2)+cyl(0,0,3.9,7,3.8)
    s-=cyl(0,0,-.1,7.1,2.41)
    s-=box(0,8,-.4,.4,-.1,7.1)
    return s

PARTS={'guide-base':foot,'travel-grip':travel_grip,'bearing-L':lambda:bearing(False),'bearing-R':lambda:bearing(True),
 'screw-dual-rim':receiver,'pin-10':pin,'track-101':lambda:mask([1,0,1]),'track-010':lambda:mask([0,1,0]),
 'tyre-spindle-322':lambda:flywheel('roller'),'tyre-spindle-346':lambda:flywheel('roller',True),
 'gear-spindle-standard':lambda:flywheel('gear'),'gear-spindle-relieved':lambda:flywheel('gear',True),
 'index-bridge':index_lid,'cone-pinion':index_output,'common-drive':driver,
 'return-fork-084':leaves,'return-fork-108':lambda:leaves(1.08),'press-bar':bar,'selector-key':key,'handwheel':knob}

def pose_for_print(name,part):
    if name in ['screw-dual-rim','pin-10','press-bar','index-bridge','track-101','track-010','cone-pinion','selector-key']:
        part=part.rotate([180,0,0])
    bounds=part.bounding_box()
    return part.translate([0,0,-bounds[2]])

def stabilise(part,name):
    # Opposing breakaway posts and a thin connecting foot. Contacts are on external
    # non-threaded surfaces or a measured crest at the last turn. No internal support.
    if name not in ['screw-dual-rim','cone-pinion','tyre-spindle-322','tyre-spindle-346','gear-spindle-standard','gear-spindle-relieved','common-drive']: return part
    zmax=part.bounding_box()[5]
    levels={'screw-dual-rim':[7.3,zmax-1.0], 'cone-pinion':[5.0,12.0],
            'common-drive':[8.0,19.0]}.get(name,[8.0,14.4])
    for sign in [-1,1]:
        dist=8.0 if name=='common-drive' else 5.4
        x=sign*dist
        tower=cyl(x,0,0,max(levels)+.26,1.05)
        # Join the feet to each other around the part; leave functional cup clear.
        for h in levels:
            sec=part.slice(h+.10).to_polygons()
            intercept=LineString([(0,0),(sign*12,0)])
            from shapely.geometry import Polygon
            edges=[intercept.intersection(Polygon(loop).boundary) for loop in sec]
            pts=[abs(p.x) for edge in edges for p in getattr(edge,'geoms',[edge]) if p.geom_type=='Point' and not p.is_empty]
            radius=max(pts)
            end=sign*(radius-.14)
            xa,xb=sorted([x,end])
            tower+=box(xa,xb,-.29,.29,h,h+.24)
            # Diagonal under the horizontal contact, stopping short of the surface.
            shoulder=sign*(radius+1.05)
            tower+=M.batch_hull([cyl(x,0,max(0,h-4),max(0,h-4)+.48,.57),
                                 cyl(shoulder,0,h-.23,h+.10,.52)])
        tower+=cyl(x,0,0,.24,2.25)
        part+=tower
    return part

def exported():
    result={}
    for name,fn in PARTS.items():
        part=stabilise(pose_for_print(name,fn()),name)
        out=ROOT/'components'/(name+'.stl')
        mesh(part).export(out)
        t=trimesh.load(out)
        assert t.is_volume and len(t.split())==1,(name,t.is_volume,len(t.split()))
        result[name]=[round(v,3) for v in t.extents]
    (ROOT/'metadata'/'dimensions-mm.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__': exported()
