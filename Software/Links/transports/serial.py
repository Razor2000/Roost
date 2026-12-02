"""The serial transport, the PC's side (proposals 0041 and 0080): a COM port, or a Bluetooth module paired
as one (Windows gives it an "outgoing" COM port: use that number). pyserial if it's installed, otherwise
Windows' own COM port handling, so the standard library is enough on Windows. Moved here from
Software/Mapping/run_robot.py (step A2c).

    t = Transport()
    t.open({"port": "COM5", "baud": 4800})
    t.send("W")                 # bytes or text
    t.readLine(2000)            # a line without its ending, or None after 2 s; ConnectionError once it's lost
    t.close()                   # closing twice is fine

The contract every transport keeps is in Software/Links/README.md. For a test, settings may hold
"device": anything with read(n) -> bytes and write(bytes) (a loopback), in place of a port.
Standard library only (pyserial optional).
"""

import contextlib
import os
import queue
import subprocess
import sys
import threading
import time

NAME = "serial"
LABEL = "Serial (a COM port, or a Bluetooth module paired as one)"
SETTINGS = {"port": "COM5", "baud": 4800}


def available():
    """Can this system use it? pyserial anywhere; without it, Windows only."""
    import importlib.util
    return os.name == "nt" or importlib.util.find_spec("serial") is not None


class Transport:
    """A serial link: bytes out, lines in, read on a thread of its own."""

    def __init__(self):
        self.q, self.buf, self.lost, self._close = queue.Queue(), "", None, None

    def open(self, settings):
        dev = settings.get("device")
        if dev is not None:                                     # a test's loopback
            self._write, reader, self._close = dev.write, (lambda: dev.read(64)), getattr(dev, "close", None)
        else:
            port, baud = settings["port"], int(settings.get("baud", SETTINGS["baud"]))
            try:
                import serial as pyserial                       # optional
                s = pyserial.Serial(port, baud, timeout=0.2)
                self._write, reader, self._close = s.write, (lambda: s.read(64)), s.close
            except ImportError:
                if os.name != "nt":
                    sys.exit("This system needs pyserial for serial ports: uv sync (Development/Platforms.md).")
                subprocess.run(["mode", port, f"BAUD={baud}", "PARITY=n", "DATA=8", "STOP=1", "TO=OFF"],
                               check=True, capture_output=True)
                f = open(rf"\\.\{port}", "r+b", buffering=0)
                self._write, reader, self._close = f.write, (lambda: f.read(1)), f.close
        threading.Thread(target=self._pump, args=(reader,), daemon=True).start()

    def _pump(self, reader):
        while self.lost is None:
            try:
                b = reader()
            except Exception as e:                             # the port went away: say so, don't hang
                self.lost = e
                return
            if b:
                self.q.put(b.decode("ascii", "replace"))

    def send(self, data):
        if self.lost is not None:
            raise ConnectionError(f"the serial link is lost ({self.lost})")
        self._write(data.encode("ascii") if isinstance(data, str) else bytes(data))

    def readLine(self, timeout_ms):
        end = time.time() + timeout_ms / 1000
        while "\n" not in self.buf:
            if self.lost is not None and self.q.empty():
                raise ConnectionError(f"the serial link is lost ({self.lost})")
            left = end - time.time()
            if left <= 0:
                return None
            try:
                self.buf += self.q.get(timeout=min(left, 0.2))
            except queue.Empty:
                continue
        line, self.buf = self.buf.split("\n", 1)
        return line.strip()

    def close(self):
        if self.lost is None:
            self.lost = EOFError("closed")
        if self._close:
            with contextlib.suppress(Exception):
                self._close()
            self._close = None
