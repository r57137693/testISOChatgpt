"""Select the real installer entry by recognizing the GRUB menu over QMP."""
import json
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

sock_path, picture = sys.argv[1:]
deadline = time.monotonic() + 60
while not Path(sock_path).exists():
    if time.monotonic() >= deadline:
        raise TimeoutError("QMP socket unavailable")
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

        run("qmp_capabilities")
        while time.monotonic() < deadline:
            run("screendump", filename=picture)
            display = subprocess.run(
                ["tesseract", picture, "stdout", "--psm", "6"],
                capture_output=True, text=True, check=True,
            ).stdout
            if "Essayer Sillage" in display and "Installer Sillage" in display:
                for key in ["home", "down", "down", "e"]:
                    run("human-monitor-command", **{"command-line": f"sendkey {key} 45"})
                    time.sleep(0.24)
                run("screendump", filename=picture)
                config = subprocess.run(
                    ["tesseract", picture, "stdout", "--psm", "6"],
                    capture_output=True, text=True, check=True,
                ).stdout
                if re.search(r"sillage\s*[_ -]?\s*install\s*=\s*1", config, re.I):
                    run("human-monitor-command", **{"command-line": "sendkey ctrl-x 60"})
                    print("Entrée Installer vérifiée dans la ligne noyau de GRUB, démarrage.")
                    break
                print("Ligne Installer non visible, nouvelle sélection dans GRUB.")
                run("human-monitor-command", **{"command-line": "sendkey esc 45"})
                time.sleep(0.3)
            time.sleep(0.35)
        else:
            raise TimeoutError("Menu GRUB introuvable")
