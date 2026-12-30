# ShotTracker carrier PCB — Rev A

**Prototype review required before manufacture.** Created 2026-12-30. KiCad 10.0.8. Design checks pass, but electrical, mechanical and real-world testing are still pending.

## Components and approach

The earlier $6.98 OV5640 ribbon listing did not provide a verified mating connector, power rails, or FPC pinout. A 24-contact connector alone does not guarantee compatibility. Rev A therefore uses [Adafruit 5839](https://www.adafruit.com/product/5839), a documented 120° low-distortion OV5640 5 MP breakout with a 3.3 V supply interface. The vendor's listed price was $12.50 when researched. A bare FPC board can be explored later when the exact camera module and its electrical drawing are selected.

Use Espressif **ESP32-S3-DevKitC-1 N8R8 or N16R8**, with 8 MB octal PSRAM, official 2 × 22 header geometry (2.54 mm pitch, 22.86 mm row center spacing). Do not assume a generic ESP32-S3 board has the same pin assignment or width. The N8R8 board was listed at $15 by Mouser, N16R8 at $13.24 but not in stock in the researched listing. Verify variant, current price, availability, and connector geometry. Cheaper clones may fit but are not verified.

The microphone is a replaceable 3.3 V INMP441 I2S breakout, wired to a keyed 6-pin connector by signal name. It measures airborne sound, not mechanical vibration. This is a prototype with no IMU, no contact mic, and no added charging circuit.

## Board details

- 88 × 68 mm nominal outline, two copper layers.
- Four 3.2 mm non-plated M3 mounting holes, nearest nominal corners at (4,4), (4,64), (84,4), (84,64) mm.
- Antenna cutout between MCU socket rows at top edge. Keep metal mounting hardware, conductive enclosures, power wiring and batteries clear of the antenna. Actual antenna performance must be checked on the mounted assembly.
- 0.25 mm nominal signal tracks; 0.50 mm nominal power tracks. Ground copper pours on both outer layers. The ground plane connects directly to pads; soldering may require a temperature-controlled iron with adequate heat capacity.
- All carrier components use through-hole footprints. The DevKit and camera plug into female sockets; no surface-mount assembly is required.
- Suggested basic prototype stackup: 1.6 mm FR-4, 1 oz copper, two layers; no stencil. Confirm manufacturer's minimum rules, gerber/drill preview and fit.
- The camera board plugs in perpendicular to the two header rows with its lens-side PCB extension left, outside the ESP32 board. Set actual viewing angle mechanically; the carrier board itself does not provide an adjustable mount. Mount the board securely using the holes and a nonconductive support under the camera breakout; do not let the pins carry impact loads.

## Connectors and orientation

Use the PCB top view, with the antenna cutout at the top and MCU USB connectors at the bottom. On J1 and J2, pin 1 is the antenna end. J1 is the DevKit's J1 left row; J2 is the DevKit's J3 right row. Confirm labels before insertion.

J3 is a single 2 × 9 2.54 mm female socket for the **two adjacent 9-pin rows** specified in the Adafruit assembly guide, not the alternate breadboard-spacing rows. Viewed from the carrier front, with the lens pointing left, the bottom pair is GND (left, pad 1) and 3V (right, pad 2). Align by these actual printed camera signal names, NOT a generic camera numbering system. Do not power if the header orientation has not been checked. Leave the breakout's XCLK jumper at EXT; drive XC with the MCU. PD is left disconnected because the breakout already pulls it low. The board drives RESET.

| Camera breakout | Carrier pad | GPIO |
|---|---:|---:|
| G | 1 | GND |
| 3V | 2 | 3.3 V |
| SDA | 3 | 14 |
| SCL | 4 | 13 |
| HS | 5 | 12 |
| VS | 6 | 11 |
| XC | 7 | 10 |
| PC | 8 | 9 |
| D8 | 9 | 8 |
| D9 | 10 | 18 |
| D6 | 11 | 17 |
| D7 | 12 | 16 |
| D4 | 13 | 15 |
| D5 | 14 | 7 |
| D2 | 15 | 6 |
| D3 | 16 | 5 |
| PD | 17 | NC |
| RT | 18 | 4 |

Camera sensor D2–D9 correspond to esp_camera d0–d7. J5 microphone cable pins are: 1 3.3V, 2 GND, 3 SCK/GPIO1, 4 WS/GPIO2, 5 SD/GPIO42, 6 L/R grounded for left channel. Breakout pin arrangements vary; use a wired harness, not direct insertion. Ensure the microphone breakout has local supply decoupling and its enable pin asserted if exposed. All other MCU GPIO not listed are intentionally unconnected; reserved PSRAM pins and USB/UART pins are not used.

## Power and safety

The dev board's 3.3 V output powers the camera and microphone; C1 provides local bulk decoupling and C2 bypasses the microphone rail; R1 is a 100 kΩ microphone SD pull-down.

For first testing, power the DevKit through its USB port with a reliable 5 V USB supply. For portable use, a protected regulated 5 V USB power bank is the simplest solution. Alternatively J6 takes **regulated 5 V only** (pin 1 +5 V, pin 2 GND) through the off-board SPST switch connected to J7. The external supply must provide adequate transient current (start with a rated 5 V / 2 A source); measure actual consumption. J7 must be closed for J6 power to reach the DevKit. Switch does not cut power supplied through USB.

Do not use J6 with an unregulated Li-ion/LiPo cell; this carrier has no cell charger, protection circuit, boost converter, or reverse-polarity protection. Do not simultaneously feed USB and J6; disconnect external 5 V before USB programming. Check polarity before connecting and use a protected pack with its own certified charging system. Confirm 3.3 V rail remains within the selected components' limits during camera and Wi-Fi activity; measure regulator temperature under prolonged load. If inadequate, revise the carrier with a separate regulator and appropriate power sequencing rather than continuing with brownouts.

## Top-of-backboard mounting

Clamp above the backboard's top center edge, not beside the hoop or on the playing surface. The camera faces the court and down toward the rim; the electronics and power pack should be protected behind the backboard. Use a securely retained, non-marring enclosure, an adjustable tilt, and independent safety tether attached to a suitable structural point. Avoid drilling or clamping a tempered glass panel without facility/hoop manufacturer approval. Test mounting on a low fixture first, inspect mechanical security and consult the facility before overhead installation; keep the enclosure from impacting the rim/ball. Position the mic port toward the hoop and isolate it from case vibration, wind and water. No mount/enclosure CAD is included yet.

## Bring-up checklist

1. Print the PCB at 1:1 or plot the footprint positions and compare with the exact modules, including USB clearance, antenna and camera extension. Verify the camera's 3V/GND header positions against the vendor guide.
2. Inspect bare PCB for opens/shorts. With no modules fitted, check continuity between power and ground and between each named net in the pin map. Ensure 5V and 3V3 are not shorted.
3. Populate connectors, passives and MCU only; verify 3.3V and correct switch behavior. Start with current-limited or protected USB 5V power.
4. Power off, insert the camera in correct orientation, power on and run the bring-up sketch. Confirm PSRAM size, camera enumeration, frame capture, and stable rail/temperature. Start at QVGA then VGA. Actual acquisition/processing FPS is empirical.
5. Power off, connect the microphone by verified signal names; confirm 16 kHz stereo slot reception with left channel selected. Compare video-only and combined capture FPS and audio peaks.
6. Record sample misses, swishes, rim hits and bank shots at intended installation geometry. Determine if 120° is too wide for ball pixel size and confirm focus. Never treat sound alone as a make/miss decision.
7. Verify power consumption, runtime and enclosure safety before installation. Calibrate the fixed camera ROI and evaluate shot-by-shot precision/recall with uncertain events retained.

## Verification and regeneration

Open `ShotTracker.kicad_pro` in KiCad 10. The .sch/.pcb and project-local symbols are the editable deliverables. `generate.py` is the deterministic geometry/pin-map source (uses KiCad's system Python pcbnew + numpy on a Linux KiCad installation). It recreates the board before zone fill; do not run it on top of hand edits. Run:

```sh
/usr/bin/python3 generate.py
kicad-cli sch erc ShotTracker.kicad_sch -o erc.txt
kicad-cli pcb drc --refill-zones --save-board --schematic-parity ShotTracker.kicad_pcb -o drc.txt
```

The committed board was checked with zero ERC errors/warnings; zero DRC violations, unconnected pads, and footprint parity errors. This is a CAD consistency check, not an electrical validation. The symbols model the carrier's passive connector interfaces, not the internal circuits of the purchased modules. Preview the Gerbers and drill files and review the board before ordering. No production order is authorized or placed.

## Hardware references

- [Espressif ESP32-S3-DevKitC-1 v1.1 pinout and power options](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)
- [Espressif mechanical drawing](https://dl.espressif.com/dl/schematics/PCB_ESP32-S3-DevKitC-1_V1.1_20220429.pdf)
- [Adafruit 5839 wide-angle camera](https://www.adafruit.com/product/5839)
- [Adafruit camera pinouts](https://learn.adafruit.com/adafruit-ov5640-camera-breakout/pinouts) and [header assembly](https://learn.adafruit.com/adafruit-ov5640-camera-breakout/assembly)
- [INMP441 datasheet](https://www.komputer.de/wordpress/wp-content/uploads/2020/01/INMP441.pdf)
- [ESP32 camera driver](https://github.com/espressif/esp32-camera)
