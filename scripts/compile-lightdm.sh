#!/usr/bin/env bash
set -Eeuo pipefail
export LC_ALL=C

output=$(realpath -m "${1:?Répertoire des paquets et sources LightDM requis}")
mkdir -p "$output"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
source_version=1.32.0-6ubuntu4.1
build_version="$source_version~sillage1"
archive=https://snapshot.ubuntu.com/ubuntu/20261206T000000Z
printf 'deb-src [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] %s stonking-security universe\n' "$archive" > corrections.list
mkdir lists
opts=(-o "Dir::Etc::sourcelist=$PWD/corrections.list" -o 'Dir::Etc::sourceparts=-'
      -o "Dir::State::lists=$PWD/lists" -o 'Acquire::Retries=3')
apt-get "${opts[@]}" update
apt-get "${opts[@]}" source --only-source "lightdm=$source_version"
printf '%s  %s\n' \
    74cffc5c8ea027e1cf3094f0b74cbbf210dd584b9d96c90aa34943dc901e5506 "lightdm_$source_version.dsc" \
    6ac72159d2d76b25f8f4f856b40be535bcc3a0ef2e8c3ad81f049b91e67dc440 "lightdm_$source_version.debian.tar.xz" \
    12f5ab432748f0387c7cf8b94430495a558a035a4f8465e5181af6faff133e4b lightdm_1.32.0.orig.tar.xz |
    sha256sum --check
cd lightdm-1.32.0
test ! -e debian/patches/06_change-user-dirs.patch
export DEBFULLNAME="Sillage OS" DEBEMAIL="sillage-build@users.noreply.github.com"
dch --force-bad-version --force-distribution --distribution resolute --newversion "$build_version" \
    'Rebuild the signed Ubuntu LightDM security source for Ubuntu 26.04 (USN-9263-1).'
mk-build-deps --install --remove --tool 'apt-get -y --no-install-recommends' --root-cmd sudo debian/control
dpkg-buildpackage --build=source,binary -us -uc -j2
cd ..
for file in *"_$build_version"_*.deb; do
    dpkg-deb -f "$file" Package Version
done
install -m 0644 -- *"_$build_version"_*.deb "lightdm_$build_version.dsc" \
    "lightdm_$build_version.debian.tar.xz" lightdm_1.32.0.orig.tar.xz "$output/"
(cd "$output" && sha256sum ./*.deb ./*.dsc ./*.tar.xz > lightdm-build.sha256)
