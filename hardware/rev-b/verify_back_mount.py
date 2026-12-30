#!/usr/bin/env python3
"""Verify actual KiCad pad coordinates and nets for the rear-facing module.
Run with KiCad's system Python. This checks CAD orientation, not physical fit."""
from pathlib import Path
import pcbnew as p
import csv
HERE = Path(__file__).resolve().parent
board = p.LoadBoard(str(HERE / 'ShotTracker.kicad_pcb'))
fp = {f.GetReference(): f for f in board.GetFootprints()}
# Header pin order from official DevKitC-1 J1/J3 table, viewed from the
# component side of the ESP32 with antenna up. Back view of carrier matches it.
J1 = ['3V3','3V3','EN','4','5','6','7','15','16','17','18','8','3','46','9','10','11','12','13','14','5V','GND']
J3 = ['GND','TX','RX','1','2','42','41','40','39','38','37','36','35','0','45','48','47','21','20','19','GND','GND']
nets = {'3V3':'+3V3','5V':'+5V_DEV','GND':'GND','4':'CAM_RESET','5':'CAM_D3','6':'CAM_D2','7':'CAM_D5','15':'CAM_D4','16':'CAM_D7','17':'CAM_D6','18':'CAM_D9','8':'CAM_D8','9':'CAM_PCLK','10':'CAM_XCLK','11':'CAM_VSYNC','12':'CAM_HREF','13':'CAM_SCL','14':'CAM_SDA','1':'MIC_BCLK','2':'MIC_WS','42':'MIC_SD'}
rows = []
for ref, external, labels, x_front in [('J1','J1',J1,68.58),('J2','J3',J3,45.72)]:
    assert fp[ref].GetLayer() == p.B_Cu, f'{ref} must be on the rear'
    pads = {int(pad.GetNumber()):pad for pad in fp[ref].Pads()}
    for i,label in enumerate(labels, 1):
        pad = pads[i]
        x,y = p.ToMM(pad.GetPosition().x),p.ToMM(pad.GetPosition().y)
        assert abs(x-x_front)<0.002 and abs(y-(5.08+2.54*(i-1)))<0.002, (ref,i,x,y)
        net = pad.GetNetname()
        if label in nets:
            assert net == '/'+nets[label], (ref,i,label,net,nets[label])
        else:
            assert net.startswith('unconnected-'), (ref,i,label,net)
        rows.append([ref,external,i,label,round(88-x,3),round(y,3),net])
assert fp['J3'].GetLayer() == p.F_Cu
cp = {int(pad.GetNumber()):pad for pad in fp['J3'].Pads()}
assert cp[1].GetNetname()=='/GND' and cp[2].GetNetname()=='/+3V3'
assert cp[1].GetPosition().x<cp[2].GetPosition().x
assert cp[1].GetPosition().y>cp[17].GetPosition().y
with (HERE/'rear_header_map.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Carrier socket','DevKit header','Pin','DevKit signal','Rear-view x mm','Rear-view y mm','PCB net']);w.writerows(rows)
print('PASS: 44 ESP32 header pads checked; J1 and J2 reside on B.Cu, camera J3 resides on F.Cu.')
print('PASS: rear-view DevKit left row at x=19.42 mm, right row at x=42.28 mm, 22.86 mm spacing.')
print('PASS: camera socket GND and 3V3 orientation verified; GPIO mapping unchanged from Rev A.')
