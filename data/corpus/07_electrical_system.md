# HPU-500 Electrical System

## Main Drive Motor

| Parameter | Value |
|---|---|
| Type | Squirrel-cage induction motor |
| Power | 37 kW |
| Voltage | 400 V (EU) / 480 V (US), 3-phase |
| Full-load current (FLC) | 72 A |
| Speed | 1,450 rpm (50 Hz) / 1,750 rpm (60 Hz) |
| Efficiency class | IE3 (IEC 60034-30-1) |
| Frame size | IEC 225M |
| Insulation class | F (rated for 155 °C winding temperature) |
| Protection rating | IP55 |
| Mounting | B3 (foot-mounted, horizontal) |
| Bearing type | 6310-2Z (drive end), 6308-2Z (non-drive end) |
| Bearing lubrication interval | 5,000 hours (re-grease with lithium EP2) |
| Weight | 230 kg |

### Starting Method

Two starting options are available:

- **Star-delta starter (standard).** The motor starts in star (Y)
  configuration at reduced voltage and switches to delta (Δ) after 3 seconds.
  Peak starting current: approximately 2.5 × FLC (180 A).
- **Soft starter (option P/N SS-37K).** Voltage ramp over 8 seconds. Peak
  starting current: approximately 3 × FLC (216 A). Recommended for
  installations with limited supply capacity or frequent starts.

### Motor Protection

The motor is protected by a thermal overload relay set at 1.05 × FLC
(75.6 A). The relay trip class is Class 10. On overload trip, the PLC
generates fault code E-301. The relay must cool and be manually reset before
the motor can be restarted.

An additional thermistor (PTC) embedded in the motor winding provides
backup thermal protection via a thermistor relay. If the winding temperature
reaches the Class F limit (155 °C), the thermistor relay trips and the PLC
generates fault code E-303.

## Programmable Logic Controller (PLC)

| Parameter | Value |
|---|---|
| Manufacturer | Siemens |
| Model | S7-1200, CPU 1214C DC/DC/DC |
| Digital inputs | 14 × 24 V DC |
| Digital outputs | 10 × 24 V DC, 0.5 A |
| Analogue inputs | 2 × 0–10 V (built-in) + AI4 expansion module (4 × 4–20 mA) |
| Analogue outputs | 2 × 0–10 V (via AQ2 expansion module) |
| Communication | PROFINET (2 ports), Modbus TCP (via library) |
| Programme memory | 100 KB |

The PLC runs the main control programme and handles:

- Pressure control loop (PID, 50 ms cycle time)
- Sequence control for Semi-Auto and Fully Auto modes
- Fault monitoring and logging
- Communication with the HMI

The PLC programme is protected with a Level 3 password. Contact HydroFlow
service for programme access credentials.

## Human-Machine Interface (HMI)

| Parameter | Value |
|---|---|
| Model | Siemens KTP700 Basic |
| Display | 7-inch TFT, 800 × 480 pixels |
| Touch | Resistive, 4-wire |
| Protection rating | IP65 (front face) |
| Communication | PROFINET to PLC |

The HMI software is structured into the following screens:

1. **Home** — system status overview, pressure, temperature, mode
2. **Operation** — pressure set-point, mode selection, cycle control
3. **Alarms** — active fault codes and alarm history
4. **Maintenance** — service counters, filter indicators, calibration
5. **Diagnostics** — I/O status, analogue values, PLC run-time data
6. **Settings** — language, units, password-protected parameter access

## Sensors and Instrumentation

### Pressure Transducer

| Parameter | Value |
|---|---|
| Range | 0–600 bar |
| Output | 4–20 mA (4 mA = 0 bar, 20 mA = 600 bar) |
| Accuracy | ± 0.5 % of full scale (± 3 bar) |
| Connection | G¼ male, flush diaphragm |
| Part number | PT-600-420 |

### Temperature Sensor

| Parameter | Value |
|---|---|
| Type | PT100 (3-wire, Class A) |
| Range | −50 °C to 150 °C |
| Accuracy | ± 0.15 °C + 0.002 × |T| (Class A per IEC 60751) |
| Location | Return line, upstream of cooler |
| Part number | TS-PT100-3W |

### Oil Level Sensor

| Parameter | Value |
|---|---|
| Type | Capacitive, with two switch points |
| Switch points | Low level (alarm) and high level (OK) |
| Output | Two PNP NO contacts, 24 V DC |
| Part number | LS-CAP-250 |

## Safety Circuits

The safety system is designed to Performance Level d (PLd) per ISO 13849-1,
Category 3 architecture (dual-channel with monitoring).

Key safety functions:

- **Emergency stop:** Dual-channel, monitored by a Pilz PNOZ safety relay.
  De-energises the motor contactor and opens the safety dump valve.
- **Guard interlock monitoring:** Safety switches on access doors feed into
  the safety relay. Opening any guard in Fully Automatic mode stops the
  system.
- **Pressure monitoring:** An independent mechanical pressure switch
  (set at 530 bar) provides backup over-pressure protection separate from the
  PLC-monitored transducer.

## Enclosure

| Parameter | Value |
|---|---|
| Material | Painted mild steel (standard), 316 stainless steel (marine option) |
| Protection rating | IP65 |
| Cable entry | M25 cable glands, bottom entry |
| Internal lighting | LED strip, door-switched |
| Cooling | Filtered fan with thermostat (starts at 40 °C cabinet air) |
