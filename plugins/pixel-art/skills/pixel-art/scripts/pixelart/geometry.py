"""Integer geometry; no bitmap scaling or rotation (ALG-01)."""
def line(x0,y0,x1,y1):
    dx,dy=abs(x1-x0),-abs(y1-y0); sx=1 if x0<x1 else -1; sy=1 if y0<y1 else -1
    error=dx+dy; points=[]
    while True:
        points.append((x0,y0))
        if (x0,y0)==(x1,y1): return points
        twice=2*error
        if twice>=dy: error+=dy; x0+=sx
        if twice<=dx: error+=dx; y0+=sy


def iso(x,y,height=0,tile_width=16):
    if tile_width % 4: raise ValueError('isometric tile width must be divisible by four')
    return ((x-y)*tile_width//2,(x+y)*tile_width//4-height)
