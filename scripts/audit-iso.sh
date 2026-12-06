#!/usr/bin/env bash
set -Eeuo pipefail
export LC_ALL=C

[[ $EUID -eq 0 ]] || { echo 'Audit ISO à exécuter avec sudo.' >&2; exit 1; }
image=$(realpath -- "${1:?ISO requise}")
report=$(realpath -m -- "${2:?Le dossier de rapport est requis}")
here=$(cd -- "$(dirname -- "$BASH_SOURCE")" && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
mkdir -p "$report"
finish() {
    if [[ -n ${SUDO_UID:-} && -n ${SUDO_GID:-} ]]; then chown -R "$SUDO_UID:$SUDO_GID" "$report"; fi
    rm -rf -- "$work"
}
trap finish EXIT
sha256sum "$image" | sed -E 's#  .*/#  #' | tee "$report/iso.sha256"
xorriso -indev "$image" -report_el_torito plain -report_system_area plain > "$report/boot.txt" 2>&1
xorriso -indev "$image" -find / -type f -exec lsdl -- > "$report/iso-tree.txt" 2>&1
xorriso -abort_on FAILURE -osirrox on -indev "$image" -extract /casper/filesystem.squashfs filesystem.squashfs \
    -extract /casper/initrd initrd -extract /boot/grub grub -extract /EFI efi
lsinitramfs initrd > "$report/initramfs-files.txt"
unmkinitramfs initrd initrd-root
unsquashfs -quiet -strict-errors -no-progress -processors 3 -d fs filesystem.squashfs

format='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n'
dpkg-query --admindir="$PWD/fs/var/lib/dpkg" -W -f="$format" | sort > "$report/paquets.tsv"
{
    printf 'source\tversion\tdocuments\n'
    cut -f3,4 "$report/paquets.tsv" | sort -u | while IFS=$'\t' read -r name version; do
        if [[ $name == firefox && $version == *'~build'* ]]; then
            upstream="https://archive.mozilla.org/pub/firefox/releases/${version%%~*}/source/"
        else
            upstream="https://launchpad.net/ubuntu/+source/$name/${version//:/%3A}"
        fi
        printf '%s\t%s\t%s\n' "$name" "$version" "$upstream"
    done
} > "$report/liens-sources.tsv"
find fs/usr/share/doc -name copyright -printf '%P\n' | sort > "$report/textes-licences.txt"
find fs -xdev -type f -perm /6000 -printf '%m %P\n' | sort > "$report/setuid-gid.txt"
getcap -r fs 2>/dev/null | sed 's#^fs/##' | sort > "$report/capabilities.txt"
systemctl --root=fs list-unit-files --state=enabled,enabled-runtime --no-pager > "$report/services-actifs.txt"
{
    printf 'Paquets reliés au contrôle à distance et à la collecte déclarée\n'
    grep -Ei '^(openssh-server|xrdp|tigervnc|x11vnc|vino|gnome-remote-desktop|anydesk|rustdesk|teamviewer|whoopsie|apport|ubuntu-report|ubuntu-insights|motd-news|popularity-contest)[a-z0-9-]*[[:space:]]' "$report/paquets.tsv" || true
    printf '\nCertificats CA ajoutés localement\n'
    if [[ -d fs/usr/local/share/ca-certificates ]]; then find fs/usr/local/share/ca-certificates -type f -printf '%P\n'; fi
    printf '\nClés du dépôt Mozilla\n'
    gpg --batch --with-colons --show-keys fs/etc/apt/keyrings/packages.mozilla.org.asc |
        awk -F: '$1=="pub" {want=1} $1=="fpr" && want {print $10;want=0}'
    printf '\nMontage, partitions et reprise dans GRUB\n'
    grep -E 'menuentry|^[[:space:]]+linux[[:space:]]' grub/grub.cfg
    printf '\nPilotes et micrologiciels\n'
    for k in fs/usr/lib/modules/*; do
        [[ -d $k ]] || continue
        kernel=${k##*/}
        for module in i915 amdgpu iwlwifi btintel snd_hda_intel iwlmvm nvidia nvidia_drm nvidia_modeset nvidia_uvm; do
            printf '\n%s %s\n' "$kernel" "$module"
            modinfo -b fs -k "$kernel" "$module" | grep -E '^(filename|signer|version):' || true
        done
    done
    find fs/usr/lib/firmware -iname 'iwlwifi-7265*' -printf '%P\n' | sort
} | tee "$report/provenance-et-materiel.txt"
find fs/etc fs/usr/local -type f -perm /0002 -printf '%m %P\n' | sort > "$report/configurations-modifiables.txt"
dpkg --root="$PWD/fs" --verify > "$report/verification-fichiers-paquets.txt" 2>&1 || true
awk -F: '$3 == 0 || ($3 >= 1000 && $3 < 60000) {print "uid=" $3, "shell=" $7}' fs/etc/passwd > "$report/comptes.txt"
awk -F: '($2 !~ /^[!*]/ && length($2) > 0) || $2 == "" {n++} END {print "comptes avec mot de passe non verrouillé : " n+0}' fs/etc/shadow >> "$report/comptes.txt"
grep -hE '^[[:space:]]*(passwd|sudo|user|autologin|AutomaticLogin|USERNAME|USERFULLNAME|HOST)=' \
    fs/etc/casper.conf fs/etc/lightdm/lightdm.conf.d/* > "$report/parametres-live.txt" || true
for dir in fs/etc/apt/sources.list.d fs/usr/local/bin fs/etc/systemd/system; do
    find "$dir" -maxdepth 2 -type f -printf '%P\n' || true
done | sort > "$report/integrations.txt"
for path in efi grub/i386-pc grub/x86_64-efi; do
    [[ -d $path ]] || continue
    find "$path" -type f -print0 | sort -z | xargs -0r sha256sum
done > "$report/empreintes-demarrage.txt"
find efi -type f -iname '*.efi' -print0 | while IFS= read -r -d '' bin; do
    printf '\n%s\n' "$bin"
    sbverify --list "$bin"
    objdump -s -j .sbat "$bin" 2>/dev/null || true
done > "$report/signatures-demarrage.txt"
for glob in fs/usr/share/doc/nvidia* fs/usr/share/doc/linux-modules-nvidia* fs/usr/share/doc/libnvidia*; do
    [[ -e "$glob/copyright" ]] || continue
    grep -Ei -C2 'Linux/FreeBSD Exception|Exception for Linux|may be copied and redistributed' "$glob/copyright" \
      | head -n 25 >> "$report/nvidia-licence-extraits.txt" || true
done
mkdir -p fs/tmp
curl --fail --silent --show-error --retry 3 https://security-metadata.canonical.com/oval/com.ubuntu.resolute.usn.oval.xml.bz2 \
    | bzip2 -dc > fs/tmp/sillage-usn.xml
lsb=$(grep -En 'DISTRIB_ID|DISTRIB_RELEASE|DISTRIB_CODENAME' fs/etc/lsb-release 2>/dev/null || true)
printf '%s\n' "$lsb" > "$report/ubuntu-oval-environnement.txt"
if grep -q '^ID=sillage$' fs/etc/os-release; then
    # Les règles USN évaluent les paquets Ubuntu dans l'arbre extrait.
    printf 'Adaptation de /etc/os-release dans la copie d’étude uniquement (ID et VERSION_ID)\n' >> "$report/ubuntu-oval-environnement.txt"
    sed -i -E 's/^ID=sillage$/ID=ubuntu/;s/^VERSION_ID=.*/VERSION_ID="26.04"/' fs/etc/os-release
fi
oval_status=0
OSCAP_PROBE_ROOT="$PWD/fs" oscap oval eval --results "$report/ubuntu-usn-results.xml" \
    --report "$report/ubuntu-usn.html" fs/tmp/sillage-usn.xml \
    > "$report/ubuntu-oval.log" 2>&1 || oval_status=$?
printf 'État OpenSCAP : %s\n' "$oval_status" | tee -a "$report/ubuntu-oval-environnement.txt"
python3 "$here/audit-contenu.py" "$work" "$report"
if [[ -s "$report/ubuntu-usn-results.xml" ]]; then
    python3 "$here/audit-usn.py" "$work/fs/tmp/sillage-usn.xml" "$report"
else
    tail -n 15 "$report/ubuntu-oval.log" >&2
fi
printf '\nSignatures des binaires EFI visibles\n'
sed -n '1,120p' "$report/signatures-demarrage.txt"
printf '\nComptes et paramètres de session\n'
cat "$report/comptes.txt" "$report/parametres-live.txt"
printf '\nExtraits des conditions NVIDIA\n'
if [[ -f "$report/nvidia-licence-extraits.txt" ]]; then
    sort -u "$report/nvidia-licence-extraits.txt" | head -n 35 || true
fi
test "$oval_status" -eq 0 || test "$oval_status" -eq 2
