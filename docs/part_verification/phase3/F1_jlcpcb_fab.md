# F1: JLCPCB fabrication data for the Rev A stackup and rules

Read in the browser on **2026-12-06** from JLCPCB's own pages:
- [6-layer PCB](https://jlcpcb.com/6-layer-pcb)
- [PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)
- [Controlled-impedance stackups](https://jlcpcb.com/impedance)
- [Impedance calculator](https://jlcpcb.com/pcb-impedance-calculator)

Values are copied as published. Anything derived is marked *(derived)*.

## 1. Chosen build: JLC061621-3313

Six layers, 1.6 mm nominal; **finished 1.56 mm ±10 %** per the calculator. 2 oz outer copper, 1 oz
inner copper. On the impedance-stackup page, with 6-layer, 1.6 mm, outer 2 oz and inner 1 oz
selected, this is the third listed build. The calculator puts it first, as "lowest cost and quickest
turn-around".

| Layer | Material | Thickness (mm) | Dk (JLCPCB) |
|---|---|---|---|
| L1 (top) | Copper, 2 oz finished | 0.070 | |
| | Prepreg 3313 × 1 (RC 57 %, 4.2 mil) | 0.092 | 4.1 |
| L2 | Copper, 1 oz | 0.030 | |
| | Core 0.45 mm, 1/1 oz, without copper | 0.450 | 4.6 |
| L3 | Copper, 1 oz | 0.030 | |
| | Prepreg 2116 × 2 (RC 54 %, 4.9 mil each) | 0.109 + 0.109 = 0.218 | 4.16 |
| L4 | Copper, 1 oz | 0.030 | |
| | Core 0.45 mm, 1/1 oz, without copper | 0.450 | 4.6 |
| L5 | Copper, 1 oz | 0.030 | |
| | Prepreg 3313 × 1 | 0.092 | 4.1 |
| L6 (bottom) | Copper, 2 oz finished | 0.070 | |

- Sum of the listed layers: 1.562 mm *(derived)*.
- Solder mask: Dk 3.8, ≥ 10 µm. Calculator coating above substrate 1.2 mil, above trace 0.6 mil.

Other 2 oz outer / 1 oz inner builds listed, for comparison:
- JLC061621-7628: L1–L2 prepreg 7628 0.203 mm.
- JLC061621-3313A, -7628A, -1080: special builds.

With 0.5 oz inner copper there are only two 2 oz outer builds: JLC06162H-3313 and -7628.

## 2. Impedance (JLCPCB calculator, 2026-12-06)

- Inputs: rigid, 6 layers, 1.6 mm, inner 1 oz, outer 2 oz.
- Requested: 100 Ω, "Differential Pair (Non coplanar)", signal layer L3, top reference L2, bottom
  reference L4, trace spacing 8 mil.
- Result: **trace width 5.69 mil (0.1445 mm), spacing 8.00 mil (0.2032 mm)** on JLC061621-3313.
- Impedance tolerance: ±10 % standard (capabilities page; ±5 % on special request).

## 3. Capabilities used for the design rules (multilayer)

| Item | Value |
|---|---|
| Min track / space, 1 oz | 0.09 / 0.09 mm (3.5 mil) |
| Min track / space, 2 oz (multilayer) | **0.15 / 0.15 mm (6 mil)** |
| Track width tolerance | ±20 % |
| Drill range | 0.15–6.3 mm; tolerance +0.13 / −0.08 mm |
| Average hole plating | **18 µm** |
| Min via hole / diameter | 0.15 / 0.25 mm. Via diameter ≥ hole + 0.1 mm (0.15 preferred); preferred minimum hole 0.2 mm. Extra cost for 0.1/0.15 mm holes, or 0.2/0.25 mm holes with diameter < 0.45 mm |
| Via hole-to-hole / pad hole-to-hole | 0.2 / 0.45 mm |
| PTH annular ring, multilayer | 1 oz: 0.20 mm recommended (0.15 min); **2 oz: ≥ 0.254 mm** |
| Inner layer: via hole to copper / PTH hole to copper | 0.2 / 0.3 mm |
| Pad to track (1 oz) | 0.1 mm |
| SMD pad to pad (different nets) | 0.15 mm |
| Via hole to track / PTH to track / NPTH to track | 0.2 / 0.28 (0.35 recommended) / 0.2 mm |
| Solder mask | 1:1 opening (LDI since June 2025). ≥ 0.09 mm from openings to traces. **Bridge needs 2 oz pad spacing ≥ 0.20 mm** |
| Via-in-pad | Epoxy filled and capped; **default for 6+ layers**; via diameter 0.15–0.55 mm; free on 6-layer |
| Legend | Line ≥ 0.15 mm; text height ≥ 1.0 mm; pad to silkscreen ≥ 0.15 mm |
| Copper to routed edge | ≥ 0.2 mm |
| Surface finish, 6+ layers | ENIG (HASL not offered) |
| Tg | 135–140 or 155 |

## 4. Not verified here

- **PCBWay** was not evaluated in this pass. MFG-1 allows either fab; JLCPCB publishes a build
  that meets every requirement. PCBWay quotes custom stackups on request.
- **Impedance:** the calculator is JLCPCB's own field solver. I cross-check it with a closed-form
  stripline estimate in C-010. The final width is confirmed on the fab's engineering
  questionnaire at order time.
