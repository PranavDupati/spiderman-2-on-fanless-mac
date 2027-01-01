#!/usr/bin/env python3
"""Lightweight sudo-less power draw logger for Marvel's Spider-Man 2 sessions on macOS.

Reads AppleSmartBattery PowerTelemetryData via ioreg (XML plist) and pmset -g therm,
writing human-readable rows plus a session summary to power_draw.log.
"""

import argparse
import datetime as dt
import os
import plistlib
import signal
import subprocess
import time

DEFAULT_LOG = os.path.expanduser("~/Documents/Marvel's Spider-Man 2/power_draw.log")

_running = True


def _handle_signal(_signum, _frame):
    global _running
    _running = False


def to_s64(val) -> int:
    if val is None:
        return 0
    v = int(val)
    return v - (1 << 64) if v >= (1 << 63) else v


def pid_alive(pid: int) -> bool:
    if not pid or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def get_sm2_stats():
    """Return (is_running, cpu_percent) for Spider-Man2.exe without self-matching."""
    my_pid = os.getpid()
    try:
        out = subprocess.check_output(
            ["ps", "-axo", "pid=,pcpu=,args="],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
    except Exception:
        return False, 0.0

    total_cpu = 0.0
    found = False
    for line in out.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) < 3:
            continue
        try:
            pid = int(parts[0])
            cpu = float(parts[1])
        except ValueError:
            continue
        if pid == my_pid:
            continue
        cmd = parts[2].lower()
        if "spider-man2.exe" in cmd and "log_power.py" not in cmd:
            found = True
            total_cpu += cpu
    return found, total_cpu


def read_battery_telemetry():
    try:
        raw = subprocess.check_output(
            ["ioreg", "-r", "-c", "AppleSmartBattery", "-a"],
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        items = plistlib.loads(raw)
    except Exception:
        return None

    if not isinstance(items, list) or not items:
        return None
    d = items[0]
    pt = d.get("PowerTelemetryData") or {}
    ad = d.get("AdapterDetails") or {}
    pd = d.get("PowerDistribution") or {}

    load_w = to_s64(pt.get("SystemLoad", 0)) / 1000.0
    wall_w = to_s64(pt.get("SystemPowerIn", 0)) / 1000.0
    batt_w = to_s64(pt.get("BatteryPower", 0)) / 1000.0
    loss_w = to_s64(pt.get("AdapterEfficiencyLoss", 0)) / 1000.0
    v_in = to_s64(pt.get("SystemVoltageIn", 0)) / 1000.0
    i_in = to_s64(pt.get("SystemCurrentIn", 0)) / 1000.0

    cap = int(d.get("CurrentCapacity", 0) or 0)
    ext = bool(d.get("ExternalConnected", False))
    charging = bool(d.get("IsCharging", False))

    if ext:
        if batt_w < -0.25:
            state = "AC-Drain"
        elif charging or batt_w > 0.25:
            state = "AC-Chg"
        else:
            state = "AC-Full"
    else:
        state = "Batt"

    return {
        "load_w": load_w,
        "wall_w": wall_w,
        "batt_w": batt_w,
        "loss_w": loss_w,
        "v_in": v_in,
        "i_in": i_in,
        "cap": cap,
        "state": state,
        "adapter_name": ad.get("Name", "None" if not ext else "Unknown"),
        "adapter_watts": int(ad.get("Watts", 0) or 0),
        "ipd_watts": to_s64(pd.get("IPDInputPower", 0)) / 1000.0,
    }


def read_thermal_status() -> str:
    try:
        out = subprocess.check_output(
            ["pmset", "-g", "therm"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
    except Exception:
        return "?"

    warnings = []
    for line in out.splitlines():
        s = line.strip()
        if not s:
            continue
        low = s.lower()
        if low.startswith("note: no ") and "recorded" in low:
            continue
        warnings.append(s)
    return "OK" if not warnings else "; ".join(warnings)


def fmt_elapsed(seconds: float) -> str:
    sec = max(0, int(seconds))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h:d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main():
    parser = argparse.ArgumentParser(description="Log macOS power draw for Spider-Man 2.")
    parser.add_argument("--log", default=DEFAULT_LOG, help="Output log file path")
    parser.add_argument("--interval", type=float, default=2.0, help="Sample interval in seconds")
    parser.add_argument("--watch-pid", type=int, default=0, help="Launcher shell PID to watch")
    parser.add_argument("--duration", type=float, default=0.0, help="Optional max duration in seconds")
    args = parser.parse_args()

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)

    start_mono = time.monotonic()
    start_dt = dt.datetime.now()
    first = read_battery_telemetry()
    therm = read_thermal_status()

    loads, walls, batts, caps = [], [], [], []
    therm_events = set()
    game_seen = False
    last_game_seen_mono = start_mono
    sample_idx = 0

    with open(args.log, "a", encoding="utf-8", buffering=1) as f:
        f.write("\n" + "=" * 96 + "\n")
        f.write(f"Session start : {start_dt.strftime('%Y-%m-%d %H:%M:%S')}\n")
        if first:
            f.write(
                f"Adapter       : {first['adapter_name']} "
                f"(rated {first['adapter_watts']}W, negotiated {first['ipd_watts']:.2f}W)\n"
            )
            f.write(f"Battery start : {first['cap']}% ({first['state']})\n")
        f.write(f"Thermal init  : {therm}\n")
        f.write(
            "Note          : SystemLoad/WallIn are full-system watts via AppleSmartBattery "
            "(no sudo required).\n"
        )
        f.write("-" * 96 + "\n")
        f.write(
            f"{'Time':8} {'Elap':>7} {'Load(W)':>7} {'Wall(W)':>7} {'Batt(W)':>8} "
            f"{'Loss(W)':>7} {'SoC':>4} {'State':8} {'Vin/Iin':>11} {'SM2%':>6} {'Therm'}\n"
        )
        f.write("-" * 96 + "\n")

        while _running:
            now_mono = time.monotonic()
            elapsed = now_mono - start_mono

            sm2_running, sm2_cpu = get_sm2_stats()
            if sm2_running:
                game_seen = True
                last_game_seen_mono = now_mono

            data = read_battery_telemetry()
            if sample_idx % 5 == 0:
                therm = read_thermal_status()
                if therm not in ("OK", "?"):
                    therm_events.add(therm)

            if data:
                loads.append(data["load_w"])
                walls.append(data["wall_w"])
                batts.append(data["batt_w"])
                caps.append(data["cap"])
                vin_iin = f"{data['v_in']:.1f}V/{data['i_in']:.2f}A"
                sm2_str = f"{sm2_cpu:5.0f}%" if sm2_running else "  wait"
                f.write(
                    f"{dt.datetime.now().strftime('%H:%M:%S'):8} "
                    f"{fmt_elapsed(elapsed):>7} "
                    f"{data['load_w']:7.2f} "
                    f"{data['wall_w']:7.2f} "
                    f"{data['batt_w']:+8.2f} "
                    f"{data['loss_w']:7.2f} "
                    f"{data['cap']:3d}% "
                    f"{data['state']:8} "
                    f"{vin_iin:>11} "
                    f"{sm2_str:>6} "
                    f"{therm}\n"
                )

            sample_idx += 1

            if args.duration > 0 and elapsed >= args.duration:
                break

            if args.watch_pid > 0:
                launcher_alive = pid_alive(args.watch_pid)
                if not launcher_alive and not sm2_running:
                    if game_seen or elapsed >= 25.0 or (now_mono - last_game_seen_mono) >= 10.0:
                        break

            sleep_end = time.monotonic() + max(0.25, args.interval)
            while _running and time.monotonic() < sleep_end:
                time.sleep(0.2)

        end_mono = time.monotonic()
        end_dt = dt.datetime.now()
        f.write("-" * 96 + "\n")
        f.write(
            f"Session end   : {end_dt.strftime('%Y-%m-%d %H:%M:%S')} "
            f"(duration {fmt_elapsed(end_mono - start_mono)}, {len(loads)} samples)\n"
        )
        if loads:
            f.write(
                f"SystemLoad    : avg {sum(loads)/len(loads):.2f} W | "
                f"min {min(loads):.2f} W | max {max(loads):.2f} W\n"
            )
            f.write(
                f"WallIn        : avg {sum(walls)/len(walls):.2f} W | "
                f"min {min(walls):.2f} W | max {max(walls):.2f} W\n"
            )
            f.write(
                f"BatteryPower  : avg {sum(batts)/len(batts):+.2f} W | "
                f"min {min(batts):+.2f} W | max {max(batts):+.2f} W\n"
            )
            f.write(f"Battery SoC   : {caps[0]}% -> {caps[-1]}%\n")
        f.write(
            f"Thermals      : {'No warnings recorded' if not therm_events else '; '.join(sorted(therm_events))}\n"
        )
        f.write("=" * 96 + "\n")


if __name__ == "__main__":
    main()
