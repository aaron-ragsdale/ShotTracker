# ShotTracker

OpenSportSense's backboard-mounted basketball shot tracker. This repository contains designs and firmware for a camera and microphone mounted at the **top center edge of the backboard**, angled downward toward the rim.

## Rev A prototype

- [KiCad project](hardware/rev-a/ShotTracker.kicad_pro) (open the project from a local clone/download)
- [Hardware build guide](hardware/rev-a/README.md)
- [BOM](hardware/rev-a/BOM.csv) and [pin map](hardware/rev-a/pinmap.csv)
- [Schematic PDF](hardware/rev-a/preview/schematic.pdf) · [Board top](hardware/rev-a/preview/board-top.svg) · [Board bottom](hardware/rev-a/preview/board-bottom.svg)
- [Prototype Gerber and drill ZIP](hardware/rev-a/ShotTracker-rev-a-gerbers.zip)
- [KiCad ERC](hardware/rev-a/erc.txt) and [DRC / schematic parity](hardware/rev-a/drc.txt) reports
- [Camera + microphone bring-up firmware](firmware/bringup/README.md)

The board is a two-layer, hand-solderable carrier for an ESP32-S3-DevKitC-1 with 8 MB PSRAM, an Adafruit 5839 5 MP OV5640 120-degree low-distortion camera breakout, and a wired I2S digital microphone. This selects a documented, interchangeable camera interface rather than guessing the pinout of an inexpensive bare ribbon camera.

**Status:** KiCad design checks pass; not yet physically assembled, firmware compiled/flashed, or validated for shot classification. Verify fit, power, and camera orientation against actual components before fabrication. No hardware orders have been placed.

## Planned software

1. Collect camera frames with timestamps and acoustic-event features locally.
2. Calibrate the rim and surrounding approach zones with a live view.
3. Benchmark capture FPS, exposure, audio latency and classification accuracy. Test video-only vs. audio-assisted classification.
4. Release only make/miss/uncertain shot events via a local web interface and BLE, without cloud dependency. Raw video/audio recording should be opt-in only.

An above-backboard camera may miss airballs or attempts outside its field of view. Sound alone cannot reliably identify a make; it provides supporting evidence.
