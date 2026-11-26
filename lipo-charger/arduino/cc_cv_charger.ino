// ============================================================
//  Single-Cell LiPo CC-CV Charger
//  Target cell : 4.2 V max, 3.0 V cut-off, 1000 mAh (1C = 1 A)
//  Board       : Arduino Uno / Nano
//  Author      : Yuvanesh
// ============================================================

// ── Pin definitions ─────────────────────────────────────────
const int PIN_VBATT   = A0;   // Battery voltage sense (after divider)
const int PIN_IBATT   = A1;   // Current sense (via shunt + op-amp)
const int PIN_PWM_OUT = 9;    // PWM → gate driver / DC-DC converter

// ── Charger constants ────────────────────────────────────────
const float V_MAX      = 4.20;   // CV target voltage (V)
const float V_CUTOFF   = 3.00;   // Under-voltage protection (V)
const float I_CHARGE   = 1.00;   // CC setpoint (A)  — 1C
const float I_TERM     = 0.05;   // Termination current (A) — 0.05C
const float R_SHUNT    = 0.10;   // Shunt resistor value (Ω)

// ── Voltage divider ratio (R1=100k, R2=47k → 5 V ADC safe) ──
const float V_DIV_RATIO = (100.0 + 47.0) / 47.0;   // ≈ 3.128
const float ADC_REF     = 5.0;
const float ADC_RES     = 1023.0;

// ── PID gains (tune for your hardware) ───────────────────────
float Kp = 20.0, Ki = 5.0, Kd = 0.5;

// ── State machine ─────────────────────────────────────────────
enum ChargerState { CC, CV, DONE, FAULT };
ChargerState state = CC;

// ── PID internals ────────────────────────────────────────────
float integral = 0, prevError = 0;
unsigned long lastMillis = 0;

// ============================================================
void setup() {
  Serial.begin(115200);
  pinMode(PIN_PWM_OUT, OUTPUT);
  analogWrite(PIN_PWM_OUT, 0);   // Start with PWM off
  Serial.println("LiPo CC-CV Charger started");
  Serial.println("Time(ms),Vbatt(V),Ibatt(A),State,PWM");
}

// ============================================================
void loop() {
  unsigned long now = millis();
  float dt = (now - lastMillis) / 1000.0;
  if (dt < 0.1) return;         // 10 Hz control loop
  lastMillis = now;

  // ── Read sensors ─────────────────────────────────────────
  float vRaw  = analogRead(PIN_VBATT) * (ADC_REF / ADC_RES);
  float vBatt = vRaw * V_DIV_RATIO;

  float iRaw  = analogRead(PIN_IBATT) * (ADC_REF / ADC_RES);
  float iBatt = iRaw / R_SHUNT;

  // ── Safety check ─────────────────────────────────────────
  if (vBatt > 4.25 || vBatt < V_CUTOFF) {
    state = FAULT;
  }

  // ── State machine ─────────────────────────────────────────
  int pwmOut = 0;

  switch (state) {
    case CC:
      if (vBatt >= V_MAX) { state = CV; integral = 0; break; }
      pwmOut = pidControl(I_CHARGE, iBatt, dt);
      break;

    case CV:
      if (iBatt <= I_TERM) { state = DONE; break; }
      pwmOut = pidControl(V_MAX, vBatt, dt);
      break;

    case DONE:
      pwmOut = 0;
      break;

    case FAULT:
      pwmOut = 0;
      Serial.println("!! FAULT: voltage out of safe range");
      break;
  }

  pwmOut = constrain(pwmOut, 0, 255);
  analogWrite(PIN_PWM_OUT, pwmOut);

  // ── Serial log (CSV) ──────────────────────────────────────
  Serial.print(now);       Serial.print(",");
  Serial.print(vBatt, 3);  Serial.print(",");
  Serial.print(iBatt, 3);  Serial.print(",");
  Serial.print(stateName(state)); Serial.print(",");
  Serial.println(pwmOut);
}

// ── PID controller ────────────────────────────────────────────
int pidControl(float setpoint, float measured, float dt) {
  float error = setpoint - measured;
  integral   += error * dt;
  integral    = constrain(integral, -50, 50);   // anti-windup
  float deriv = (error - prevError) / dt;
  prevError   = error;
  float output = Kp * error + Ki * integral + Kd * deriv;
  return (int)output;
}

// ── Helper: state name string ─────────────────────────────────
const char* stateName(ChargerState s) {
  switch (s) {
    case CC:    return "CC";
    case CV:    return "CV";
    case DONE:  return "DONE";
    case FAULT: return "FAULT";
    default:    return "?";
  }
}
