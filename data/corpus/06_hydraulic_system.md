# HPU-500 Hydraulic System

## System Schematic

The hydraulic circuit follows a conventional load-sensing architecture:

1. Fixed-displacement pump draws oil from the reservoir through a suction
   strainer.
2. High-pressure oil is distributed through a manifold block to the
   application ports.
3. A proportional pressure valve on the manifold controls system pressure.
4. A pressure relief valve provides over-pressure protection.
5. Return oil passes through a return-line filter back to the reservoir.
6. An oil cooler on the return line maintains operating temperature.
7. A bladder-type accumulator provides energy storage and pulsation damping.

## Pump

| Parameter | Value |
|---|---|
| Manufacturer and model | Rexroth A10VSO |
| Type | Axial piston, swashplate |
| Displacement | 45 cc/rev |
| Maximum continuous pressure | 280 bar |
| Maximum intermittent pressure | 500 bar (< 5 s duration per cycle) |
| Drive speed | 1,450 rpm (50 Hz) / 1,750 rpm (60 Hz) |
| Direction of rotation | Clockwise viewed from shaft end |

The pump is driven via a flexible jaw coupling (P/N CJ-42-98) from the
electric motor. The coupling compensates for minor misalignment but is not a
substitute for proper shaft alignment — see Scheduled Maintenance, monthly
checks.

## Hydraulic Oil

The HPU-500 requires a mineral-based hydraulic oil conforming to DIN 51524-2
(HLP type).

| Parameter | Specification |
|---|---|
| ISO viscosity grade | VG 46 |
| Viscosity at 40 °C | 41.4–50.6 mm²/s |
| Viscosity index | ≥ 95 |
| Pour point | ≤ −21 °C |
| Flash point | ≥ 220 °C |
| Water content (max) | 0.1 % (1,000 ppm) |
| Approved oils | Mobil DTE 25, Shell Tellus S2 V 46 |

**Oil volume:** The total system volume (reservoir plus circuit) is
approximately 280 litres. The reservoir alone holds 250 litres; the remaining
30 litres is contained in the hoses, manifold, cylinders, and cooler.

**Oil change interval:** Replace the oil every 4,000 operating hours or
annually, whichever comes first. If oil analysis indicates degradation before
the interval, change early. Record the oil brand, batch number, and operating
hours at each change.

**Mixing oils:** Do not mix different oil brands or grades without written
approval from HydroFlow. Different additive packages can react and form
sludge, blocking filters and damaging seals.

## Filtration

| Position | Type | Rating | Part number |
|---|---|---|---|
| Suction line | Wire-mesh strainer | 25 µm | SS-1050 |
| Return line | Cellulose/glass-fibre element | 10 µm (β₁₀ ≥ 200) | HF-2240 |
| Off-line (optional) | Cartridge filter | 3 µm | OF-0300 |

**Target oil cleanliness:** ISO 4406:1999 code 18/16/13. Cleaner oil extends
component life — for every step improvement in cleanliness, bearing life
approximately doubles.

The return-line filter has a bypass valve that opens at 3.5 bar differential
pressure. When bypass occurs, the PLC generates fault code E-201. Do not
operate with a bypassing filter — contaminants will circulate and accelerate
wear.

## Oil Cooler

| Parameter | Value |
|---|---|
| Type | Air-blast, aluminium-fin heat exchanger |
| Cooling capacity | 25 kW (at 40 °C ambient, 55 °C oil) |
| Fan motor | 2.2 kW, 400 V, single-phase |
| Fan diameter | 500 mm |
| Thermostat set point | Fan starts at 45 °C oil temperature, stops at 40 °C |

Clean the cooler core regularly — blocked fins reduce cooling capacity and
lead to over-temperature faults (E-103). In dusty environments, clean
weekly rather than monthly.

## Accumulator

| Parameter | Value |
|---|---|
| Type | Bladder, top-repairable |
| Volume | 20 litres |
| Maximum working pressure | 500 bar |
| Pre-charge gas | Nitrogen (N₂) — never use air or oxygen |
| Pre-charge pressure | 35 bar (± 2 bar) |
| Bladder material | NBR (standard), FKM (high-temperature variant) |
| Bladder part number | BL-20L-N2 |

The accumulator serves two purposes:

1. **Energy storage.** Provides supplementary flow during peak demand,
   reducing the required pump size.
2. **Pulsation damping.** Smooths pressure ripple from the pump, protecting
   downstream components and reducing noise.

**Safety warning:** The accumulator stores significant energy under pressure.
At maximum working pressure (500 bar), the stored energy is approximately
50 kJ. Always discharge the accumulator fully before any maintenance. See the
Safety chapter for the accumulator isolation procedure.

## Pressure Relief Valve

The main pressure relief valve is a direct-acting poppet type set at 520 bar
(20 bar above the maximum operating pressure). It is the last line of
defence against over-pressure and must never be adjusted above this value.
The setting is verified during the annual safety valve test — see Scheduled
Maintenance.

## Proportional Pressure Valve

| Parameter | Value |
|---|---|
| Manufacturer and model | Moog D633 series |
| Type | Direct-drive servo valve |
| Flow rating | 40 L/min at 70 bar drop |
| Control signal | ±10 V analogue from PLC analogue output |
| Response time | < 5 ms (step to 90 %) |

The proportional valve controls system pressure by modulating the pump
unloading path. It receives its command signal from the PLC based on the
operator's set-point or the programmed cycle profile.
