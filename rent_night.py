"""rent_night.py - the hook for the Dec 8 2026 night additions to the rent stabilization pages (rings.py and rent.py call it).

The held text lives in ~/Projects/rent-coverage/night/rent_night_held.py, in the private rent-coverage repo, so it never reaches
this public repo until Liam releases it: ./publish_rent --release-night copies it here with RELEASE = True. Without it, both pages
build exactly as published. For a local look with it: ./preview_rings.
"""
import importlib.util
import pathlib

_HELD = pathlib.Path.home() / "Projects" / "rent-coverage" / "night" / "rent_night_held.py"
if _HELD.exists():                           # loaded by path: putting night/ on sys.path could shadow this repo's modules
    _spec = importlib.util.spec_from_file_location("rent_night_held", _HELD)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    globals().update({k: v for k, v in vars(_mod).items() if not k.startswith("__")})
else:
    RELEASE = False

    def on():
        return False
