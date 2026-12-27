"""Small isometric previews for the catalogue. The viewer uses the original STL."""
import numpy as np
from PIL import Image, ImageDraw

def thumbnail(data, out):
    if out.exists():
        return
    if 84+50*int.from_bytes(data[80:84],'little') == len(data):
        tri=np.frombuffer(data,dtype='3f4,(3,3)f4,u2',offset=84)['f1']
    else:
        tri=np.array([line.split()[1:4] for line in data.splitlines()
                      if line.strip().startswith(b'vertex ')],dtype=float).reshape(-1,3,3)
    v=tri@np.array([[.8,-.3,.52],[.6,.4,-.693],[0,-.866,.5]])
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    light=abs(n@[-.45,-.66,.59])/np.maximum(np.linalg.norm(n,axis=1),1e-10)
    xy=v[:,:,:2]
    lo=xy.min((0,1))
    hi=xy.max((0,1))
    xy=((xy-(hi+lo)/2)*min([430,290]/(hi-lo+1e-9))+[240,164]).astype(int)
    img=Image.new('RGBA',(480,328))
    draw=ImageDraw.Draw(img)
    colors=(np.array([41,61,122])+light[:,None]*[143,154,133]).astype(int).tolist()
    pts=xy.reshape(-1,6).tolist()
    for i in v[:,:,2].mean(1).argsort():
        draw.polygon(pts[i],fill=tuple(colors[i]))
    img.resize((240,164),Image.Resampling.LANCZOS).save(out)
