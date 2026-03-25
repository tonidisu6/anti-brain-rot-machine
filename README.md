# 🧠 Anti Brain Rot Machine

> A hardware alarm that detects when you're too close to your screen and forces you to lock in.

Built at **IC FemHack** (March 2026) in 24 hours with my team Cutie Bytes (Toni Disu, Sophia Hussain, Tanvi Bhatla).

## How it works
An Arduino reads PIR + ultrasonic sensors. When you lean too close, it sends `CLOSE` over serial to a Python script, which plays an alarm and launches a full-screen pink kawaii popup.

## Stack
- Arduino (C++) — sensor reading + serial comms
- Python — `pygame`, `tkinter`, `PIL`, `threading`

## Files
- `Arduino_Light_up.ino` — Arduino firmware
- `alarm.py` — Python controller
