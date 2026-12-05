"""Improved original aircraft meshes for SKY DOMINANCE.
These are custom-generated stylized models inspired by real aircraft silhouettes.
No third-party meshes are embedded.
"""
import math, json, struct, pathlib
import numpy as np

ROOT = pathlib.Path(__file__).parent

def clamp(v,a,b):
    return max(a,min(b,v))

# Aircraft-specific proportions and shape cues
SPECS = {
    'hawk': dict(length=11.9, span=9.4, body=0.54, engines=1, twin_tail=False, canards=False,
                 wing=[(-0.16,0.14),(0.02,1.00),(0.23,0.84),(0.29,0.24)],
                 tail=[(0.20,0.18),(0.36,0.52),(0.45,0.42),(0.41,0.18)],
                 tail_angle=0.0, nose_y=0.0, cockpit=(-0.28,0.62,0.22),
                 color=[0.88,0.13,0.12,1], name='BAE Systems Hawk T1'),
    'su27': dict(length=21.9, span=14.7, body=0.90, engines=2, twin_tail=True, canards=False,
                 wing=[(-0.19,0.24),(0.03,1.00),(0.30,0.84),(0.38,0.35)],
                 tail=[(0.18,0.16),(0.42,0.54),(0.49,0.44),(0.44,0.18)],
                 tail_angle=0.0, nose_y=0.03, cockpit=(-0.30,0.56,0.20),
                 color=[0.20,0.73,0.71,1], name='Sukhoi Su-27 Flanker'),
    'su37': dict(length=22.2, span=14.7, body=0.92, engines=2, twin_tail=True, canards=True,
                 wing=[(-0.19,0.24),(0.03,1.00),(0.30,0.84),(0.38,0.35)],
                 tail=[(0.18,0.16),(0.42,0.54),(0.49,0.44),(0.44,0.18)],
                 tail_angle=0.04, nose_y=0.03, cockpit=(-0.30,0.56,0.20),
                 color=[0.57,0.66,0.83,1], name='Sukhoi Su-37 Terminator'),
    'su57': dict(length=20.1, span=14.1, body=0.92, engines=2, twin_tail=True, canards=False,
                 wing=[(-0.23,0.34),(0.05,1.00),(0.30,0.86),(0.41,0.29)],
                 tail=[(0.22,0.12),(0.40,0.44),(0.49,0.37),(0.45,0.14)],
                 tail_angle=-0.10, nose_y=0.00, cockpit=(-0.27,0.42,0.17),
                 color=[0.66,0.69,0.72,1], name='Sukhoi Su-57 Felon'),
    'f14': dict(length=19.1, span=19.5, body=0.98, engines=2, twin_tail=True, canards=False,
                wing=[(-0.09,0.20),(0.06,1.00),(0.22,0.94),(0.28,0.27)],
                tail=[(0.26,0.14),(0.39,0.45),(0.47,0.37),(0.44,0.14)],
                tail_angle=-0.02, nose_y=-0.01, cockpit=(-0.30,0.58,0.22),
                color=[0.74,0.76,0.78,1], name='Grumman F-14 Tomcat'),
    'f22': dict(length=18.9, span=13.6, body=0.88, engines=2, twin_tail=True, canards=False,
                wing=[(-0.19,0.29),(0.02,1.00),(0.24,0.90),(0.35,0.32)],
                tail=[(0.20,0.11),(0.34,0.43),(0.41,0.34),(0.38,0.12)],
                tail_angle=-0.20, nose_y=-0.01, cockpit=(-0.28,0.41,0.16),
                color=[0.65,0.67,0.69,1], name='Lockheed Martin F-22 Raptor'),
    'gripen': dict(length=14.1, span=8.4, body=0.60, engines=1, twin_tail=False, canards=True,
                   wing=[(-0.16,0.30),(0.04,1.00),(0.27,0.78),(0.36,0.22)],
                   tail=[(0.18,0.12),(0.36,0.34),(0.43,0.28),(0.38,0.12)],
                   tail_angle=0.0, nose_y=-0.02, cockpit=(-0.27,0.50,0.17),
                   color=[0.72,0.74,0.74,1], name='Saab JAS 39 Gripen')
}

# per-aircraft fuselage profile as (z_normalized, x_offset, y_offset, radius_x, radius_y)
FUSELAGE = {
    'hawk': [(-0.50,0,0.00,0.02,0.02),(-0.42,0,0.00,0.14,0.15),(-0.31,0,0.05,0.28,0.30),(-0.20,0,0.06,0.39,0.42),(-0.08,0,0.03,0.43,0.44),(0.10,0,0.00,0.41,0.35),(0.28,0,-0.01,0.30,0.26),(0.44,0,-0.03,0.16,0.15)],
    'su27': [(-0.52,0,0.00,0.02,0.02),(-0.42,0,0.01,0.16,0.15),(-0.31,0,0.07,0.38,0.34),(-0.18,0,0.10,0.62,0.50),(-0.05,0,0.08,0.70,0.56),(0.10,0,0.04,0.66,0.50),(0.24,0,-0.02,0.56,0.42),(0.38,0,-0.05,0.38,0.30),(0.49,0,-0.06,0.16,0.16)],
    'su37': [(-0.52,0,0.00,0.02,0.02),(-0.42,0,0.01,0.16,0.15),(-0.31,0,0.07,0.38,0.34),(-0.18,0,0.10,0.62,0.50),(-0.05,0,0.08,0.70,0.56),(0.10,0,0.04,0.66,0.50),(0.24,0,-0.02,0.56,0.42),(0.38,0,-0.05,0.38,0.30),(0.49,0,-0.06,0.16,0.16)],
    'su57': [(-0.52,0,0.00,0.02,0.02),(-0.43,0,0.01,0.16,0.14),(-0.31,0,0.06,0.34,0.28),(-0.17,0,0.07,0.58,0.42),(-0.01,0,0.05,0.70,0.48),(0.16,0,0.02,0.67,0.39),(0.31,0,-0.02,0.54,0.28),(0.44,0,-0.04,0.30,0.20),(0.50,0,-0.04,0.18,0.12)],
    'f14': [(-0.52,0,0.00,0.02,0.02),(-0.42,0,0.00,0.15,0.14),(-0.31,0,0.05,0.34,0.32),(-0.18,0,0.07,0.55,0.48),(-0.02,0,0.05,0.62,0.52),(0.14,0,0.03,0.60,0.45),(0.30,0,-0.02,0.51,0.36),(0.44,0,-0.04,0.31,0.22),(0.50,0,-0.04,0.17,0.13)],
    'f22': [(-0.52,0,0.00,0.02,0.02),(-0.41,0,-0.01,0.14,0.12),(-0.30,0,0.03,0.29,0.24),(-0.17,0,0.05,0.53,0.35),(-0.01,0,0.04,0.66,0.38),(0.16,0,0.02,0.63,0.31),(0.31,0,-0.02,0.49,0.23),(0.44,0,-0.03,0.28,0.16),(0.50,0,-0.03,0.15,0.10)],
    'gripen': [(-0.52,0,0.00,0.02,0.02),(-0.41,0,0.00,0.14,0.12),(-0.30,0,0.04,0.28,0.23),(-0.17,0,0.06,0.41,0.33),(-0.03,0,0.05,0.44,0.34),(0.14,0,0.01,0.41,0.28),(0.31,0,-0.02,0.28,0.18),(0.45,0,-0.03,0.15,0.10)]
}


def make_aircraft(key, cfg):
    L = cfg['length']; S = cfg['span']; R = cfg['body']; E = cfg['engines']
    parts = []

    def add(name, verts, faces, mat=0):
        parts.append((name, np.array(verts, dtype='<f4'), np.array(faces, dtype='<u2').flatten(), mat))

    def loft(name, rings, mat=0, segs=28):
        verts=[]; faces=[]
        for z,x,y,rx,ry in rings:
            for i in range(segs):
                a = math.tau * i / segs
                verts.append((x + rx*math.cos(a), y + ry*math.sin(a), z))
        for j in range(len(rings)-1):
            for i in range(segs):
                a=j*segs+i; b=j*segs+(i+1)%segs; c=b+segs; d=a+segs
                faces.extend([(a,b,c),(a,c,d)])
        # cap ends
        for i in range(1, segs-1):
            faces.extend([(0, i+1, i)])
        start=(len(rings)-1)*segs
        for i in range(1, segs-1):
            faces.extend([(start, start+i, start+i+1)])
        add(name, verts, faces, mat)

    def poly_plate(name, poly, thick, mat=0, vertical=False):
        """poly in x,y,z. Create thin plate extruded along y or x if vertical."""
        verts=[]; n=len(poly)
        for d in (-1,1):
            for x,y,z in poly:
                if vertical:
                    verts.append((x+d*thick,y,z))
                else:
                    verts.append((x,y+d*thick,z))
        faces=[]
        for i in range(n):
            j=(i+1)%n
            faces.extend([(i,j,j+n),(i,j+n,i+n)])
        center1 = np.mean(np.array(poly), axis=0)
        for i in range(1,n-1):
            faces.extend([(0,i,i+1),(n,n+i+1,n+i)])
        add(name, verts, faces, mat)

    def beam(name, a, b, r, mat=2, sides=10):
        a=np.array(a,dtype=float); b=np.array(b,dtype=float)
        d=b-a; d=d/np.linalg.norm(d)
        guide = np.array([0,0,1],dtype=float) if abs(d[2])<0.9 else np.array([0,1,0],dtype=float)
        u=np.cross(d,guide); u=u/np.linalg.norm(u)
        w=np.cross(d,u)
        verts=[]; faces=[]
        for p in (a,b):
            for i in range(sides):
                ang=math.tau*i/sides
                verts.append(tuple(p+r*(math.cos(ang)*u+math.sin(ang)*w)))
        for i in range(sides):
            j=(i+1)%sides
            faces.extend([(i,j,j+sides),(i,j+sides,i+sides)])
        add(name, verts, faces, mat)

    # fuselage, radome, canopy
    fuselage = [(L*z, L*x*0.01, R*y, R*rx, R*ry) for z,x,y,rx,ry in FUSELAGE[key]]
    loft('fuselage', fuselage, 0)
    nose = [p for p in fuselage[:4]]
    loft('radome', nose, 1)
    cz, cy, cscale = cfg['cockpit']
    canopy = [
        (L*(cz-0.04),0,R*(cy-0.10),R*0.18,R*0.07),
        (L*(cz+0.00),0,R*(cy+0.10),R*(cscale*0.95),R*(cscale*0.55)),
        (L*(cz+0.08),0,R*(cy+0.16),R*(cscale),R*(cscale*0.66)),
        (L*(cz+0.16),0,R*(cy+0.10),R*(cscale*0.85),R*(cscale*0.48)),
        (L*(cz+0.22),0,R*(cy-0.02),R*0.10,R*0.03),
    ]
    loft('canopy', canopy, 3, segs=20)
    beam('canopy_frame0',(-R*0.40,R*(cy+0.08),L*(cz+0.02)),(R*0.40,R*(cy+0.08),L*(cz+0.02)),0.025,2,8)
    beam('canopy_frame1',(-R*0.38,R*(cy+0.14),L*(cz+0.11)),(R*0.38,R*(cy+0.14),L*(cz+0.11)),0.02,2,8)

    # wing root blending for wide-bodied jets
    if key in ('su27','su37','su57','f22','f14'):
        for sgn, tag in [(-1,'L'),(1,'R')]:
            poly=[
                (sgn*R*0.50,0,L*-0.23),
                (sgn*S*0.32,0,L*-0.05),
                (sgn*S*0.24,0,L*0.18),
                (sgn*R*0.58,0,L*0.26),
            ]
            poly_plate(f'wing_root_{tag}', poly, 0.08, 0)

    # wings / flaps
    for sgn, tag in [(-1,'L'),(1,'R')]:
        root = R * (0.75 if key != 'f14' else 1.06)
        pts=[]
        for zf, xf in cfg['wing']:
            x = sgn * (root + (S*0.5-root)*xf)
            y = R*(0.04 if xf<0.3 else 0.02)
            z = L*zf
            pts.append((x,y,z))
        poly_plate(f'wing_{tag}', pts, 0.06 if key not in ('f22','su57') else 0.045, 0)

        # flap occupies trailing outer wing section
        xs = [abs(p[0]) for p in pts]
        x0 = min(xs) + (max(xs)-min(xs))*0.48
        x1 = min(xs) + (max(xs)-min(xs))*0.88
        z0 = L*(cfg['wing'][2][0]-0.09)
        z1 = L*(cfg['wing'][2][0]-0.01)
        if key=='f14':
            z0 = L*0.10; z1 = L*0.17
        flap=[(sgn*x0,R*0.05,z0),(sgn*x1,R*0.05,z0),(sgn*x1,R*0.05,z1),(sgn*x0,R*0.05,z1)]
        poly_plate(f'flap_{tag}', flap, 0.03, 1)

        # tailplanes
        tpts=[]
        for zf, xf in cfg['tail']:
            x = sgn * (R*0.58 + (S*0.28-R*0.58)*xf)
            y = R*0.12
            z = L*zf
            tpts.append((x,y,z))
        poly_plate(f'tailplane_{tag}', tpts, 0.05 if key!='f22' else 0.04, 0)

        # canards for Gripen / Su-37
        if cfg['canards']:
            canard=[
                (sgn*R*0.62, R*0.15, L*-0.27),
                (sgn*S*0.20, R*0.19, L*-0.20),
                (sgn*S*0.17, R*0.18, L*-0.12),
                (sgn*R*0.67, R*0.14, L*-0.15),
            ]
            poly_plate(f'canard_{tag}', canard, 0.03, 1)

        # side intakes or nacelle intakes
        if E == 1:
            if key in ('hawk','gripen'):
                loft(f'side_intake_{tag}', [
                    (L*-0.22, sgn*R*0.92, R*0.02, R*0.16, R*0.18),
                    (L*-0.16, sgn*R*1.05, R*0.01, R*0.26, R*0.24),
                    (L*-0.03, sgn*R*0.92, -R*0.02, R*0.22, R*0.18),
                    (L*0.05, sgn*R*0.70, -R*0.02, R*0.10, R*0.10),
                ],2,18)
        else:
            x = sgn*R*1.04
            y = -R*0.22
            scale = R*(0.58 if key in ('su57','f22') else 0.66)
            loft(f'nacelle_{tag}', [
                (L*-0.18,x,y,scale*0.65,scale*0.58),
                (L*-0.10,x,y,scale*0.95,scale*0.82),
                (L*0.04,x,y,scale*1.02,scale*0.88),
                (L*0.24,x,y,scale*0.92,scale*0.78),
                (L*0.40,x,y,scale*0.72,scale*0.62),
                (L*0.48,x,y,scale*0.54,scale*0.50),
            ],0)
            loft(f'intake_{tag}', [
                (L*-0.182,x,y,scale*0.62,scale*0.55),
                (L*-0.172,x,y,scale*0.72,scale*0.65),
            ],2,18)
            # nozzles
            loft(f'nozzle_{tag}', [
                (L*0.405,x,y,scale*0.72,scale*0.68),
                (L*0.448,x,y,scale*0.66,scale*0.62),
                (L*0.478,x,y,scale*0.54,scale*0.50),
            ],2,18)
            loft(f'exhaust_{tag}', [
                (L*0.479,x,y,scale*0.48,scale*0.44),
                (L*0.485,x,y,scale*0.44,scale*0.40),
            ],4,18)

        # fins / rudders
        if cfg['twin_tail'] or sgn == 1:
            x = sgn * (R*(1.12 if cfg['twin_tail'] else 0.0))
            out = sgn * R * (0.58 if key in ('f22','su57') else 0.18)
            lean = cfg['tail_angle']
            fin=[
                (x, R*0.32, L*0.16),
                (x+out, R*2.60, L*0.28),
                (x+out+sgn*R*lean*1.6, R*2.52, L*0.42),
                (x, R*0.34, L*0.44),
            ]
            poly_plate(f'fin_{tag}', fin, 0.06 if key!='hawk' else 0.05, 0, vertical=True)
            rudder=[
                (x+out*0.15, R*0.54, L*0.34),
                (x+out*0.82, R*2.38, L*0.35),
                (x+out*0.82, R*2.34, L*0.42),
                (x+out*0.10, R*0.56, L*0.43),
            ]
            poly_plate(f'rudder_{tag}', rudder, 0.03, 1, vertical=True)

        # nav lights and panel lines
        beam(f'winglight_{tag}', (pts[1][0], pts[1][1]+0.04, pts[1][2]-0.10), (pts[1][0], pts[1][1]+0.04, pts[1][2]+0.18), 0.05, 5 if sgn<0 else 6, 6)
        beam(f'panel_{tag}', (sgn*R*0.92,R*0.25,L*-0.07), (sgn*R*0.92,R*0.22,L*0.22), 0.018, 1, 6)

        # landing gear
        gx = sgn * (R*1.10 if E == 2 else R*0.76)
        gz = L*0.11
        gy = -R*1.35
        beam(f'gear_strut_{tag}', (gx,-R*0.26,gz), (gx,gy,gz), 0.055, 7, 8)
        beam(f'gear_wheel_{tag}', (gx-0.13,gy,gz), (gx+0.13,gy,gz), 0.24 if key in ('hawk','gripen') else 0.28, 2, 8)

    beam('gear_nose_strut', (0,-R*0.28,L*-0.26), (0,-R*1.48,L*-0.26), 0.05, 7, 8)
    beam('gear_nose_wheel', (-0.11,-R*1.48,L*-0.26), (0.11,-R*1.48,L*-0.26), 0.20 if key in ('hawk','gripen') else 0.22, 2, 8)

    mats=[]
    for name,col,metal,rough in [
        ('Livery', cfg['color'], .54, .44),
        ('Panels', [max(0,c*0.67) for c in cfg['color'][:3]]+[1], .46, .56),
        ('Engine and tires', [.045,.05,.06,1], .60, .50),
        ('Canopy', [.08,.16,.22,.92], .82, .18),
        ('Exhaust', [.17,.12,.08,1], .75, .42),
        ('Port light', [.9,.1,.06,1], .1, .3),
        ('Starboard light', [.06,.9,.22,1], .1, .3),
        ('Gear metal', [.68,.71,.74,1], .78, .36),
    ]:
        m={'name':name,'doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':col,'metallicFactor':metal,'roughnessFactor':rough}}
        if name.endswith('light'):
            m['emissiveFactor']=col[:3]
        mats.append(m)

    binary=bytearray(); views=[]; access=[]; meshes=[]; nodes=[]

    def buffer(data,target):
        while len(binary)%4: binary.append(0)
        off=len(binary); binary.extend(data)
        views.append({'buffer':0,'byteOffset':off,'byteLength':len(data),'target':target})
        return len(views)-1

    for name,v,f,mat in parts:
        bv = buffer(v.tobytes(),34962)
        bi = buffer(f.tobytes(),34963)
        i = len(access)
        access.extend([
            {'bufferView':bv,'componentType':5126,'count':len(v),'type':'VEC3','min':v.min(0).tolist(),'max':v.max(0).tolist()},
            {'bufferView':bi,'componentType':5123,'count':len(f),'type':'SCALAR'},
        ])
        meshes.append({'name':name,'primitives':[{'attributes':{'POSITION':i},'indices':i+1,'material':mat}]})
        nodes.append({'name':name,'mesh':len(meshes)-1})

    doc={
        'asset':{'version':'2.0','generator':'SKY DOMINANCE remastered aircraft workshop'},
        'scene':0,
        'scenes':[{'nodes':list(range(len(nodes)))}],
        'nodes':nodes,
        'meshes':meshes,
        'materials':mats,
        'accessors':access,
        'bufferViews':views,
        'buffers':[{'byteLength':len(binary)}],
    }
    j = json.dumps(doc,separators=(',',':')).encode()
    j += b' '*(-len(j)%4)
    while len(binary)%4: binary.append(0)
    total = 12 + 8 + len(j) + 8 + len(binary)
    path = ROOT / f'{key}.glb'
    path.write_bytes(
        struct.pack('<III',0x46546C67,2,total) +
        struct.pack('<II',len(j),0x4E4F534A) + j +
        struct.pack('<II',len(binary),0x004E4942) + binary
    )

for key,cfg in SPECS.items():
    make_aircraft(key,cfg)
    print('generated', key)
