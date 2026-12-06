#!/usr/bin/env python3
"""Archive les sources Ubuntu correspondant aux versions identifiées dans une ISO."""
import concurrent.futures
import csv
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from debian.deb822 import Sources

manifest, snapshot, output = sys.argv[1:]
out = Path(output).resolve()
out.mkdir(parents=True, exist_ok=True)
apt = out / "apt"
apt.mkdir()
lists = apt / "lists"
lists.mkdir()
origin = ("https://archive.ubuntu.com/ubuntu" if snapshot == "current"
          else f"https://snapshot.ubuntu.com/ubuntu/{snapshot}")
security_origin = "https://security.ubuntu.com/ubuntu" if snapshot == "current" else origin
key = "/usr/share/keyrings/ubuntu-archive-keyring.gpg"
sourcelist = apt / "sources.list"
sourcelist.write_text(
    "".join(f"deb-src [signed-by={key}] {url} {suite} main restricted universe multiverse\n"
            for suite, url in (("resolute", origin), ("resolute-updates", origin), ("resolute-security", security_origin))),
    encoding="ascii",
)
opts = [
    "-o", f"Dir::Etc::sourcelist={sourcelist}",
    "-o", "Dir::Etc::sourceparts=-",
    "-o", f"Dir::State::lists={lists}",
    "-o", "APT::Get::List-Cleanup=0",
    "-o", "Acquire::Retries=3",
]
subprocess.run(["apt-get", *opts, "update"], check=True)
indexes = subprocess.check_output(
    ["apt-get", *opts, "indextargets", "--format", "$(FILENAME)\t$(REPO_URI)\t$(COMPONENT)", "Created-By: Sources"],
    text=True,
)
wanted = set()
with open(manifest, encoding="utf-8") as file:
    for binary, version, package, source_version in csv.reader(file, delimiter="\t"):
        if package and source_version:
            wanted.add((package, source_version))

matches = {}
for item in indexes.splitlines():
    filename, repo, component = item.split("\t")
    if component not in {"main", "restricted", "universe", "multiverse"}:
        continue
    with subprocess.Popen(["/usr/lib/apt/apt-helper", "cat-file", filename], stdout=subprocess.PIPE) as stream:
        for record in Sources.iter_paragraphs(stream.stdout):
            pair = (record["Package"], record["Version"])
            if pair in wanted and pair not in matches:
                file_list = []
                for entry in record["Checksums-Sha256"]:
                    basename = entry["name"]
                    if Path(basename).name != basename or basename in {".", ".."}:
                        sys.exit(f"Nom de fichier source invalide pour {pair[0]}")
                    url = f"{repo.rstrip('/')}/{record['Directory']}/{urllib.parse.quote(basename)}"
                    file_list.append((url, int(entry["size"]), entry["sha256"]))
                matches[pair] = (component, file_list)
        if stream.wait() != 0:
            sys.exit(f"Index des sources illisible : {filename}")

mirror = out / "sources"
mirror.mkdir()
external, missing = [], []
downloads = {}
for pair in sorted(wanted):
    if "~build" in pair[1] and (pair[0] == "firefox" or pair[0].startswith("firefox-l10n-")):
        release = pair[1].split("~", 1)[0]
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", release):
            sys.exit(f"Version Firefox inattendue : {release}")
        if pair[0] == "firefox":
            url = f"https://archive.mozilla.org/pub/firefox/releases/{release}/source/"
        else:
            locale = pair[0].removeprefix("firefox-l10n-")
            tag = f"FIREFOX_{release.replace('.', '_')}_RELEASE"
            index = f"https://raw.githubusercontent.com/mozilla-firefox/firefox/{tag}/browser/locales/l10n-changesets.json"
            with urllib.request.urlopen(index, timeout=30) as response:
                revision = json.load(response)[locale]["revision"]
            if not re.fullmatch("[0-9a-f]{40}", revision):
                sys.exit(f"Révision Mozilla l10n inattendue pour {locale}")
            url = f"https://github.com/mozilla-l10n/firefox-l10n/tree/{revision}/{locale}"
        external.append((*pair, "Mozilla", url))
        continue
    if pair not in matches:
        missing.append(pair)
        continue
    component, files = matches[pair]
    if component not in {"main", "universe"}:
        for url, size, digest in files:
            external.append((*pair, component, url, str(size), digest))
        continue
    for url, size, digest in files:
        dest = mirror / pair[0] / urllib.parse.unquote(Path(urllib.parse.urlparse(url).path).name)
        if dest in downloads and downloads[dest][2] != digest:
            sys.exit(f"Deux sources portent le même nom avec des octets différents : {dest}")
        downloads[dest] = (url, size, digest)


def save(item):
    path, (url, expected_size, expected_hash) = item
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        try:
            digest = hashlib.sha256()
            count = 0
            with urllib.request.urlopen(url, timeout=100) as response, path.open("wb") as target:
                while data := response.read(1024 * 1024):
                    target.write(data)
                    digest.update(data)
                    count += len(data)
            if count != expected_size or digest.hexdigest() != expected_hash:
                raise ValueError(f"Taille ou empreinte invalide : {path.name}")
            return f"{expected_hash}  {path.relative_to(out)}"
        except (OSError, ValueError):
            path.unlink(missing_ok=True)
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
    hashes = list(pool.map(save, sorted(downloads.items())))
(out / "SOURCES.SHA256").write_text("\n".join(hashes) + "\n", encoding="utf-8")
(out / "sources-externes.tsv").write_text("\n".join("\t".join(row) for row in external) + "\n", encoding="utf-8")
(out / "sources-a-verifier.tsv").write_text("\n".join("\t".join(row) for row in missing) + "\n", encoding="utf-8")
for name, version, origin in sorted({tuple(row[:3]) for row in external}):
    print(f"Source externe : {name} {version} ({origin})")
print(json.dumps({"versions_demandees": len(wanted), "fichiers_verifies": len(hashes),
                  "versions_externes": len({row[:2] for row in external}), "versions_introuvables": missing}))
if missing:
    sys.exit(1)
