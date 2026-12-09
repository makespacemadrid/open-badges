#!/usr/bin/env python3
# Uso: python bed_layout.py <separación mm> <torre mm (0 = sin torre)> <D[,D...]> [salida.json]
#   sin salida.json: tabla de piezas por cama para cada D; con ella: guarda la colocación.
# Busca cuántas medallas caben en la cama, por diámetro.
# Pieza: disco D + pestaña (loop_d=8, solape 1.5) como en el .scad.
import numpy as np, sys
from shapely.geometry import Point, box
from shapely.ops import unary_union
from shapely import affinity
BED, MARGIN, GAP = 180.0, 3.0, float(sys.argv[1]) if len(sys.argv)>1 else 3.0
LOOP_D, OVER = 8.0, 1.5
def piece(D, tab=True):
    R=D/2; parts=[Point(0,0).buffer(R,64)]
    if tab:
        cy=R+LOOP_D/2-OVER
        parts.append(unary_union([Point(0,cy).buffer(LOOP_D/2,32),Point(0,R-LOOP_D).buffer(LOOP_D/2,32)]).convex_hull)
    return unary_union(parts)
area=box(MARGIN,MARGIN,BED-MARGIN,BED-MARGIN)
TOWER=float(sys.argv[2]) if len(sys.argv)>2 else 0
tower=box(BED-MARGIN-TOWER,BED-MARGIN-TOWER,BED-MARGIN,BED-MARGIN).buffer(GAP) if TOWER else None
def min_shift(a, b_fn, lo, hi):
    # mínimo t en [lo,hi] tal que a no toca b_fn(t) (con GAP)
    ab=a.buffer(GAP/2,16)
    if ab.intersects(b_fn(hi).buffer(GAP/2,16)): return None
    for _ in range(22):
        m=(lo+hi)/2
        if ab.intersects(b_fn(m).buffer(GAP/2,16)): lo=m
        else: hi=m
    return hi
def best(D, tab=True):
    res=(0,None)
    for th in range(0,181,15) if tab else [0]:
        for alt in ([False,True] if tab else [False]):
            P0=affinity.rotate(piece(D,tab),th,origin=(0,0))
            P1=affinity.rotate(P0,180,origin=(0,0)) if alt else P0
            # pitch dentro de la fila
            px=min_shift(P0, lambda t: affinity.translate(P0,t,0), 0, 3*D)
            minx,miny,maxx,maxy=P0.bounds
            rows=[]; y=MARGIN-miny; total=0; prev=[]; place=[]
            ri=0
            while True:
                P=P1 if (alt and ri%2) else P0
                bx=P.bounds
                bestrow=None
                for s in np.linspace(0,px,9,endpoint=False):
                    xs=np.arange(MARGIN-bx[0]+s, BED-MARGIN-bx[2]+1e-6, px)
                    if len(xs)==0: continue
                    row_fn=lambda t: unary_union([affinity.translate(P,x,t) for x in xs])
                    if prev:
                        lo=prev[-1][1]-3*D
                        t=min_shift(unary_union([r for r,_ in prev[-2:]]), row_fn, lo, prev[-1][1]+3*D)
                        t=max(t, MARGIN-bx[1])
                    else: t=MARGIN-bx[1]
                    if t+bx[3]>BED-MARGIN+1e-6: continue
                    key=(t, -len(xs))
                    if bestrow is None or key<bestrow[0]: bestrow=(key,xs,t)
                if bestrow is None: break
                _,xs,t=bestrow
                if tower is not None: xs=[x for x in xs if not affinity.translate(P,x,t).intersects(tower)]
                prev.append((unary_union([affinity.translate(P,x,t) for x in xs]),t)); total+=len(xs); place+=[(x,t,th+(180 if (alt and ri%2) else 0)) for x in xs]; ri+=1
            if total>res[0]: res=(total,(th,alt,place))
    return res
if __name__=='__main__' and len(sys.argv)<5:
    for D in [float(v) for v in sys.argv[3].split(',')]:
        n,info=best(D)
        print(f"torre={TOWER} D={D}  {n} piezas  (giro {info[0]}°, filas alternas={info[1]})", flush=True)

if __name__=='__main__' and len(sys.argv)>=5:
    import json
    D=float(sys.argv[3]); n,(th,alt,place)=best(D)
    # comprobación: sin solapes y dentro de la cama / fuera de la torre
    ps=[affinity.translate(affinity.rotate(piece(D),r,origin=(0,0)),x,y) for x,y,r in place]
    for i,a in enumerate(ps):
        assert area.buffer(1e-6).contains(a), i
        if tower is not None: assert not a.intersects(tower), i
        for b in ps[i+1:]: assert a.distance(b)>=GAP-1e-3
    if not TOWER:  # centrar el conjunto en la cama: Orca recentra al cargar
        minx,miny,maxx,maxy=unary_union(ps).bounds
        dx,dy=BED/2-(minx+maxx)/2, BED/2-(miny+maxy)/2
        place=[(x+dx,y+dy,r) for x,y,r in place]
    json.dump({"diameter":D,"gap":GAP,"tower":TOWER,"pieces":place}, open(sys.argv[4],"w"))
    print(n, "piezas ->", sys.argv[4])
