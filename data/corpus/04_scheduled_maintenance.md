# HPU-500 Scheduled Maintenance

## Maintenance Philosophy

All maintenance must be performed by qualified hydraulic technicians. Before
beginning any maintenance task that requires access to hydraulic components
or the electrical cabinet, complete the Lockout/Tagout (LOTO) procedure
described in the Safety chapter. Daily visual checks may be performed while
the unit is running, from outside the guarded area.

## Daily Checks (operator, unit running)

Perform these checks at the start of each shift:

1. **Oil level.** Verify the oil level is between the MIN and MAX marks on
   the reservoir sight glass. The sight glass is located on the front of the
   reservoir, 200 mm above the base.
2. **Leak inspection.** Walk around the unit and visually check for oil on the
   floor, drips at hose fittings, and wet patches on cylinder rods.
3. **Pressure gauge.** Compare the analogue pressure gauge reading on the
   manifold with the HMI display value. A discrepancy greater than 10 bar
   indicates a faulty gauge or transducer — log a maintenance request.
4. **Temperature.** Check the HMI oil temperature reading. It should be
   within 35–55 °C during normal operation. If above 55 °C, check the cooler
   fan is running.
5. **Noise and vibration.** Listen for unusual sounds (knocking, whining,
   cavitation). If abnormal, shut down and investigate.

## Weekly Checks (technician, unit stopped and isolated)

1. **Hose connections.** Inspect all hose assemblies for chafing, bulging,
   cracking, or weeping at ferrules. Replace any hose showing damage.
2. **Accumulator pre-charge.** Check the nitrogen pre-charge pressure using a
   charging kit. The correct pre-charge is 35 bar (± 2 bar). If below 33 bar,
   recharge. If pre-charge drops repeatedly, suspect a bladder leak — see
   Troubleshooting, fault code E-202.
3. **Air filter.** Clean the air filter on the reservoir breather cap. Remove
   the cap, wash the filter element in clean solvent, dry with compressed
   air, and refit. Replace the element if it is torn or cannot be cleaned.
4. **Guard interlocks.** Test each safety guard switch by opening the guard
   with the system in Fully Automatic mode — the system must stop
   immediately. Log any failure.

## Monthly Checks (technician, unit stopped and isolated)

1. **Oil sample.** Draw a sample from the sampling port (located on the
   return line, downstream of the filter) into a clean bottle. Send to an
   accredited laboratory for particle count (ISO 4406), water content (Karl
   Fischer), and viscosity. Compare results against the baseline recorded at
   commissioning.
2. **Coupling alignment.** Check the alignment between the motor shaft and
   pump shaft using a dial indicator or laser alignment tool. Maximum
   permissible misalignment: 0.05 mm radial, 0.10 mm axial. Re-align if out
   of tolerance.
3. **Seal inspection.** Inspect shaft seals on the pump and motor for
   weeping. A light film of oil is acceptable; dripping is not. Replace seals
   that drip.

## Quarterly Checks (technician, unit stopped and isolated)

1. **Return-line filter element.** Replace the return-line filter element
   (part number HF-2240). Reset the filter service indicator on the HMI after
   replacement. Do not clean and re-use the element — it is not washable.
2. **Pressure transducer calibration.** Calibrate the system pressure
   transducer against a certified reference gauge (Class 0.25 or better).
   Acceptable error: ± 0.5 % of reading. Adjust the zero and span via the
   HMI calibration menu if required.
3. **Electrical connections.** Re-torque all power terminal connections in the
   control cabinet to the values marked on the terminal covers. Check for
   signs of overheating (discolouration, melted insulation).

## Annual Service (technician, unit stopped and isolated)

The annual service is a comprehensive overhaul. Allow a full working day.

1. **Full oil change.** Drain the reservoir completely via the drain valve.
   Flush the reservoir interior with clean oil. Refill with 250 litres of
   fresh ISO VG 46 hydraulic oil (approved brands: Mobil DTE 25, Shell Tellus
   S2 V 46, or equivalent meeting DIN 51524-2 HLP). Record the oil batch
   number in the maintenance log.
2. **Suction strainer.** Remove and replace the suction strainer (part number
   SS-1050). Inspect the old strainer for metal particles — if present, this
   indicates internal pump wear and a pump inspection is required.
3. **Pump wear-ring inspection.** Remove the pump front cover and measure the
   wear-ring clearance with a feeler gauge. Maximum clearance: 0.15 mm. If
   exceeded, replace the wear ring (part number WR-A10V-45).
4. **Accumulator bladder.** Inspect the accumulator bladder by fully
   discharging the accumulator and removing the gas-side end cap. Look for
   cracking, swelling, or permanent deformation. Replace the bladder if any
   defect is found (part number BL-20L-N2).
5. **Safety valve test.** Test the pressure relief valve by slowly increasing
   system pressure while monitoring with a calibrated gauge. The valve must
   open at 520 bar ± 10 bar. Adjust or replace if outside this range.
6. **Electrical inspection.** Perform an insulation resistance test on the
   motor windings (minimum 10 MΩ at 500 V DC). Check earth continuity.
   Inspect all contactors for pitting and replace if contact surface erosion
   exceeds 50 %.

Record all readings and part numbers on the Annual Service Record (form
AS-HPU500-01). Attach the oil analysis report.
