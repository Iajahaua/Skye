"""Wrap Skye's transparent 256px PNG mark in an ICNS container."""

from __future__ import annotations

import struct
from pathlib import Path

here = Path(__file__).parent
png = (here / "skye-icon-preview.png").read_bytes()
chunk = struct.pack(">4sI", b"ic08", len(png) + 8) + png
icon = struct.pack(">4sI", b"icns", len(chunk) + 8) + chunk
(here.parents[2] / "app" / "Resources" / "AppIcon.icns").write_bytes(icon)
