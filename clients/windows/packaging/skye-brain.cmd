@echo off
rem Start Skye's bundled local brain on ws://127.0.0.1:8765 (loopback only).
rem Then, in another terminal: skye-windows --text "..." [--private APP]
rem -I: isolated, so user site-packages, PYTHONPATH and PYTHONUSERBASE cannot load code into the brain.
"%~dp0brain\python\python.exe" -I -B -m freefall.cli serve %*
