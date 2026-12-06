#!/usr/bin/env python3
"""Sélectionne le mode Installer en observant le vrai menu série GRUB."""
import json
import socket
import sys
import time
from pathlib import Path

sock_path, log_path = sys.argv[1:]
log = Path(log_path)
deadline = time.monotonic() + 120
while not Path(sock_path).exists():
    if time.monotonic() >= deadline:
        raise TimeoutError("Interface QMP indisponible")
    time.sleep(0.1)

with socket.socket(socket.AF_UNIX) as sock:
    sock.settimeout(4)
    sock.connect(sock_path)
    with sock.makefile("rwb") as channel:
        channel.readline()

        def run(name, **args):
            channel.write((json.dumps({"execute": name, "arguments": args}) + "\n").encode())
            channel.flush()
            while line := channel.readline():
                result = json.loads(line)
                if "error" in result:
                    raise RuntimeError(result["error"])
                if "return" in result:
                    return result["return"]
            raise EOFError("QMP disconnected")

        def press(name):
            run("send-key", keys=[{"type": "qcode", "data": name}], **{"hold-time": 45})
            time.sleep(0.18)

        run("qmp_capabilities")
        seen = ""
        while time.monotonic() < deadline:
            seen = log.read_text(encoding="utf-8", errors="replace")
            if "Installer Sillage" in seen and "Essayer Sillage" in seen:
                offset = len(seen)
                press("down")
                press("down")
                for _ in range(12):
                    seen = log.read_text(encoding="utf-8", errors="replace")[offset:]
                    if "*Installer Sillage" in seen:
                        press("ret")
                        print("Le menu GRUB série confirme la sélection d’Installer Sillage.")
                        sys.exit(0)
                    time.sleep(0.1)
                raise RuntimeError("GRUB n’a pas confirmé le choix Installer après les deux déplacements.")
            time.sleep(0.1)
        raise TimeoutError("Menu GRUB introuvable sur la console série")
