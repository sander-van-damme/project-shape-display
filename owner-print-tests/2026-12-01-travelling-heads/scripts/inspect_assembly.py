"""Rigid interference tests, in assembly millimetres. Elastic tire and fork are separate."""
import sys,json
from math import degrees, atan2, hypot, cos, sin, radians
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'cad'))
from kit import *

def peak(a,b): return max(0,(a^b).volume())
def at(s,x=0,y=0,z=0): return s.translate([x,y,z])
def out_phase(y,ang=0):
    beta=degrees(atan2(DRIVE_Y-y,DRIVE_X))
    return beta+(24*(beta+180-ang)-180)/10

if __name__=='__main__':
    check={}
    fixed=foot()+bearing(False)+bearing(True)
    screw=receiver();nut=pin()
    poses=[]
    for delta in np.linspace(-1.5,1.5,13):
        for y in ROWS:
            poses.extend([peak(at(nut,y=y,z=delta),fixed),peak(at(screw,y=y),fixed),
                          peak(at(nut,z=delta),screw.rotate([0,0,-delta*120]))])
    check['thread_and_guides_max_overlap_mm3']=max(poses)
    frame=index_lid()
    drive=driver()
    gears=[]; guides=[]; flats=[]
    for angle in np.linspace(0,15,13):
        g=at(drive.rotate([0,0,angle]),DRIVE_X,DRIVE_Y)
        for y in ROWS[:2]:
            for stroke in [0,-1.2,-2.4]:
                cp=at(index_output().rotate([0,0,out_phase(y,angle)]),y=y,z=stroke)
                gears.append(peak(cp,g));guides.append(peak(cp,frame))
                flats.append(peak(cp,at(screw,y=y)))
    check['index_gear_sweep_max_overlap_mm3']=max(gears)
    check['index_bearings_max_overlap_mm3']=max(guides)
    check['cone_and_cup_max_overlap_mm3']=max(flats)
    contact=at(index_output(),z=-2.425)^screw
    assert contact.volume()>0 and contact.bounding_box()[2]>=26.069 and contact.bounding_box()[5]>27.3
    # Settle the screw on the bottom face of the receiver gear; the press bar has 0.61 mm
    # reserve to cover end float, cone seating allowance and its key clearance.
    settled=at(screw,z=-.25)
    assert peak(settled,fixed)<.001 and peak(at(index_output(),z=-2.675),settled)>0
    assert peak(at(bar(),z=-.32),frame)<.001
    check['available_bar_overtravel_mm']=.61
    check['cone_contact_at_0025_extra_stroke']={'flank_overlap_mm3':contact.volume(),'lowest_contact_z':contact.bounding_box()[2],'tip_to_relieved_floor_mm':round(28.414-2.425-25.75,3)}
    check['bar_guide_and_selector_checks']={}
    for s in [0,1.2,2.4]:
        ob=at(bar(),z=s)
        for y in ROWS[:2]:
            k=at(key(),y=y,z=s)
            vs=[peak(ob,k),peak(frame,ob),peak(frame,k),peak(ob,at(index_output(),y=y)),
                peak(k,at(index_output(),y=y,z=s-2.4))]
            check['bar_guide_and_selector_checks'][f'{s}/{y}']=max(vs)
    # Centreline passages. At active stations additionally evaluate either lateral
    # clearance limit. Initial tooth phase is deliberately varied: entry is unresolved.
    fly={}
    for mode in ['roller','gear']:
        stem=flywheel(mode)
        rad=1.52 if mode=='roller' else 1.71
        for pattern in [[1,0,1],[0,1,0]]:
            lidpart=mask(pattern)
            path=np.array(track_points(pattern))
            test=[]
            for pos in np.linspace(-12,12,97):
                xx=np.interp(pos,path[:,1],path[:,0])
                test.extend([peak(at(stem,xx,pos),lidpart),peak(at(stem,xx,pos),fixed)])
            station=[]
            for y,on in zip(ROWS,pattern):
                centre=np.interp(y,path[:,1],path[:,0])
                near=centre-(1.85-rad)
                # Nominal outer envelope. A positive signed gap clears.
                R=2.50+2.25 if mode=='roller' else 3.175+2.375
                station.append(round(near-R,3))
            fly[mode+''.join(map(str,pattern))]={'guide_and_base_max_overlap_mm3':max(test),'row_centre_surface_gaps_mm':station}
    check['flyby']=fly
    x=4.97-(1.85-1.71)
    check['passing_gears_at_row_centre_overlap_mm3_by_phase']={str(a):round(peak(at(flywheel('gear').rotate([0,0,a]),x),screw),5) for a in range(0,26,2)}
    aligned=at(flywheel('gear').rotate([0,0,12]),x)
    check['aligned_passing_gears_over_axial_float_mm3']=[peak(aligned,at(screw,z=dz)) for dz in [-.25,0,.16]]
    assert max(check['aligned_passing_gears_over_axial_float_mm3'])<.001
    # Minimum distance over a continuous polygonal path to an OFF centre, allowing
    # the centres admitted by the slot eroded by the journal's inscribed radius.
    for pattern in [[1,0,1],[0,1,0]]:
        line=LineString(track_points(pattern))
        slot=line.buffer(1.85,quad_segs=20)
        from shapely.geometry import Point
        for mode,rad,R in [('roller',1.52,4.75),('gear',1.71,5.55)]:
            fly[mode+''.join(map(str,pattern))]['whole_pass_off_clearance_lower_bound_mm']=round(min(slot.buffer(-(rad*cos(pi/72)),quad_segs=20).distance(Point(0,y)) for y,on in zip(ROWS,pattern) if not on)-R,3)
    print(json.dumps(check,indent=2))
    assert max([max(poses),max(gears),max(guides),max(flats),*check['bar_guide_and_selector_checks'].values()])<.001
    assert all(v['guide_and_base_max_overlap_mm3']<.001 and v['whole_pass_off_clearance_lower_bound_mm']>0 for v in fly.values())
    (ROOT/'metadata'/'assembly-checks.json').write_text(json.dumps(check,indent=2)+'\n')
