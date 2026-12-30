# ShotTracker Rev B — ESP32 mounted on the back

**Rev B supersedes Rev A for the two-sided angled enclosure.** Same ESP32-S3, camera, microphone, electrical pin mapping and bring-up firmware. No external camera signal wires.

## Assembly

1. Place the PCB with the **BACK: ESP32-S3** silkscreen facing you, antenna cutout at the top.
2. Insert the two 22-pin female socket strips from the back; plastic housings sit on the back. Solder their through-hole tails on the front. On the rear view, DevKit J1 is the **left** row (carrier J1), DevKit J3 is the **right** row (carrier J2).
3. Plug the ESP32-S3-DevKitC-1 N8R8 or N16R8 into those sockets, components facing **outward**, antenna up, USB connectors down. Use the 3V3 and GND pin-1 labels. No twisting, reversing, or swapping rows.
4. Install the 2×9 female camera socket on the front and solder its tails from the back. Plug in the Adafruit 5839 OV5640 camera breakout using its specified adjacent header rows. GND and 3V are the lower pair on carrier J3 in the front view. Match the actual camera labels before power-up.
5. Attach the complete assembly to the angled enclosure with nonconductive standoffs and mechanical supports for both modules. Check the enclosure depth, rear USB access, antenna clearance, and that exposed solder tails on either side do not touch the opposing module. Protect and tether the enclosure above the backboard.

![Assembly orientation](preview/assembly.svg)

In front-view coordinates (cutout up), J1 is at x=68.58 mm and J2 is at x=45.72 mm. Looking at the **back** with the cutout up, J1 appears left, J2 right. Both rows have pin 1 at y=5.08 mm and pin 22 at y=58.42 mm. Pitch is 2.54 mm; row-center spacing is 22.86 mm. The camera socket has been moved close to the camera GPIO row; the sensor face points outward on the front. The board remains 88 × 68 mm, two layers, four M3 holes. The copper routing has been rebuilt.

## Files

- Open [ShotTracker.kicad_pro](ShotTracker.kicad_pro) in KiCad 10 after cloning/downloading the repository.
- [Schematic](preview/schematic.pdf), [front layout](preview/board-front.svg), [rear layout (viewed from back)](preview/board-back.svg)
- [Gerber package](ShotTracker-rev-b-gerbers.zip)
- [BOM](BOM.csv), [camera/mic pinmap](pinmap.csv), [complete rear header map](rear_header_map.csv)
- [Electrical rules check](erc.txt), [PCB design rules and schematic comparison](drc.txt), [orientation check](orientation-check.txt)

The source is [generate.py](generate.py). The additional [verify_back_mount.py](verify_back_mount.py) checks all 44 physical ESP32 pads, coordinates, sides and nets directly against the intended DevKit header mapping. It also verifies front camera connector position and polarity. Run with KiCad's system Python. Re-run ERC/DRC and regenerate artwork after edits.

## Hardware and power

The selected parts are unchanged: official ESP32-S3-DevKitC-1 N8R8/N16R8 (8 MB PSRAM), Adafruit 5839 OV5640 120° 5 MP low-distortion breakout, and INMP441 3.3 V external acoustic mic. No raw lithium battery input or charging circuit. Use power via DevKit USB or the optional switched regulated 5 V J6 supply, never both at once. Verify pin polarity, supply voltage and regulator performance before attaching camera or microphone. Use the same [diagnostic firmware](../../firmware/bringup/README.md) and the detailed [Rev A build / power / mounting guidance](../rev-a/README.md), except follow **Rev B's orientation and placement**, not Rev A's front-mounted ESP32 instructions.

The camera angle is set by the enclosure, not by the header pins. The microphone remains a separate wired breakout at its keyed connector.

## Verification limits

KiCad and numerical pad-map verification establish that the mirrored rear mounting is correct in CAD. The physical carrier, finished enclosure, purchased module header fit and electrical performance have not been bench-tested. Check using a 1:1 print and the actual components before manufacturing; the Gerber package is for prototype review. The hardware is not approved for installation until mechanically and electrically validated. No board order is placed.
