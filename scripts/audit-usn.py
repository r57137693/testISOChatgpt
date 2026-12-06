#!/usr/bin/env python3
"""Résume les avis Canonical applicables au système de paquets de l’image."""
import collections
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

definitions = {}
for node in ET.parse(sys.argv[1]).findall("./{*}definitions/{*}definition"):
    details = node.find("./{*}metadata")
    if details is None:
        continue
    severity = details.findtext("./{*}advisory/{*}severity", "sans sévérité indiquée")
    definitions[node.attrib["id"]] = severity, details.findtext("./{*}title", "")
report = Path(sys.argv[2])
counts = collections.Counter()
applicable = []
for event, node in ET.iterparse(report / "ubuntu-usn-results.xml", events=("end",)):
    if node.tag.endswith("}definition") and "definition_id" in node.attrib:
        state = node.attrib.get("result", "indéterminé")
        counts[state] += 1
        if state == "true":
            applicable.append(definitions.get(node.attrib["definition_id"], ("indéterminé", node.attrib["definition_id"])))
    node.clear()
summary = [f"Notices USN évaluées : {dict(counts)}", *(f"{severity}\t{title}" for severity, title in sorted(applicable))]
(report / "ubuntu-usn-résumé.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
for line in summary:
    print(line)
if not counts.get("true") and not counts.get("false"):
    sys.exit("Aucune règle OVAL évaluée sur les paquets de l’image.")
