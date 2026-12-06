#!/usr/bin/env python3
"""Exécute un diagnostic interactif sur la session XFCE, sans accès SSH."""
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

directory = Path(sys.argv[1])
monitor = directory / "monitor.sock"
for _ in range(60):
    if monitor.exists():
        break
    time.sleep(0.25)

with socket.socket(socket.AF_UNIX) as sock:
    sock.settimeout(8)
    sock.connect(str(monitor))
    with sock.makefile("rwb") as channel:
        channel.readline()

        def run(command, **arguments):
            channel.write((json.dumps({"execute": command, "arguments": arguments}) + "\n").encode())
            channel.flush()
            while line := channel.readline():
                result = json.loads(line)
                if "error" in result:
                    raise RuntimeError(result["error"])
                if "return" in result:
                    return result["return"]
            raise EOFError("QMP disconnected")

        def key(name):
            run("human-monitor-command", **{"command-line": f"sendkey {name} 65"})
            time.sleep(0.095)

        def screenshot(stem):
            image = directory / f"{stem}.ppm"
            run("screendump", filename=str(image.resolve()))
            reply = subprocess.run(
                ["tesseract", str(image), "stdout", "--psm", "6"],
                capture_output=True, text=True, check=True,
            ).stdout
            (directory / f"{stem}.txt").write_text(reply, encoding="utf-8")
            return reply

        bindings = {" ": "spc", ".": "dot", "/": "slash", "-": "minus", "_": "shift-minus",
                    "@": "shift-2", "|": "shift-backslash", ";": "semicolon", "&": "shift-7", ":": "shift-semicolon"}
        french = {"q": "a", "a": "q", "z": "w", "w": "z", "m": "semicolon", "-": "6"}

        def type_line(line, azerty=False):
            for character in line:
                if azerty and character.isdigit():
                    name = f"shift-{character}"
                elif azerty and character in french:
                    name = french[character]
                elif character in bindings:
                    name = bindings[character]
                elif character.isupper():
                    name = f"shift-{character.lower()}"
                else:
                    name = character
                key(name)
            key("ret")

        run("qmp_capabilities")
        for _ in range(25):
            time.sleep(0.5)
            if "essayer sillage" in screenshot("démarrage").lower():
                key("ret")
                break
        time.sleep(35)
        cutoff = time.monotonic() + 120
        while time.monotonic() < cutoff:
            time.sleep(3)
            key("ctrl-alt-t")
            time.sleep(2)
            result = screenshot("ouverture-terminal")
            if "sillage" in result.lower() and ("@" in result or ":~" in result):
                break
            key("alt-f2")
            time.sleep(0.7)
            finder = screenshot("lanceur-xfce")
            if "commande" in finder.lower() or "application" in finder.lower():
                type_line("xfce4-terminal", azerty=True)
                time.sleep(1.5)
                result = screenshot("ouverture-terminal")
                if "sillage" in result.lower() and ("@" in result or ":~" in result):
                    break
            else:
                key("esc")
        else:
            print(result)
            sys.exit("Aucune invite XFCE identifiée à l’écran.")
        type_line("setxkbmap us", azerty=True)
        time.sleep(0.6)
        type_line("clear; glxinfo -B | grep renderer; wpctl inspect @DEFAULT_AUDIO_SINK@ | grep node.name; pw-play /usr/share/sounds/alsa/Front_Center.wav && echo AUDIO_OK; ss -Hltn")
        time.sleep(28)
        result = screenshot("audio-opengl-ports")
        run("quit")
        print(result)
        if "opengl renderer" not in result.lower() or "alsa_output" not in result.lower():
            sys.exit("Les sorties attendues n’ont pas été identifiées à l’écran.")
