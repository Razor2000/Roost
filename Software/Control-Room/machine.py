"""This PC at a glance, for the Machine page (`machine.html`, `GET /api/machine`): its cores,
how busy the processor and memory are, the graphics card (an NVIDIA one, through
`nvidia-smi`, when there is one), and how fast the simulation experiments are running.

Standard library only (no psutil): the processor and memory are read the way each system
offers them (Windows through its own functions, Linux from /proc, macOS from sysctl), and
anything a system can't say is left out (None), never guessed.

    python machine.py        print what the page would get, once
"""
import json
import os
import platform
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MAPPING = os.path.normpath(os.path.join(HERE, "..", "Mapping"))
if MAPPING not in sys.path:
    sys.path.insert(0, MAPPING)
import batch  # noqa: E402  (Software/Mapping/batch.py: the queue, its status and the results)

_cpu_last = [None]          # the processor's last (busy, total) reading: CPU use is the change since
_gpu_cache = [0.0, None]    # nvidia-smi takes a moment: asked at most every 2 s


# ---------------------------------------------------------------- the processor
def _cpu_times():
    """(busy, total) time since the system started, in any unit, or None."""
    if os.name == "nt":
        import ctypes

        class FT(ctypes.Structure):
            _fields_ = [("lo", ctypes.c_uint32), ("hi", ctypes.c_uint32)]

        idle, kernel, user = FT(), FT(), FT()
        if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            return None
        v = [(t.hi << 32) | t.lo for t in (idle, kernel, user)]
        total = v[1] + v[2]                      # kernel time includes idle time
        return total - v[0], total
    if os.path.isfile("/proc/stat"):
        with open("/proc/stat") as f:
            v = [int(x) for x in f.readline().split()[1:]]
        idle = v[3] + (v[4] if len(v) > 4 else 0)        # idle + waiting for the disk
        return sum(v) - idle, sum(v)
    return None


def cpu_percent():
    """How busy the whole processor is (0-100) since the last call (the first call: over 0.2 s);
    on macOS, the 1-minute load average as a share of the cores instead. None if unknown."""
    now = _cpu_times()
    if now is None:
        if hasattr(os, "getloadavg"):
            return round(min(100.0, 100.0 * os.getloadavg()[0] / (os.cpu_count() or 1)), 1)
        return None
    if _cpu_last[0] is None:
        time.sleep(0.2)
        _cpu_last[0], now = now, _cpu_times()
    busy, total = now[0] - _cpu_last[0][0], now[1] - _cpu_last[0][1]
    _cpu_last[0] = now
    return round(100.0 * busy / total, 1) if total > 0 else None


# ---------------------------------------------------------------- memory
def memory():
    """{"total_gb", "used_gb"} (either may be None)."""
    gb = 1024 ** 3
    if os.name == "nt":
        import ctypes

        class MS(ctypes.Structure):
            _fields_ = [("len", ctypes.c_uint32), ("load", ctypes.c_uint32), ("total", ctypes.c_uint64),
                        ("avail", ctypes.c_uint64), ("tp", ctypes.c_uint64), ("ap", ctypes.c_uint64),
                        ("tv", ctypes.c_uint64), ("av", ctypes.c_uint64), ("ae", ctypes.c_uint64)]

        m = MS()
        m.len = ctypes.sizeof(MS)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return {"total_gb": round(m.total / gb, 1), "used_gb": round((m.total - m.avail) / gb, 1)}
    elif os.path.isfile("/proc/meminfo"):
        info = {}
        with open("/proc/meminfo") as f:
            for line in f:
                k, v = line.split(":", 1)
                info[k] = int(v.split()[0]) * 1024
        if "MemTotal" in info and "MemAvailable" in info:
            return {"total_gb": round(info["MemTotal"] / gb, 1),
                    "used_gb": round((info["MemTotal"] - info["MemAvailable"]) / gb, 1)}
    elif sys.platform == "darwin":
        try:
            total = int(subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True,
                                       timeout=2).stdout)
            return {"total_gb": round(total / gb, 1), "used_gb": None}
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    return {"total_gb": None, "used_gb": None}


# ---------------------------------------------------------------- the graphics card
def gpus():
    """Each NVIDIA card: name, use %, memory used and total (MB), temperature (°C), power (W).
    An empty list without nvidia-smi (another make of card, or none)."""
    if _gpu_cache[1] is not None and time.time() - _gpu_cache[0] < 2:
        return _gpu_cache[1]
    out = []
    exe = shutil.which("nvidia-smi")
    if exe:
        try:
            r = subprocess.run([exe, "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw",
                                "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=3)
            for line in r.stdout.strip().splitlines():
                p = [x.strip() for x in line.split(",")]
                if len(p) < 6:
                    continue

                def num(s):
                    try:
                        return float(s)
                    except ValueError:                  # "[N/A]" on some cards
                        return None
                out.append({"name": p[0], "use": num(p[1]), "mem_used_mb": num(p[2]), "mem_total_mb": num(p[3]),
                            "temp_c": num(p[4]), "power_w": num(p[5])})
        except (OSError, subprocess.SubprocessError):
            pass
    _gpu_cache[:] = [time.time(), out]
    return out


# ---------------------------------------------------------------- the simulation
def simulation(alive=None):
    """The experiments queue as it runs: what's running, done of total, runs a minute and the
    time left (from when it started), how many worker processes it uses, what's queued, and the
    speed of the last results written. alive: whether the runner is still there (serve.py
    knows); a status saying "running" with no runner is shown as stopped."""
    st = batch.load(batch.STATUS) if os.path.isfile(batch.STATUS) else {}
    running = bool(st.get("running")) and alive is not False
    sim = {"running": running, "experiment": st.get("experiment") if running else None,
           "done": st.get("done"), "total": st.get("total"), "cached": st.get("cached"),
           "workers": max(1, (os.cpu_count() or 2) - 1), "queued": len(batch.queue()),
           "last": st.get("last"), "last_seconds": st.get("last_seconds"), "finished": st.get("finished"),
           "per_minute": None, "eta_s": None}
    if running and st.get("started") and st.get("done") is not None:
        # "started" is a time of day: today's, or yesterday's if that's later than now
        h, m, s = (int(x) for x in st["started"].split(":"))
        now = time.localtime()
        elapsed = (now.tm_hour * 3600 + now.tm_min * 60 + now.tm_sec) - (h * 3600 + m * 60 + s)
        if elapsed < 0:
            elapsed += 86400
        ran = st["done"] - (st.get("cached") or 0)          # cached runs took no time
        if elapsed > 0 and ran > 0:
            sim["per_minute"] = round(60.0 * ran / elapsed, 1)
            sim["eta_s"] = round((st["total"] - st["done"]) * elapsed / ran)
    recent = []
    if os.path.isdir(batch.RESULTS):
        for f in os.listdir(batch.RESULTS):
            if f.endswith(".json") and f != "index.json":
                r = batch.load(os.path.join(batch.RESULTS, f))
                if r.get("computed") and r.get("seconds"):
                    recent.append({"name": r["experiment"], "written": r.get("written", ""), "runs": r["computed"],
                                   "seconds": r["seconds"], "per_minute": round(60.0 * r["computed"] / r["seconds"], 1)})
    recent.sort(key=lambda r: r["written"], reverse=True)
    sim["recent"] = recent[:8]
    return sim


def snapshot(alive=None):
    """Everything the Machine page shows."""
    return {"cores": os.cpu_count(), "cpu": cpu_percent(), "memory": memory(), "gpus": gpus(),
            "system": f"{platform.system()} {platform.release()}", "python": platform.python_version(),
            "simulation": simulation(alive), "time": time.strftime("%Y-%m-%d %H:%M:%S")}


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=1))
