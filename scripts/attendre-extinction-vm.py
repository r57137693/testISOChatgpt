#!/usr/bin/env python3
"""Attend l'arrêt de QEMU et répond à l'invite de retrait du média si Casper l'affiche."""
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

sockfile, image, pid_text = sys.argv[1:]
pid = int(pid_text)
deadline = time.monotonic() + 155
prompt = re.compile(r"(remove.{0,80}(medium|media|disk)|retir.{0,80}(support|m.dia)|press enter.{0,40}continue)", re.I | re.S)
responded = False


def running():
    try:
        os.kill(pid, 0)
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
        return state != "Z"
    except (ProcessLookupError, FileNotFoundError):
        return False


def commands(*requests):
    with socket.socket(socket.AF_UNIX) as monitor:
        monitor.settimeout(4)
        monitor.connect(sockfile)
        with monitor.makefile("rwb") as channel:
            channel.readline()
            for item in ({"execute": "qmp_capabilities"}, *requests):
                channel.write((json.dumps(item) + "\n").encode())
                channel.flush()
                while line := channel.readline():
                    response = json.loads(line)
                    if "error" in response:
                        raise RuntimeError(response["error"])
                    if "return" in response:
                        break


last = ""
while running() and time.monotonic() < deadline:
    if not responded:
        try:
            commands({"execute": "screendump", "arguments": {"filename": str(Path(image).resolve())}})
            last = subprocess.run(
                ["tesseract", image, "stdout", "--psm", "6"], capture_output=True, text=True, timeout=10,
            ).stdout
            if prompt.search(last):
                print("Invite de retrait du média identifiée à l’écran.")
                print(last.strip())
                commands({"execute": "human-monitor-command", "arguments": {"command-line": "sendkey ret"}})
                responded = True
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            last = str(exc)
    time.sleep(3)
if running():
    print(last.strip(), file=sys.stderr)
    sys.exit("Extinction de la VM hors délai.")
