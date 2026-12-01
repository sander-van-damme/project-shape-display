"""Orthographic renders from the same assembly solids and the delivered print meshes."""
from pathlib import Path
import sys,math
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'cad'))
from kit import *
from inspect_assembly import out_phase

INK='#192f3b'; PAPER='#f6f7f3'
COL={'guide-base':'#7a939e','bearing-L':'#76b8bb','bearing-R':'#76b8bb','screw-dual-rim':'#d18a43',
 'pin-10':'#ebce75','track-101':'#5d999a','track-010':'#5d999a','travel-grip':'#c77d62','index-bridge':'#61979f',
 'common-drive':'#d8863f','cone-pinion':'#e5b448','return-fork-084':'#85ab71','press-bar':'#7f92b7',
 'selector-key':'#d99782','tyre-spindle-322':'#ddad56','gear-spindle-standard':'#deaa56','hose':'#333e46','handwheel':'#7f92b7'}
@lru_cache(None)
def font(size,bold=False):
    from matplotlib.font_manager import FontProperties,findfont
    face=findfont(FontProperties(family='DejaVu Sans',weight='bold' if bold else 'normal'))
    return ImageFont.truetype(face,size)
def rgb(code):return tuple(int(code[i:i+2],16)/255 for i in [1,3,5])
@lru_cache(None)
def solid(n): return PARTS[n]()
def item(n,x=0,y=0,z=0,rot=0,s=None):
    return n,(solid(n) if s is None else s).rotate([0,0,rot]).translate([x,y,z])
def resident(ex=False):
    items=[item('guide-base'),item('bearing-L',x=-10 if ex else 0,z=9 if ex else 0),
           item('bearing-R',x=10 if ex else 0,z=9 if ex else 0)]
    for y in ROWS: items.extend([item('pin-10',y=y,z=12 if ex else 0),item('screw-dual-rim',y=y,z=32 if ex else 0)])
    return items

def actor(s,color):
    t=mesh(s);p=vtk.vtkPoints();p.SetData(numpy_to_vtk(np.ascontiguousarray(t.vertices),deep=True))
    cells=vtk.vtkCellArray(); raw=np.column_stack([np.full(len(t.faces),3),t.faces]).astype(np.int64)
    cells.SetCells(len(raw),numpy_to_vtkIdTypeArray(raw.ravel(),deep=True))
    poly=vtk.vtkPolyData();poly.SetPoints(p);poly.SetPolys(cells)
    m=vtk.vtkPolyDataMapper();m.SetInputData(poly)
    a=vtk.vtkActor();a.SetMapper(m);a.GetProperty().SetColor(*rgb(color));a.GetProperty().SetAmbient(.29);a.GetProperty().SetDiffuse(.75)
    return a

def panel(items,labels,arrows,eye,w=755,h=634):
    r=vtk.vtkRenderer(); win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(w,h)
    win.AddRenderer(r);r.SetBackground(*rgb(PAPER))
    for n,s in items: r.AddActor(actor(s,COL.get(n,'#bbac81')))
    cam=r.GetActiveCamera();cam.SetPosition(*eye);cam.SetFocalPoint(0,0,0);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn()
    r.ResetCamera(); cam.Zoom(.98)
    win.Render()
    shot=vtk.vtkWindowToImageFilter();shot.SetInput(win);shot.Update()
    im=Image.fromarray(np.flipud(vtk_to_numpy(shot.GetOutput().GetPointData().GetScalars()).reshape(h,w,3))).copy()
    draw=ImageDraw.Draw(im)
    def proj(p):
        r.SetWorldPoint(*p,1);r.WorldToDisplay(); a,b,_=r.GetDisplayPoint(); return np.array([a,h-b])
    for a,b in arrows:
        a,b=proj(a),proj(b);v=b-a
        if np.linalg.norm(v)<8:continue
        v/=np.linalg.norm(v);d=np.array([-v[1],v[0]])
        draw.line([tuple(a),tuple(b)],fill='#4e656a',width=3)
        draw.polygon([tuple(b),tuple(b-10*v+4*d),tuple(b-10*v-4*d)],fill='#4e656a')
    used=[]
    for number,point,offset in labels:
        target=proj(point); centre=np.clip(target+offset,[20,20],[w-20,h-20])
        while any(np.linalg.norm(centre-p)<35 for p in used): centre[1]+=33 if centre[1]<h/2 else -33
        used.append(centre.copy());cx,cy=centre
        draw.line([tuple(target),tuple(centre)],fill=INK,width=2)
        draw.ellipse([cx-15,cy-15,cx+15,cy+15],fill=INK,outline='white',width=2)
        draw.text((cx,cy),str(number),fill='white',font=font(16,True),anchor='mm')
    win.Finalize()
    return im

def page(file,title,sub,panels,legend):
    width=1550; h=880+((len(legend)+2)//3)*37
    im=Image.new('RGB',(width,h),PAPER);d=ImageDraw.Draw(im)
    d.text((25,20),title,font=font(35,True),fill=INK);d.text((27,74),sub,font=font(20),fill=INK)
    for i,(label,items,labels,arrows,eye) in enumerate(panels):
        x=15+i*772
        d.text((x+10,131),label,font=font(23,True),fill='#336366')
        im.paste(panel(items,labels,arrows,eye),(x,177))
    d.line([(26,824),(1520,824)],fill='#97aaac',width=2)
    for i,desc in enumerate(legend):
        x=30+(i%3)*503;y=847+(i//3)*37
        d.text((x,y),str(i+1).zfill(2),font=font(17,True),fill='#34686b')
        d.text((x+40,y),desc,font=font(17),fill=INK)
    im.save(ROOT/'images'/(file+'.png'),optimize=True)

def fly(ex,gearhead=False):
    x=4.97;y=0 if gearhead else -PITCH
    dz=19 if ex else 0
    lidname='track-010' if gearhead else 'track-101'
    name='gear-spindle-standard' if gearhead else 'tyre-spindle-322'
    items=resident()+[item(lidname,z=38 if ex else 0),item(name,x,y,dz,rot=13 if gearhead else 0)]
    if not gearhead:
        items.append(item('hose',x+(12 if ex else 0),y,z=dz,s=cyl(0,0,24.73,27.33,2.50)-cyl(0,0,24.62,27.45,1.50)))
    gripz=84 if ex else 36.3
    items.append(item('travel-grip',x,y,gripz))
    for z,l in [(32.9,3.2),(38.9,10.5)]:
        items.append(item('hose',x,y,z+(58 if ex else 0),s=cyl(0,0,0,l,2.5)-cyl(0,0,-.1,l+.1,1.50)))
    items.append(item('handwheel',x,y,116 if ex else 43.2))
    return items

def bent_leaf(strokes):
    # Rendering only: prescribed cantilever shape and 0.24 mm assembly preload.
    def bend(p):
        x,y,z=p
        t=max(0,min(1,(x+16)/16))
        return x,y,z-(.24+strokes[0 if y < -PITCH/2 else 1])*t*t*(3-t)/2
    return leaves().warp(bend)

def index(ex):
    items=resident()
    items.append(item('index-bridge',z=37 if ex else 0))
    items.append(item('common-drive',DRIVE_X+(9 if ex else 0),DRIVE_Y,21 if ex else 0))
    for y in ROWS[:2]:
        items.append(item('cone-pinion',0,y,16 if ex else 0,out_phase(y)))
    items.append(item('return-fork-084',-13 if ex else 0,0,7 if ex else 0,s=leaves() if ex else bent_leaf([0,0])))
    items.append(item('press-bar',z=50 if ex else 2.4))
    for y in ROWS[:2]:items.append(item('selector-key',-9 if ex else 0,y,58 if ex else 2.4))
    return items

if __name__=='__main__':
    page('resident','Eerst de drie schroeven monteren','Alle koppen gebruiken deze houder. De smalle hals wordt tussen de twee lagerhelften gevangen.',[
      ('Uit elkaar',resident(True),[(1,(0,-10,5),(-60,45)),(2,(0,0,19),(-75,-18)),(3,(0,0,55),(-68,-20)),(4,(-15,0,29),(-52,-24)),(5,(15,0,29),(70,-24))],
       [((0,5,45),(0,5,29)),((-16,-5,29),(-7,-5,29)),((15,5,29),(6,5,29))],(-1,-1.7,1)),
      ('Gemonteerd',resident(),[(2,(-2,0,5),(-70,20)),(3,(0,0,26),(77,-30))],[],(-1.7,-1,1.3))],
      ['guide-base ×1','pin-10 ×3','screw-dual-rim ×3','bearing-L ×1','bearing-R ×1'])
    for gearhead in [False,True]:
        y=0 if gearhead else -PITCH
        page('gear' if gearhead else 'roller','Tandwiel tijdens de passage' if gearhead else 'Siliconenrol tijdens de passage',
             'De sleuf stuurt de as zijwaarts. Houd het losse handvat vast en draai aan het wiel boven de plaat.',[
          ('Uit elkaar',fly(True,gearhead),[(1,(3,0,69),(-68,10)),(2,(5,y,51),(-70,-12)),(3,(17,y,45),(60,-6))] if not gearhead else [(1,(3,0,69),(-68,10)),(2,(5,y,43),(-70,-12))],
           [((5,y,59),(5,y,53)),((5,y,81),(5,y,75))],(1,-1.65,.78)),
          ('Gemonteerd',fly(False,gearhead),([(3,(0,y,23),(45,32))] if gearhead else [])+[(4,(16,y,37.5),(70,10)),(5,(5,y,35),(-65,-25)),(6,(5,y,44),(72,-32))],[],(1,-1.65,1.15))],
           [('track-010 of track-101'),'gear-spindle-standard' if gearhead else 'tyre-spindle-322','getande velg op schroef' if gearhead else 'bandje uit siliconenslang',
            'travel-grip','afstandring uit slang','handwheel met slangbus'])
    page('indexed','Twee conussen, één aandrijving','Monteer de draaiende delen aan de onderzijde van de omgekeerde brug. De vork veert tegen beide tandwielen.',[
       ('Uit elkaar',index(True),[(1,(0,-5,47),(-50,-18)),(2,(16,-2,52),(62,8)),(3,(-22,0,39),(-60,-15)),
                                  (4,(8,8,74),(68,-8)),(5,(-5,0,94),(65,8)),(6,(-22,-5,102),(-60,-12))],
        [((0,-5,68),(0,-5,59)),((-22,0,45),(-15,0,45)),((-5,0,87),(-5,0,80))],(1.1,-1.6,.64)),
       ('Gemonteerd · beide sleutels in',index(False),[(2,(6,-2.5,46),(67,-50)),(5,(-6,0,46),(-53,-49)),(6,(-18,0,45),(-55,15))],[],(1,-1.65,1.2))],
       ['cone-pinion ×2','common-drive ×1','return-fork-084 ×1','index-bridge ×1','press-bar ×1','selector-key ×2'])
    clean=[]
    for n,x in [('screw-dual-rim',-20),('cone-pinion',0),('tyre-spindle-322',20)]:
        t=trimesh.load(ROOT/'components'/(n+'.stl'))
        v=M(md.Mesh(t.vertices.astype('float32'),t.faces.astype('uint32')))
        clean.append(item(n,x,s=v))
    page('cleanup','De externe printsteunen verwijderen','Knip eerst de smalle verbindingen aan de torenzijde door. Ondersteun de as en werk het restant vlak af.',[
        ('Zoals geprint',clean,[(1,(-15,0,21),(-44,-22)),(2,(5,0,12),(30,-45)),(3,(25,0,14),(40,-20))],
         [((-12,0,20),(-15,0,20))],(.25,-1,.37)),
        ('Na het knippen',[(n,pose_for_print(n,solid(n)).translate([x,0,0])) for n,x in [('screw-dual-rim',-13),('cone-pinion',0),('tyre-spindle-322',13)]],[],[],(.25,-1,.37))],
        ['schroef · buitenzijde laatste winding','conus · lagerpen en tandkrans','spindel · buitenzijde as'])

    parts=[item('screw-dual-rim',y=y) for y in ROWS[:2]]
    parts.extend([item('common-drive',DRIVE_X,DRIVE_Y),item('return-fork-084',s=bent_leaf([2.4,0])),
                  item('cone-pinion',y=-PITCH,z=-2.4,rot=out_phase(-PITCH)),item('cone-pinion',rot=out_phase(0)),
                  item('press-bar'),item('selector-key',y=-PITCH)])
    cuts=[(n,v ^ box(-.02,18,-16,16,24,46)) for n,v in parts]
    page('contacts','Waar grijpt de kop aan?','Brug en lagerplaten zijn hier weggelaten. Links is één sleutel ingestoken. De vorkbuiging is schematisch.',[
       ('Conus links ingedrukt · buur vrij',cuts,[(1,(0,-5,27.2),(51,-13)),(2,(0,0,28.2),(-48,20)),(3,(0,-5,32),(-65,-25))],[],(-1.8,-.12,.24)),
       ('Rol boven · tandwiel onder',[(n,v ^ box(-10,14,-10,10,19,29)) for n,v in
           [item('screw-dual-rim'),item('tyre-spindle-322',4.64),item('hose',4.64,s=cyl(0,0,24.73,27.33,2.50)-cyl(0,0,24.62,27.45,1.50))]],
        [(4,(1.9,0,26),(45,-36)),(5,(0,0,23),(-54,15))],[],(.35,-1,.38))],
       ['conus in cup','vrije ruimte boven de cup','aangedreven pignon','gladde looprand en bandje','tweede loopvlak met 10 tanden'])
