#!/usr/bin/env python3
"""
serial_reader.py — Serial Port Reader untuk AORR Dashboard

Membaca output serial dari ESP32 (via USB atau Wokwi) dan
mem-parse baris JSON yang dimulai dengan @JSON: prefix.

Mendukung 3 mode input:
  1. Serial port (pyserial)  — --port COM3
  2. Stdin pipe              — wokwi-cli ... | python serial_reader.py --stdin
  3. File replay             — --file output.log
"""

import sys
import json
import time
import argparse

JSON_PREFIX = "@JSON:"


def parse_json_line(line):
    """Parse satu baris serial. Return dict jika JSON, None jika bukan."""
    line = line.strip()
    if line.startswith(JSON_PREFIX):
        json_str = line[len(JSON_PREFIX):]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            print(f"[WARN] Invalid JSON: {e} — {json_str}", file=sys.stderr)
            return None
    return None


def read_serial_port(port, baudrate=115200, callback=None):
    """Baca dari serial port (pyserial)."""
    try:
        import serial
    except ImportError:
        print("[ERROR] pyserial not installed. Run: pip install pyserial", file=sys.stderr)
        sys.exit(1)

    print(f"[Serial] Connecting to {port} @ {baudrate}baud...", file=sys.stderr)
    ser = serial.Serial(port, baudrate, timeout=1)
    print(f"[Serial] Connected!", file=sys.stderr)

    try:
        while True:
            raw = ser.readline()
            if not raw:
                continue
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue

            # Print raw line untuk log
            print(f"[RAW] {line}", file=sys.stderr)

            event = parse_json_line(line)
            if event and callback:
                callback(json.dumps(event))
    except KeyboardInterrupt:
        print("\n[Serial] Stopped.", file=sys.stderr)
    finally:
        ser.close()


def read_stdin(callback=None):
    """Baca dari stdin (pipe mode)."""
    print("[Stdin] Reading from stdin...", file=sys.stderr)
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            event = parse_json_line(line)
            if event and callback:
                callback(json.dumps(event))
    except KeyboardInterrupt:
        print("\n[Stdin] Stopped.", file=sys.stderr)


def read_file(filepath, delay_ms=100, callback=None):
    """Replay dari file log."""
    print(f"[File] Replaying {filepath} (delay={delay_ms}ms)...", file=sys.stderr)
    try:
        with open(filepath, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                event = parse_json_line(line)
                if event and callback:
                    callback(json.dumps(event))
                    time.sleep(delay_ms / 1000.0)
    except FileNotFoundError:
        print(f"[ERROR] File not found: {filepath}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="AORR Serial Reader")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--port", help="Serial port (e.g. COM3, /dev/ttyUSB0)")
    group.add_argument("--stdin", action="store_true", help="Read from stdin (pipe)")
    group.add_argument("--file", help="Replay from log file")

    parser.add_argument("--baudrate", type=int, default=115200)
    parser.add_argument("--delay", type=int, default=100, help="Replay delay in ms (file mode)")

    args = parser.parse_args()

    def print_event(json_str):
        print(json_str, flush=True)

    if args.port:
        read_serial_port(args.port, args.baudrate, print_event)
    elif args.stdin:
        read_stdin(print_event)
    elif args.file:
        read_file(args.file, args.delay, print_event)


if __name__ == "__main__":
    main()
