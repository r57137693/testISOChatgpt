#!/usr/bin/env python3
"""Cherche des motifs sensibles dans l'image, sans journaliser les valeurs."""
import os
import re
import sys
from pathlib import Path

work = Path(sys.argv[1])
report = Path(sys.argv[2])
rules = {
    "cle-privee-pem": rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED |PGP )?PRIVATE KEY(?: BLOCK)?-----",
    "jeton-github": rb"\b(?:gh[pousr]_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{45,255})\b",
    "jeton-aws": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "jeton-slack": rb"\bxox[baprs]-[A-Za-z0-9-]{20,}\b",
    "cle-google": rb"\bAIza[0-9A-Za-z_-]{35}\b",
    "jeton-openai": rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{45,255}\b",
    "mot-de-passe-dans-url": rb"\b(?:https?|sftp|ftp)://[^:/\s<>()]{2,64}:[^@\s<>/]{3,128}@",
}
compiled = {kind: re.compile(pattern) for kind, pattern in rules.items()}
names = re.compile(r"(?:id_(?:rsa|ed25519|ecdsa|dsa)|ssh_host_.*_key|\.netrc|\.git-credentials|auth\.conf|"
                   r"[^/]+\.(?:p12|pfx|priv)|authorized_keys|MOK\.priv|key[34]\.db)$")
directories = [
    "fs/etc", "fs/root", "fs/home", "fs/var/lib", "fs/var/log", "fs/var/cache/debconf", "fs/usr/local",
    "fs/opt", "initrd-root", "efi", "grub"
]
count = 0
findings = []
for directory in directories:
    for root, folders, files in os.walk(work / directory):
        folders[:] = [name for name in folders if name != "dpkg"]
        for filename in files:
            path = Path(root) / filename
            if path.is_symlink() or not path.is_file():
                continue
            relative = path.relative_to(work)
            if names.fullmatch(filename):
                findings.append(("nom-a-verifier", str(relative)))
            if path.stat().st_size > 4 * 1024 * 1024:
                continue
            count += 1
            data = path.read_bytes()
            for kind, pattern in compiled.items():
                if pattern.search(data):
                    findings.append((kind, str(relative)))
(report / "recherche-donnees-sensibles.tsv").write_text(
    "".join(f"{kind}\t{path}\n" for kind, path in sorted(findings)), encoding="utf-8"
)
print(f"Recherche dans l'ISO : {count} fichiers, {len(findings)} correspondances à examiner.")
# Les valeurs sont exclues des journaux, y compris si une règle correspond.
for kind in sorted({kind for kind, _ in findings}):
    print(f"  {kind} : {sum(item == kind for item, _ in findings)}")
