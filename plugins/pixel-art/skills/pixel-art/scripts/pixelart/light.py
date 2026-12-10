"""Screen-space 2.5D primitives and directional lighting, never silhouette distance.

The light terms (direct, rim, specular) are pixkit/lighting.py's, shared with lit layers."""
import numpy as np
from pixkit import lighting as _lighting


def normalize(vector):
    vector=np.asarray(vector,dtype=float)
    return vector/np.maximum(np.linalg.norm(vector,axis=-1,keepdims=True),1e-12)


def normals(mask, volume):
    h,w=mask.shape; yy,xx=np.indices((h,w)); normal=np.zeros((h,w,3)); normal[...,2]=1
    heights=np.zeros((h,w)); kind=volume['type']
    if not mask.any(): return normal,heights
    ys,xs=np.where(mask)
    x0,y0,bw,bh=volume.get('bounds',[int(xs.min()),int(ys.min()),int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)])
    u=(xx-x0+.5-bw/2)/(bw/2); v=(yy-y0+.5-bh/2)/(bh/2)
    if kind in ('sphere','cylinder-x','cylinder-y'):
        nx=u if kind!='cylinder-x' else np.zeros_like(u)
        ny=v if kind!='cylinder-y' else np.zeros_like(v)
        nz=np.sqrt(np.maximum(0,1-nx*nx-ny*ny))
        normal=normalize(np.stack([nx,ny,nz],axis=-1))
        heights=nz*min(bw,bh)/2
    elif kind=='box':
        normal[v<-.55]=[0,-1,1]; normal[(u>.55)&(v>=-.55)]=[1,0,1]
        normal=normalize(normal); heights[:]=volume.get('height',2.)
    elif kind=='heightmap':
        heights=np.asarray(volume['heightmap'],float)
        dx=np.gradient(heights,axis=1) if w>1 else np.zeros_like(heights)
        dy=np.gradient(heights,axis=0) if h>1 else np.zeros_like(heights)
        normal=normalize(np.stack([-dx,-dy,np.ones_like(dx)],axis=-1))
    elif kind=='flat':
        normal[:]=normalize(volume.get('normal',[0,0,1])); heights[:]=volume.get('height',0.)
    return normal, np.where(mask,heights,0)


def shadow_mask(heights, mask, direction):
    """Ray march from each receiver toward light; height units are native pixels.
    Vectorised in pixkit/lighting.cast_shadow (same result as the former per-pixel loop)."""
    return _lighting.cast_shadow(np.asarray(heights, float), np.asarray(mask, bool), direction)


def shade(normals, config, material=None, shadow=None):
    material=material or {}; direct=_lighting.direct(normals,config['direction'])
    if shadow is not None: direct=np.where(shadow,0,direct)
    level=config['ambient']*(1-material.get('occlusion',0))+config['intensity']*direct
    rim=config.get('rim')
    if rim:
        level+=_lighting.rim_term(normals,rim['direction'],rim['intensity'],rim['power'])
    specular=material.get('specular')
    if specular:
        highlight=_lighting.blinn(normals,config['direction'],specular['power'],specular['intensity'])
        level+=np.where(shadow,0,highlight) if shadow is not None else highlight
    level+=material.get('emission',0)+material.get('bias',0)
    return np.clip(level,0,1)
