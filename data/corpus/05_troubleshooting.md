# HPU-500 Troubleshooting Guide

## Fault Code Reference

The HPU-500 PLC monitors system parameters continuously and generates fault
codes when values fall outside acceptable limits. Fault codes are displayed
on the HMI and logged with a timestamp to the event buffer (last 500 events).

Codes prefixed **E-** are error codes that stop the system. Codes prefixed
**W-** are warnings that allow continued operation but require attention.

### Error Codes

#### E-101 — Over-Pressure

**Trigger:** System pressure has exceeded 520 bar.

**Possible causes:**
- Pressure relief valve stuck or incorrectly set
- Proportional pressure valve sticking in closed position
- Blockage downstream of the pump (closed manual valve, crushed hose)

**Required action:**
1. Check the relief valve setting. It must be set to 520 bar (20 bar above
   the maximum operating pressure of 500 bar). Adjust using the locknut and
   adjusting screw on the valve body.
2. Inspect the proportional valve (Moog D633 series) for contamination or
   spool sticking. Clean or replace the valve.
3. Verify all manual isolation valves in the circuit are open.

#### E-102 — Low Oil Level

**Trigger:** Capacitive oil level sensor detects level below the low-level
switch point.

**Possible causes:**
- External leak at a hose, fitting, or cylinder seal
- Cylinder rod seal failure causing oil to accumulate inside the cylinder
  barrel
- Reservoir drain valve not fully closed

**Required action:**
1. Check the sight glass to confirm low level visually.
2. Inspect the entire circuit for external leaks — pay special attention to
   hose ferrule connections and cylinder rod seals.
3. Check the drain valve is fully closed.
4. Top up with the correct oil (ISO VG 46) to the MAX mark before restarting.

#### E-103 — Over-Temperature

**Trigger:** Oil temperature measured by the PT100 sensor has exceeded 65 °C.

**Possible causes:**
- Oil cooler fan not running (fan motor failure, blown fuse, disconnected
  wiring)
- Oil cooler blocked with debris (dust, fibres, leaves)
- Ambient temperature above the rated limit for the model variant
- Oil viscosity incorrect (wrong oil grade)
- Continuous operation at maximum pressure with undersized cooler (check
  application sizing)

**Required action:**
1. Check the cooler fan is running. If not, check the fan motor fuse (F3 in
   the control cabinet) and wiring.
2. Inspect the oil cooler core for blockage. Clean with compressed air from
   the motor side outward.
3. Verify the ambient temperature is within the rated range for the installed
   model variant (50 °C for Standard, 70 °C for High-temperature).
4. Confirm the oil grade matches the specification (ISO VG 46).

#### E-104 — Pump Failure

**Trigger:** Motor is running but system pressure does not rise above 20 bar
within 30 seconds of starting.

**Possible causes:**
- Coupling between motor and pump has sheared
- Pump shaft key has sheared
- Suction strainer completely blocked (no oil reaching pump inlet)
- Pump internal failure (broken piston, scored barrel)

**Required action:**
1. Stop the motor. Check the coupling between the motor and pump — a broken
   coupling is usually visible and audible (motor runs freely with no load
   noise from the pump).
2. If the coupling is intact, remove it and inspect the pump shaft key.
3. Check the suction strainer for blockage.
4. If none of the above, the pump may have failed internally. Contact
   HydroFlow service for pump inspection or exchange.

#### E-201 — Filter Bypass

**Trigger:** Differential pressure across the return-line filter has exceeded
3.5 bar, indicating the filter element is saturated.

**Required action:**
Replace the return-line filter element (part number HF-2240) immediately.
A bypassing filter provides no filtration, and contaminants are circulating
freely through the system. After replacement, reset the filter indicator on
the HMI and take an oil sample to assess contamination level.

#### E-202 — Accumulator Fault

**Trigger:** Accumulator pre-charge pressure has fallen below 30 bar
(monitored indirectly via system pressure behaviour during unloading).

**Possible causes:**
- Slow nitrogen leak through the gas valve
- Bladder rupture — oil on the gas side

**Required action:**
1. Isolate the accumulator from the hydraulic circuit using the manual
   isolation valve.
2. Discharge any residual hydraulic pressure from the accumulator via the
   bleed valve.
3. Check the nitrogen pre-charge with a charging kit. Correct pre-charge is
   35 bar.
4. If the pre-charge cannot be held, or if oil is found on the gas side when
   the gas valve is cracked open, the bladder has ruptured. Replace the
   bladder (part number BL-20L-N2).

#### E-301 — Motor Overload

**Trigger:** Thermal overload relay has tripped. Motor current exceeded the
overload setting (set at 1.05 × full-load current, i.e. 75.6 A) for the
relay's trip class time.

**Possible causes:**
- Motor bearing failure (increased mechanical drag)
- Pump cavitation (high inlet vacuum due to blocked strainer or oil too cold)
- Oil viscosity too high (wrong grade or very cold start-up)
- Electrical fault (single-phasing due to a blown fuse or loose connection)

**Required action:**
1. Allow the overload relay to cool and reset.
2. Check motor current draw on all three phases using a clamp meter. Compare
   with the nameplate FLC of 72 A.
3. Inspect motor bearings for roughness or noise.
4. Check the suction strainer and oil temperature.
5. Verify oil grade is ISO VG 46.

#### E-302 — Phase Failure

**Trigger:** Phase-monitoring relay has detected a missing phase, phase
reversal, or voltage asymmetry greater than 5 %.

**Required action:**
1. Check the incoming three-phase supply at the main isolator terminals.
2. Inspect the main contactor contacts for pitting or welding.
3. Check all fuses in the incoming supply.
4. Verify correct phase rotation after any supply work.

### Warning Codes

#### W-101 — Oil Aging Warning

**Trigger:** The PLC calculates an estimated oil condition index based on
operating hours since last oil change and cumulative thermal stress. This
warning activates when the index exceeds the threshold.

**Required action:**
Take an oil sample and send for laboratory analysis (particle count, water
content, viscosity, acid number). If results confirm degradation, schedule an
oil change. If results are acceptable, reset the oil age counter on the HMI
(Maintenance > Oil Management > Reset Counter).

#### W-102 — Maintenance Due

**Trigger:** Operating hours have reached a configurable maintenance interval
(default: 2,000 hours). The interval is set in the HMI under Maintenance >
Schedule > Interval.

**Required action:**
Perform the maintenance tasks appropriate for the interval. Consult the
Scheduled Maintenance chapter for the correct task list. After completing
maintenance, reset the counter on the HMI.

## General Diagnostic Tips

- **No pressure, motor not starting:** Check the emergency stop is released
  (twist to release). Check the main isolator is ON. Check all three phase
  fuses.
- **Slow cylinder movement:** Usually caused by internal leakage past worn
  cylinder seals or a partially blocked flow-control valve. Check the flow
  rate at the cylinder port with a flow meter.
- **Noisy pump (whining or cavitation):** Check oil level (must be above
  MIN), check suction strainer for blockage, check oil temperature (cold oil
  is more viscous and harder to draw through the strainer).
- **Intermittent pressure drops:** Often caused by a sticking proportional
  valve or a relief valve that opens prematurely due to a weak spring.
