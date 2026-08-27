# HPU-500 Operating Procedures

## Control Panel

The HPU-500 is controlled through a 7-inch HMI touchscreen (Siemens KTP700
Basic) mounted on the front of the control cabinet. The HMI displays:

- System pressure (real-time, bar)
- Oil temperature (real-time, °C)
- Oil level status (OK / Low)
- Active fault codes
- Operating hours counter
- Selected operating mode

Physical controls on the panel door:

- **Main isolator** (rotary, lockable in OFF position)
- **Emergency stop** (red mushroom-head push button, twist to release)
- **Motor start** (green illuminated push button)
- **Motor stop** (black push button)
- **Pressure adjustment** (via HMI only in Manual and Semi-Auto modes)

## Operating Modes

The HPU-500 supports three operating modes, selectable via the HMI:

### Manual Mode

The operator controls pressure set point and motor start/stop directly.
Pressure is adjusted through the HMI in 5-bar increments from 50 bar to
500 bar. All safety interlocks remain active. Manual mode is intended for
commissioning, maintenance testing, and diagnostic work.

### Semi-Automatic Mode

The system follows a pre-programmed pressure profile but requires the
operator to initiate each cycle. The operator presses the cycle-start button
on the HMI, the system executes the programmed sequence, and returns to
standby. Up to 16 pressure/time steps can be programmed per cycle.

### Fully Automatic Mode

The system runs continuously, cycling through the programmed sequence without
operator intervention. An external start signal (24 V DC input on terminal
X1:3) initiates operation; an external stop signal (terminal X1:4) or any
fault condition halts the cycle. Fully Automatic mode requires all safety
guards to be closed (monitored via safety relay input on terminal X2:1).

## Startup Procedure

Follow this sequence every time the unit is started:

1. **Pre-start checks.** Verify oil level is between the MIN and MAX marks on
   the sight glass. Check that no fault codes are displayed on the HMI.
   Confirm all guards are in place.
2. **Start the motor.** Press the green start button. The motor will start in
   star configuration and switch to delta after 3 seconds (applies to
   units with star-delta starter; soft-start variants ramp over 8 seconds).
3. **Low-pressure warm-up.** The system automatically runs at 50 bar for
   10 minutes to bring the oil to operating temperature. The HMI displays a
   countdown. Do not skip this step — running cold oil at high pressure
   accelerates pump wear.
4. **Ramp to operating pressure.** After warm-up, the system ramps to the
   selected operating pressure over approximately 30 seconds.
5. **Verify.** Confirm actual pressure matches the set point on the HMI.
   Check oil temperature is rising steadily (normal operating range:
   35 °C to 55 °C).

## Shutdown Procedure

1. **Unload.** Switch to Manual mode and reduce pressure set point to 50 bar.
2. **Cool-down.** Run at 50 bar for a minimum of 5 minutes to allow oil
   temperature to stabilise.
3. **Stop motor.** Press the black stop button. The motor coasts to a stop;
   the unloading valve opens automatically to relieve residual pressure.
4. **Isolate (if required for maintenance).** Turn the main isolator to OFF
   and apply a lockout device.

## Emergency Stop

Pressing the red emergency-stop mushroom button immediately:

- De-energises the motor contactor (motor stops)
- Opens the safety dump valve, venting accumulator pressure to the reservoir
  through the accumulator safety block
- Activates the fault beacon (flashing red)
- Logs event code E-999 with timestamp on the HMI

The emergency stop is a Category 1 stop per ISO 13850. Residual pressure
bleeds to below 5 bar within 8 seconds. After an emergency stop, the cause
must be investigated and resolved before the mushroom button is twisted to
release and the system is restarted.

## Normal Operating Parameters

| Parameter | Acceptable range |
|---|---|
| System pressure | 50–500 bar (per set point) |
| Oil temperature | 35–55 °C (normal), max 65 °C (alarm) |
| Oil level | Between MIN and MAX on sight glass |
| Motor current | ≤ 72 A (full load current) |
| Noise | ≤ 72 dB(A) at 1 m |
| Vibration (pump housing) | ≤ 4.5 mm/s RMS |
