#!/usr/bin/env python3
"""Generate Rev B KiCad schematic and initial PCB. Requires KiCad pcbnew and numpy."""
import pcbnew as p, uuid, math, os, json, csv
from pathlib import Path
import numpy as np
import heapq
from collections import defaultdict
OUT=Path(__file__).resolve().parent
def uid(key): return str(uuid.uuid5(uuid.NAMESPACE_URL,'opensportsense-shottracker-revb:'+key))
def q(s): return json.dumps(str(s),ensure_ascii=False)
def V(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def mm(v): return p.ToMM(v)
def sympin(label,net=None): return (str(label),net)
# Row headers follow Espressif J1/J3 top to bottom, antenna end first.
left=['3V3','3V3','EN',4,5,6,7,15,16,17,18,8,3,46,9,10,11,12,13,14,'5V','GND']
right=['GND','TX','RX',1,2,42,41,40,39,38,37,36,35,0,45,48,47,21,20,19,'GND','GND']
# Camera mapping chosen to keep bus at J1 and avoid strapping, USB and octal PSRAM pins.
# D2..D9 are OV5640 sensor names; driver d0..d7 map to D2..D9.
cam={
 'CAM_SDA':14,'CAM_SCL':13,'CAM_HREF':12,'CAM_VSYNC':11,
 'CAM_XCLK':10,'CAM_PCLK':9,'CAM_D8':8,'CAM_D9':18,
 'CAM_D6':17,'CAM_D7':16,'CAM_D4':15,'CAM_D5':7,
 'CAM_D2':6,'CAM_D3':5,'CAM_RESET':4,
}
mic={'MIC_BCLK':1,'MIC_WS':2,'MIC_SD':42}
mapping={v:k for k,v in {**cam,**mic}.items()}
def devnet(pin):
    return {'3V3':'+3V3','5V':'+5V_DEV','GND':'GND'}.get(pin,mapping.get(pin))
def devpins(row): return [sympin('GPIO'+str(x) if isinstance(x,int) else x,devnet(x)) for x in row]
S='Connector_PinSocket_2.54mm:PinSocket_1x{}_P2.54mm_Vertical'
JST='Connector_JST:JST_PH_B{}B-PH-K_1x0{}_P2.00mm_Vertical'
# Coordinate system FRONT view, mm. J1/J2 on BACK; as seen from FRONT, dev board left header is on the right. Camera lens projects LEFT of the front socket.
# Adafruit top view: inner row towards lens, first pin at lower end when lens points left.
parts={}
def part(ref,value,fp,pos,rot,pins,sch):
    parts[ref]=dict(value=value,fp=fp,pos=pos,rot=rot,pins=pins,sch=sch)
part('J1','DevKitC J1 (rear left)',S.format('22'),(68.58,5.08),0,devpins(left),(35.56,30.48))
part('J2','DevKitC J3 (rear right)',S.format('22'),(45.72,5.08),0,devpins(right),(101.6,30.48))
# One standard 2x9 female socket. At 180 degrees pad 1 is inner/left,
# pad 2 outer/right; viewed from above, the lens extends to the left.
part('J3','OV5640 2x9 socket','Connector_PinSocket_2.54mm:PinSocket_2x09_P2.54mm_Vertical',(76.2,43.18),180,[sympin(a,b) for a,b in [
 ('G','GND'),('3V','+3V3'),('SDA','CAM_SDA'),('SCL','CAM_SCL'),('HS','CAM_HREF'),('VS','CAM_VSYNC'),('XC','CAM_XCLK'),('PC','CAM_PCLK'),('D8','CAM_D8'),('D9','CAM_D9'),('D6','CAM_D6'),('D7','CAM_D7'),('D4','CAM_D4'),('D5','CAM_D5'),('D2','CAM_D2'),('D3','CAM_D3'),('PD',None),('RT','CAM_RESET')]],(165.1,30.48))
part('J5','I2S microphone',JST.format(6,6),(35.56,17.78),270,[sympin(a,b) for a,b in [
 ('3V3','+3V3'),('GND','GND'),('SCK','MIC_BCLK'),('WS','MIC_WS'),('SD','MIC_SD'),('L/R','GND')]],(165.1,83.82))
part('J6','Regulated 5V IN',JST.format(2,2),(56.388,60.96),0,[sympin('5V_IN','+5V_IN'),sympin('GND','GND')],(35.56,109.22))
part('J7','External SPST switch',JST.format(2,2),(63.5,60.96),0,[sympin('IN','+5V_IN'),sympin('OUT','+5V_DEV')],(101.6,109.22))
part('C1','47uF / 10V','Capacitor_THT:CP_Radial_D5.0mm_P2.00mm',(78.74,54.61),0,[sympin('+','+3V3'),sympin('-','GND')],(228.6,83.82))
part('C2','100nF','Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm',(26.67,31.75),0,[sympin('1','+3V3'),sympin('2','GND')],(228.6,109.22))
part('R1','100k','Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal',(26.67,37.592),0,[sympin('1','MIC_SD'),sympin('2','GND')],(165.1,109.22))
root=uid('schematic')
def make_symbol(ref,d):
    n=len(d['pins']); h=n*2.54+2.54
    out=[f'(symbol "ShotTracker:{ref}" (pin_names (offset 0.75)) (in_bom yes) (on_board yes)',
         f'(property "Reference" "{ref[0]}" (at 0 2.54 0) (effects (font (size 1.27 1.27))))',
         f'(property "Value" {q(d["value"])} (at 0 -{h+2.54:.2f} 0) (effects (font (size 1.0 1.0))))',
         f'(property "Footprint" {q(d["fp"])} (at 0 0 0) (effects (font (size 1 1)) (hide yes)))',
         f'(symbol "{ref}_0_1" (rectangle (start -7.62 1.27) (end 7.62 -{h-2.54:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))',
         f'(symbol "{ref}_1_1"']
    for i,(label,net) in enumerate(d['pins'],1):
        out.append(f'(pin passive line (at 12.7 {-2.54*(i-1):.2f} 180) (length 5.08) (name {q(label)} (effects (font (size 1.0 1.0)))) (number "{i}" (effects (font (size 1.0 1.0)))))')
    return '\n'.join(out)+'))'
lib='(kicad_symbol_lib (version 20251024) (generator kicad_symbol_editor)\n'+ '\n'.join(make_symbol(r,d).replace('ShotTracker:','') for r,d in parts.items())+')\n'
(OUT/'ShotTracker.kicad_sym').write_text(lib)
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "ShotTracker") (type "KiCad") (uri "${KIPRJMOD}/ShotTracker.kicad_sym") (options "") (descr "Rev B carrier interface symbols")))\n')
out=[f'(kicad_sch (version 20250114) (generator eeschema) (uuid "{root}") (paper "A4") (title_block (title "OpenSportSense ShotTracker Rev B") (rev "B"))','(lib_symbols',* [make_symbol(r,d) for r,d in parts.items()],')']
for r,d in parts.items():
    x,y=d['sch']; u=uid(r); val=d['value']
    out.append(f'(symbol (lib_id "ShotTracker:{r}") (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid "{u}") (property "Reference" "{r}" (at {x} {y-5.08} 0) (effects (font (size 1.27 1.27)))) (property "Value" {q(val)} (at {x} {y-2.54} 0) (effects (font (size 1 1)))) (property "Footprint" {q(d["fp"])} (at {x} {y} 0) (effects (font (size 1 1)) (hide yes)))')
    out.extend(f'(pin "{i}" (uuid "{uid(r+str(i))}"))' for i in range(1,len(d['pins'])+1))
    out.append(f'(instances (project "ShotTracker" (path "/{root}" (reference "{r}") (unit 1)))))')
    for i,(label,net) in enumerate(d['pins'],1):
        yy=round(y+2.54*(i-1),2); xx=round(x+12.7,2)
        if net:
            out.append(f'(wire (pts (xy {xx} {yy}) (xy {xx+5.08:.2f} {yy})) (stroke (width 0) (type default)) (uuid "{uid(r+"wire"+str(i))}"))')
            out.append(f'(label {q(net)} (at {xx+5.08:.2f} {yy} 0) (effects (font (size 1 1)) (justify left bottom)) (uuid "{uid(r+"lab"+str(i))}"))')
        else: out.append(f'(no_connect (at {xx} {yy}) (uuid "{uid(r+"nc"+str(i))}"))')
for i,(x,y,t) in enumerate([(25.4,15.24,'ESP32-S3 DevKitC-1 N8R8/N16R8; mount on rear'),(155,15.24,'Adafruit 5839 OV5640, 120 deg low distortion'),(25.4,140,'5V input is regulated only. Never connect raw Li-ion. Disconnect external 5V before USB.'),(25.4,145,'Camera PD is intentionally open (breakout pulldown); RESET driven. XCLK jumper EXT.'),(25.4,150,'MIC: INMP441 breakout, 3.3V. Wire by signal name, NOT generic module pin order.')]):
    out.append(f'(text {q(t)} (at {x} {y} 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{uid("text"+str(i))}"))')
out.append('(sheet_instances (path "/" (page "1"))) )')
(OUT/'ShotTracker.kicad_sch').write_text('\n'.join(out)+'\n')
# Save board, use only standard library footprints.
b=p.BOARD(); b.SetCopperLayerCount(2)
netnames=sorted(set(n for d in parts.values() for _,n in d['pins'] if n))
nets={}
for name in netnames:
    nn=p.NETINFO_ITEM(b,'/'+name);b.Add(nn);nets[name]=nn
pads=defaultdict(list); allpads=[]
for r,d in parts.items():
    l,f=d['fp'].split(':'); fp=p.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',f)
    assert fp, d['fp']
    fp.SetFPID(p.LIB_ID(l,f));fp.SetReference(r);fp.SetValue(d['value']);fp.SetOrientationDegrees(d['rot']);fp.SetPosition(V(*d['pos']))
    fp.SetPath(p.KIID_PATH('/'+root+'/'+uid(r)))
    fp.Value().SetVisible(False)
    fp.Reference().SetTextSize(V(0.85,0.85));fp.Reference().SetTextThickness(p.FromMM(.13))
    b.Add(fp)
    if r in ('J1','J2'):
        # Rear-facing DevKit: flip socket to B side without reversing pad order along Y.
        fp.Flip(fp.GetPosition(),False)
        assert fp.GetLayer()==p.B_Cu
        for pad in fp.Pads():
            assert abs(mm(pad.GetPosition().x)-d['pos'][0])<.001
            assert abs(mm(pad.GetPosition().y)-(d['pos'][1]+(int(pad.GetNumber())-1)*2.54))<.001
    for pad in fp.Pads():
        index=int(pad.GetNumber())-1; net=d['pins'][index][1]
        if net: pad.SetNet(nets[net]);pads[net].append(pad)
        else:
            name=f"unconnected-({r}-{d['pins'][index][0]}-Pad{index+1})";nn=p.NETINFO_ITEM(b,name);b.Add(nn);pad.SetNet(nn)
        allpads.append((pad,net))
# Outline, antenna area cutout top open under DevKit antenna (between rows).
# 88mm x 68mm, 12mm deep cutout; no mechanical hold over antenna.
outline=[(0,0),(49.0,0),(49.0,15.24),(65.3,15.24),(65.3,0),(88,0),(88,68),(0,68)]
for a,z in zip(outline,outline[1:]+outline[:1]):
    s=p.PCB_SHAPE(b);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(V(*a));s.SetEnd(V(*z));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
for i,(x,y) in enumerate([(4,4),(4,64),(84,4),(84,64)],1):
    l='MountingHole';f='MountingHole_3.2mm_M3';fp=p.FootprintLoad('/usr/share/kicad/footprints/'+l+'.pretty',f)
    fp.SetFPID(p.LIB_ID(l,f));fp.SetReference('H'+str(i));fp.SetValue('M3');fp.SetPosition(V(x,y));fp.SetAttributes(fp.GetAttributes() | p.FP_BOARD_ONLY);fp.Reference().SetVisible(False);fp.Value().SetVisible(False);b.Add(fp)
    for pad in fp.Pads():allpads.append((pad,None))
def silk(t,x,y,size=1,layer=p.F_SilkS):
    s=p.PCB_TEXT(b);s.SetText(t);s.SetPosition(V(x,y));s.SetTextSize(V(size,size));s.SetTextThickness(p.FromMM(.15));s.SetLayer(layer);s.SetMirrored(layer==p.B_SilkS);b.Add(s)
silk('OPENSPORTSENSE',20,6,1.3);silk('SHOT TRACKER  REV B',20,8,1)
silk('FRONT: CAMERA',22,12,1.2);silk('LENS <',55,30,1.1);silk('G / 3V',77.47,45.7,.85)
silk('ANTENNA',57.15,17.4,.9);silk('USB END',57.15,56,.9)
silk('MIC 1:3V3',35.5,14.7,.8);silk('5V IN',56.4,65.3,.8);silk('SW',63.5,65.3,.8)
silk('NO RAW BATTERY',15.5,64,1)
silk('BACK: ESP32-S3',57.15,20,1.1,p.B_SilkS)
silk('ANTENNA END',57.15,17.4,.9,p.B_SilkS)
silk('USB END',57.15,63,.9,p.B_SilkS)
silk('DEV J1',74.0,5.08,.85,p.B_SilkS)
silk('DEV J3',40.0,5.08,.85,p.B_SilkS)
silk('3V3',74.0,8.3,.8,p.B_SilkS)
silk('GND',40.0,8.3,.8,p.B_SilkS)
# Move references away from routable pads using footprint defaults except camera socket.
for fp in b.GetFootprints():
    if fp.GetReference() in ['J3','J4']:
        x,y=parts[fp.GetReference()]['pos'];fp.Reference().SetPosition(V(x,y-23.3));fp.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
# A* router on 0.254mm grid. 2 layers, use through-hole pads as transitions.
GRID=.254; NX=int(88/GRID)+1; NY=int(68/GRID)+1
X,Y=np.meshgrid(np.arange(NX)*GRID,np.arange(NY)*GRID,indexing='ij')
# obstacle for all edge clearances including cutout and mount holes
outside=(X<.9)|(X>87.1)|(Y<.9)|(Y>67.1)|((X>48.1)&(X<66.2)&(Y<16.14))
drawn=[]; via_drawn=[]
def xy(pad):
    pt=pad.GetPosition();return (mm(pt.x),mm(pt.y))
def grid(pt):return tuple(int(round(v/GRID)) for v in pt)
def point(g):return (g[0]*GRID,g[1]*GRID)
def dist(a,c):return math.hypot(a[0]-c[0],a[1]-c[1])
def disk(arr,c,r):
    x,y=c;i0=max(0,int((x-r)/GRID));i1=min(NX,int((x+r)/GRID)+2);j0=max(0,int((y-r)/GRID));j1=min(NY,int((y+r)/GRID)+2)
    arr[i0:i1,j0:j1]|=(X[i0:i1,j0:j1]-x)**2+(Y[i0:i1,j0:j1]-y)**2<=r*r
def line_mask(arr,a,c,r):
    i0=max(0,int((min(a[0],c[0])-r)/GRID));i1=min(NX,int((max(a[0],c[0])+r)/GRID)+2)
    j0=max(0,int((min(a[1],c[1])-r)/GRID));j1=min(NY,int((max(a[1],c[1])+r)/GRID)+2)
    xx=X[i0:i1,j0:j1]-a[0];yy=Y[i0:i1,j0:j1]-a[1];dx=c[0]-a[0];dy=c[1]-a[1];den=dx*dx+dy*dy
    t=np.clip((xx*dx+yy*dy)/den,0,1) if den else 0
    arr[i0:i1,j0:j1]|=(xx-t*dx)**2+(yy-t*dy)**2<=r*r
def masks(net,width):
    obs=np.stack([outside.copy(),outside.copy()]); vm=outside.copy()
    for pad,n in allpads:
        if n==net: continue
        sz=pad.GetSize();rad=(math.hypot(mm(sz.x),mm(sz.y)) if pad.GetShape()==p.PAD_SHAPE_RECT else max(mm(sz.x),mm(sz.y)))/2
        for a in obs:disk(a,xy(pad),rad+width/2+.24)
        disk(vm,xy(pad),rad+.4+.27)
    for n,l,a,c,w in drawn:
        if n==net:continue
        line_mask(obs[l],a,c,w/2+width/2+.295)
        line_mask(vm,a,c,w/2+.4+.27)
    for n,c in via_drawn:
        if n==net:continue
        for a in obs: disk(a,c,.4+width/2+.295)
        disk(vm,c,.8+.27)
    return obs,vm
DIR=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
def route(net,a,c,width=.25):
    start=grid(a); goal=grid(c); obs,vm=masks(net,width)
    # allow exact pad center, but no crossing obstacle
    for k in (0,1): obs[k,start[0],start[1]]=False;obs[k,goal[0],goal[1]]=False
    def heur(x,y):return math.hypot(x-goal[0],y-goal[1])
    queue=[];cost={};previous={}
    for l in [0,1]:
        s=(*start,l);cost[s]=0;heapq.heappush(queue,(heur(*start),0,s))
    end=None
    while queue:
        _,g,s=heapq.heappop(queue)
        if g!=cost[s]:continue
        x,y,l=s
        if (x,y)==goal:end=s;break
        for dx,dy,w in DIR:
            i,j=x+dx,y+dy
            if not(0<=i<NX and 0<=j<NY) or obs[l,i,j]:continue
            if dx and dy and (obs[l,i,y] or obs[l,x,j]):continue
            ns=(i,j,l);ng=g+w
            if ng<cost.get(ns,float('inf')):
                cost[ns]=ng;previous[ns]=s;heapq.heappush(queue,(ng+heur(i,j),ng,ns))
        if not vm[x,y] and not obs[1-l,x,y]:
            ns=(x,y,1-l);ng=g+12
            if ng<cost.get(ns,float('inf')):
                cost[ns]=ng;previous[ns]=s;heapq.heappush(queue,(ng+heur(x,y),ng,ns))
    if not end: print('UNROUTED',net,a,c,flush=True);return False
    path=[end]
    while path[-1] in previous:path.append(previous[path[-1]])
    path.reverse()
    def seg(l,aa,cc):
        if dist(aa,cc)<.0001:return
        tr=p.PCB_TRACK(b);tr.SetStart(V(*aa));tr.SetEnd(V(*cc));tr.SetWidth(p.FromMM(width));tr.SetLayer([p.F_Cu,p.B_Cu][l]);tr.SetNet(nets[net]);b.Add(tr);drawn.append((net,l,aa,cc,width))
    seg(path[0][2],a,point(path[0]))
    j=0
    while j<len(path)-1:
        z=path[j];k=j+1;n=path[k]
        if z[2]!=n[2]:
            via=p.PCB_VIA(b);via.SetPosition(V(*point(z)));via.SetWidth(p.FromMM(.8));via.SetDrill(p.FromMM(.4));via.SetViaType(p.VIATYPE_THROUGH);via.SetLayerPair(p.F_Cu,p.B_Cu);via.SetNet(nets[net]);b.Add(via);via_drawn.append((net,point(z)));j=k;continue
        dv=(n[0]-z[0],n[1]-z[1])
        while k+1<len(path) and path[k+1][2]==z[2] and (path[k+1][0]-path[k][0],path[k+1][1]-path[k][1])==dv:k+=1
        seg(z[2],point(z),point(path[k]));j=k
    seg(path[-1][2],point(path[-1]),c)
    print('routed',net,round(cost[end]*GRID,1),'mm weighted',flush=True);return True
# Route high-speed bus and controls first, then power/ground with wider tracks.
order=['+5V_IN','+5V_DEV','+3V3','CAM_SCL','CAM_VSYNC','CAM_PCLK','CAM_D9','CAM_D7','CAM_D5','CAM_D3','CAM_RESET','CAM_SDA','CAM_HREF','CAM_XCLK','CAM_D8','CAM_D6','CAM_D4','CAM_D2','MIC_BCLK','MIC_WS','MIC_SD','GND']
for net in order:
    ps=pads[net]
    if len(ps)<2:continue
    vs=[xy(pad) for pad in ps]
    connected=[vs.pop(0)]
    while vs:
        a,c=min(((a,c) for a in connected for c in vs),key=lambda z:dist(*z))
        ok=route(net,a,c,.5 if net in ('+5V_DEV','+5V_IN','+3V3','GND') else .25)
        vs.remove(c);connected.append(c)
# ground pours, respecting edge cutout; copper keepout by cutout and no antenna routing in that space.
for layer in [p.F_Cu,p.B_Cu]:
    zone=p.ZONE(b);zone.SetLayer(layer);zone.SetNet(nets['GND']);zone.SetLocalClearance(p.FromMM(.25));zone.SetThermalReliefGap(p.FromMM(.3));zone.SetThermalReliefSpokeWidth(p.FromMM(.35));zone.SetMinThickness(p.FromMM(.2));zone.SetPadConnection(p.ZONE_CONNECTION_FULL)
    poly=zone.Outline();poly.NewOutline()
    for x,y in [(0.4,0.4),(87.6,0.4),(87.6,67.6),(.4,67.6)]:poly.Append(int(p.FromMM(x)),int(p.FromMM(y)))
    b.Add(zone)
p.SaveBoard(str(OUT/'ShotTracker.kicad_pcb'),b)
print("done",flush=True)
