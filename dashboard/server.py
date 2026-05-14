#!/usr/bin/env python3
"""
server.py — AORR Real-Time Dashboard Server

Python HTTP + WebSocket server yang:
1. Serve file dashboard HTML statis
2. Menjalankan simulasi AORR atau membaca serial
3. Relay event JSON ke semua WebSocket client secara real-time

Usage:
  python server.py                         # Mode simulasi (default)
  python server.py --mode serial --port COM3   # Mode serial
  python server.py --delay 300             # Simulasi lebih lambat
"""

import asyncio
import json
import os
import sys
import argparse
import threading
import http.server
import socketserver
from pathlib import Path

try:
    import websockets
    from websockets.asyncio.server import serve as ws_serve
except ImportError:
    print("[ERROR] websockets not installed. Run: pip install websockets", file=sys.stderr)
    sys.exit(1)

# Import simulator
sys.path.insert(0, str(Path(__file__).parent))
from simulator import run_simulation

# ============================================
# Global state
# ============================================
connected_clients = set()
event_history = []  # Store all events for late-joining clients
HTTP_PORT = 8080
WS_PORT = 8765


# ============================================
# WebSocket Handler
# ============================================
async def ws_handler(websocket):
    """Handle a WebSocket client connection."""
    connected_clients.add(websocket)
    client_addr = websocket.remote_address
    print(f"[WS] Client connected: {client_addr} (total: {len(connected_clients)})")

    try:
        # Send all historical events to the new client
        for event_json in event_history:
            await websocket.send(event_json)

        # Keep connection alive
        async for message in websocket:
            # Handle client messages (e.g., restart simulation)
            try:
                cmd = json.loads(message)
                if cmd.get("action") == "restart":
                    print("[WS] Client requested restart...")
                    event_history.clear()
                    await broadcast(json.dumps({"event": "RESTART"}))
                    # Start new simulation in background
                    asyncio.get_event_loop().run_in_executor(None, run_sim_thread)
            except json.JSONDecodeError:
                pass

    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        connected_clients.discard(websocket)
        print(f"[WS] Client disconnected: {client_addr} (total: {len(connected_clients)})")


async def broadcast(json_str):
    """Send JSON event to all connected WebSocket clients."""
    if connected_clients:
        await asyncio.gather(
            *[client.send(json_str) for client in connected_clients],
            return_exceptions=True
        )


# ============================================
# Simulation Thread
# ============================================
_loop = None


def run_sim_thread(delay_ms=200):
    """Run AORR simulation in a separate thread and broadcast events."""
    def on_event(json_str):
        event_history.append(json_str)
        if _loop and _loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast(json_str), _loop)

    run_simulation(delay_ms=delay_ms, callback=on_event)


def run_serial_thread(port, baudrate=115200):
    """Read from serial port and broadcast events."""
    from serial_reader import read_serial_port

    def on_event(json_str):
        event_history.append(json_str)
        if _loop and _loop.is_running():
            asyncio.run_coroutine_threadsafe(broadcast(json_str), _loop)

    read_serial_port(port, baudrate, on_event)


# ============================================
# HTTP Server (serve dashboard files)
# ============================================
class DashboardHTTPHandler(http.server.SimpleHTTPRequestHandler):
    """Serve files from the dashboard directory."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).parent), **kwargs)

    def log_message(self, format, *args):
        # Suppress HTTP logs to keep terminal clean
        pass

    def end_headers(self):
        # Add CORS headers
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


def run_http_server(port):
    """Start HTTP server in a thread."""
    handler = DashboardHTTPHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        httpd.allow_reuse_address = True
        print(f"[HTTP] Dashboard server: http://localhost:{port}")
        httpd.serve_forever()


# ============================================
# Main
# ============================================
async def main_async(args):
    global _loop
    _loop = asyncio.get_event_loop()

    # Start HTTP server in background thread
    http_thread = threading.Thread(target=run_http_server, args=(HTTP_PORT,), daemon=True)
    http_thread.start()

    # Start WebSocket server
    print(f"[WS] WebSocket server: ws://localhost:{WS_PORT}")

    async with ws_serve(ws_handler, "0.0.0.0", WS_PORT):
        # Start data source based on mode
        if args.mode == "simulate":
            print(f"[SIM] Starting AORR simulation (delay={args.delay}ms)...")
            # Wait a moment for WebSocket server to be ready
            await asyncio.sleep(0.5)
            threading.Thread(
                target=run_sim_thread,
                args=(args.delay,),
                daemon=True
            ).start()
        elif args.mode == "serial":
            print(f"[Serial] Connecting to {args.port}...")
            threading.Thread(
                target=run_serial_thread,
                args=(args.port, args.baudrate),
                daemon=True
            ).start()

        print()
        print("=" * 50)
        print("  AORR Real-Time Dashboard")
        print(f"  Dashboard : http://localhost:{HTTP_PORT}")
        print(f"  WebSocket : ws://localhost:{WS_PORT}")
        print(f"  Mode      : {args.mode}")
        print("=" * 50)
        print()
        print("Buka browser ke http://localhost:8080")
        print("Tekan Ctrl+C untuk menghentikan.\n")

        # Keep running forever
        await asyncio.Future()


def main():
    parser = argparse.ArgumentParser(description="AORR Real-Time Dashboard Server")
    parser.add_argument("--mode", choices=["simulate", "serial"],
                        default="simulate", help="Data source mode")
    parser.add_argument("--port", default="COM3", help="Serial port (serial mode)")
    parser.add_argument("--baudrate", type=int, default=115200)
    parser.add_argument("--delay", type=int, default=300,
                        help="Simulation delay per event in ms (simulate mode)")

    args = parser.parse_args()

    try:
        asyncio.run(main_async(args))
    except KeyboardInterrupt:
        print("\n[Server] Shutting down...")


if __name__ == "__main__":
    main()
