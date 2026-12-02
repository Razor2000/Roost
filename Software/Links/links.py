"""Find a transport or a dialect by name, from its file (proposals 0041 and 0080): Software/Links/
transports/<name>.py or dialects/<name>.py. They're loaded by their path, never imported by name, so a
transport called serial.py can't hide pyserial's own `serial` module.

    import links
    Serial = links.transport("serial").Transport      # open(settings), send(data), readLine(ms), close()
    gcode = links.dialect("gcode")

Standard library only (it also runs in the Control Room's page, under Pyodide, for the demo robot).
"""

import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_loaded = {}


def _load(folder, name):
    path = os.path.join(HERE, folder, name + ".py")
    if path not in _loaded:
        if not os.path.isfile(path):
            have = sorted(f[:-3] for f in os.listdir(os.path.join(HERE, folder)) if f.endswith(".py") and not f.startswith("_"))
            raise ValueError(f"no {folder[:-1]} called {name!r} (one of: {', '.join(have)})")
        spec = importlib.util.spec_from_file_location(f"links_{folder}_{name}", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _loaded[path] = m
    return _loaded[path]


def transport(name):
    """A transport's module (its Transport class keeps the contract: Software/Links/README.md)."""
    return _load("transports", name)


def dialect(name):
    """A dialect's module."""
    return _load("dialects", name)
