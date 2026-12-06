#!/usr/bin/env bash
set -Eeuo pipefail
export LC_ALL=C

iso=$(realpath -- "${1:?Usage: scripts/test-iso.sh ISO [journal] [bios|uefi|secure-usb|installer]}")
log=$(realpath -m -- "${2:-$(dirname -- "$iso")/secure-usb.log}")
mode="${3:-secure-usb}"
test -s "$iso"
mkdir -p -- "$(dirname -- "$log")"
work=$(mktemp -d)
vm_pid=
cleanup() {
    if [[ -n $vm_pid ]]; then kill "$vm_pid" 2>/dev/null || true; wait "$vm_pid" 2>/dev/null || true; fi
    rm -rf -- "$work"
}
trap cleanup EXIT

firmware=()
media=(-drive "if=none,id=stick,format=raw,media=cdrom,readonly=on,file=$iso" -device ide-cd,drive=stick,bus=ide.0,bootindex=1)
machine=q35
case "$mode" in
    bios) ;;
    uefi|installer)
        cp /usr/share/OVMF/OVMF_VARS_4M.fd "$work/vars.fd"
        firmware=(-drive if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd
                  -drive "if=pflash,format=raw,unit=1,file=$work/vars.fd") ;;
    secure-usb)
        machine=q35,smm=on
        cp /usr/share/OVMF/OVMF_VARS_4M.ms.fd "$work/vars.fd"
        firmware=(-global driver=cfi.pflash01,property=secure,value=on
                  -drive if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.ms.fd
                  -drive "if=pflash,format=raw,unit=1,file=$work/vars.fd")
        media=(-drive "if=none,id=stick,format=raw,readonly=on,file=$iso"
               -device qemu-xhci -device usb-storage,drive=stick,removable=on,bootindex=1) ;;
    *) exit 2 ;;
esac
accel=(-accel tcg,thread=multi -cpu max)
if [[ -r /dev/kvm && -w /dev/kvm ]]; then accel=(-enable-kvm -cpu host); fi

mkdir "$work/fixture"
printf 'Sillage – données témoins à préserver\n' > "$work/fixture/temoin.txt"
truncate -s 64M "$work/a.img" "$work/b.img"
truncate -s 32M "$work/efi.fat"
printf 'label: gpt\nstart=2048, size=65536, type=linux, name=SILLAGE_WITNESS_A\n' | sfdisk "$work/a.img"
printf 'label: gpt\nstart=2048, size=65536, type=uefi, name=SILLAGE_WITNESS_B\n' | sfdisk "$work/b.img"
mkfs.ext4 -F -q -b 4096 -d "$work/fixture" -E offset=1048576 "$work/a.img" 8192
mkfs.vfat -n SILLAGESAFE "$work/efi.fat"
mcopy -i "$work/efi.fat" "$work/fixture/temoin.txt" ::TEMOIN.TXT
dd if="$work/efi.fat" of="$work/b.img" bs=1M seek=1 conv=notrunc status=none
sha256sum "$work/a.img" "$work/b.img" > "$work/witness.sha256"

: > "$log"
qemu-system-x86_64 -machine "$machine" "${accel[@]}" -smp 2 -m 4096 "${firmware[@]}" "${media[@]}" \
    -drive "if=none,id=a,format=raw,file=$work/a.img" -device virtio-blk-pci,drive=a,bootindex=2 \
    -drive "if=none,id=b,format=raw,file=$work/b.img" -device ide-hd,drive=b,bus=ide.1,bootindex=3 \
    -audiodev none,id=audio -device intel-hda -device hda-duplex,audiodev=audio \
    -fw_cfg "name=opt/org.sillage.ci,string=$mode" \
    -qmp "unix:$work/monitor.sock,server=on,wait=off" \
    -display none -vga std -serial "file:$log" -nic user,model=e1000 -no-reboot \
    > "$log.qemu" 2>&1 &
vm_pid=$!

# Sélection du vrai menu GRUB pour le test de l'avertissement de l'installateur.
if [[ $mode == installer ]]; then
    python3 scripts/select-installer.py "$work/monitor.sock" "$work/menu.ppm"
fi

for ((attempt=0; attempt<220; attempt++)); do
    if grep -qx -e SILLAGE_LIVE_OK -e ; then
        for ((stop=0; stop<30; stop++)); do
            kill -0 "$vm_pid" 2>/dev/null || break
            sleep 1
        done
        if kill -0 "$vm_pid" 2>/dev/null; then echo 'Extinction de la VM hors délai.' >&2; break; fi
        wait "$vm_pid"
        vm_pid=
        sha256sum --check "$work/witness.sha256" | tee "$log.disks"
        echo 'Disques ext4 et EFI/FAT contenant un témoin inchangés octet pour octet.'
        cat "$log"
        exit 0
    fi
    if grep -qx -e SILLAGE_CI_FAILED -e  || ! kill -0 "$vm_pid" 2>/dev/null; then break; fi
    sleep 3
done
cat "$log.qemu" "$log" >&2
echo "Le test Sillage $mode a échoué." >&2
exit 1
SILLAGE_LIVE_OK\r' "$log"; then
        for ((stop=0; stop<30; stop++)); do
            kill -0 "$vm_pid" 2>/dev/null || break
            sleep 1
        done
        if kill -0 "$vm_pid" 2>/dev/null; then echo 'Extinction de la VM hors délai.' >&2; break; fi
        wait "$vm_pid"
        vm_pid=
        sha256sum --check "$work/witness.sha256" | tee "$log.disks"
        echo 'Disques ext4 et EFI/FAT contenant un témoin inchangés octet pour octet.'
        cat "$log"
        exit 0
    fi
    if grep -qx SILLAGE_CI_FAILED "$log" || ! kill -0 "$vm_pid" 2>/dev/null; then break; fi
    sleep 3
done
cat "$log.qemu" "$log" >&2
echo "Le test Sillage $mode a échoué." >&2
exit 1
SILLAGE_CI_FAILED\r' "$log" || ! kill -0 "$vm_pid" 2>/dev/null; then break; fi
    sleep 3
done
cat "$log.qemu" "$log" >&2
echo "Le test Sillage $mode a échoué." >&2
exit 1
SILLAGE_LIVE_OK\r' "$log"; then
        for ((stop=0; stop<30; stop++)); do
            kill -0 "$vm_pid" 2>/dev/null || break
            sleep 1
        done
        if kill -0 "$vm_pid" 2>/dev/null; then echo 'Extinction de la VM hors délai.' >&2; break; fi
        wait "$vm_pid"
        vm_pid=
        sha256sum --check "$work/witness.sha256" | tee "$log.disks"
        echo 'Disques ext4 et EFI/FAT contenant un témoin inchangés octet pour octet.'
        cat "$log"
        exit 0
    fi
    if grep -qx SILLAGE_CI_FAILED "$log" || ! kill -0 "$vm_pid" 2>/dev/null; then break; fi
    sleep 3
done
cat "$log.qemu" "$log" >&2
echo "Le test Sillage $mode a échoué." >&2
exit 1
