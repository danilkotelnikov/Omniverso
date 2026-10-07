#!/usr/bin/env bash
# Omniverso CPU-node survey. READ-ONLY.
# Writes one file: ~/omniverso-survey/node-survey.txt
# No deletes, no mounts, no installs, no config edits. sudo is used only as "sudo -n"
# (no password prompt) for read-only diagnostics. It never reads ~/.ssh, shell history or env.
# Run:  bash node-survey.sh      (takes 2 to 5 minutes)

set +e
OUTDIR="${OMNI_SURVEY_DIR:-$HOME/omniverso-survey}"
OUT="$OUTDIR/node-survey.txt"
mkdir -p "$OUTDIR"
exec > >(tee "$OUT") 2>&1

sec() { printf '\n===== %s =====\n' "$1"; }
run() { printf '\n$ %s\n' "$*"; timeout "${T:-25}" "$@" 2>&1; }
SUDO=""
if sudo -n true 2>/dev/null; then SUDO="sudo -n"; fi
have() { command -v "$1" >/dev/null 2>&1; }

sec "1. MACHINE"
run hostname
run uname -a
run cat /etc/os-release
run lscpu
run free -h
run uptime
run id
echo "sudo -n works: $([ -n "$SUDO" ] && echo yes || echo 'no (needs password or not allowed)')"
run timedatectl

sec "2. STORAGE"
run lsblk -o NAME,SIZE,TYPE,FSTYPE,LABEL,MOUNTPOINT,MODEL,SERIAL,TRAN
run lsblk -f
run df -hT -x tmpfs -x devtmpfs -x squashfs
run df -i -x tmpfs -x devtmpfs -x squashfs
run findmnt --real
run cat /proc/partitions
run ls -l /dev/disk/by-id
run ls /sys/block
if [ -n "$SUDO" ]; then
  run $SUDO fdisk -l
  run $SUDO blkid
  have nvme && run $SUDO nvme list
  have smartctl && run $SUDO smartctl --scan
fi

sec "2a. STORAGE CONTROLLERS AND DRIVERS (why a disk may be hidden)"
run bash -c "lspci -nn | grep -i -E 'non-volatile|nvme|sata|ahci|raid|volume management|vmd|storage'"
run bash -c "lsmod | grep -E 'nvme|ahci|vmd|raid|libata|megaraid|mpt3sas'"
run bash -c "ls /sys/bus/pci/drivers/vmd 2>&1 | head"
run cat /proc/cmdline
if [ -n "$SUDO" ]; then
  run bash -c "$SUDO dmesg | grep -i -E 'nvme|ata[0-9]|sata|vmd|raid|link (down|up)|timeout|pcie' | tail -80"
else
  run bash -c "journalctl -k --no-pager 2>/dev/null | grep -i -E 'nvme|ata[0-9]|sata|vmd|raid|link (down|up)|timeout|pcie' | tail -80"
fi
if [ -n "$SUDO" ]; then
  echo
  echo "--- PCIe link state of storage devices (LnkCap / LnkSta) ---"
  for dev in $(lspci -D | grep -i -E 'non-volatile|sata|raid|volume management' | cut -d' ' -f1); do
    echo "## $dev"
    $SUDO lspci -vv -s "$dev" 2>/dev/null | grep -E '^[0-9a-f]|LnkCap:|LnkSta:|Kernel driver|Kernel modules'
  done
  if have smartctl; then
    echo
    echo "--- SMART summary per device ---"
    for d in /dev/nvme?n1 /dev/sd? ; do
      [ -e "$d" ] || continue
      echo "## $d"
      $SUDO smartctl -a "$d" 2>/dev/null | grep -i -E 'model|serial|capacity|size|health|temperature|power on|percentage used|media and data|error'
    done
  fi
fi

sec "3. DIRECTORY SIZES (top level only)"
for p in /home/* /mnt/* /data /srv /opt; do
  [ -e "$p" ] || continue
  T=90 run du -xsh "$p"
done

sec "4. TOOLS"
for t in python3 pip3 conda mamba git git-lfs curl wget aria2c rsync tmux screen docker podman apptainer mmseqs foldseek nvidia-smi gcc make zstd pigz jq; do
  if have "$t"; then
    v="$("$t" --version 2>&1 | head -1)"
    printf '%-12s found   %s   (%s)\n' "$t" "$(command -v "$t")" "$v"
  else
    printf '%-12s not found\n' "$t"
  fi
done

sec "5. NETWORK (HTTP status only)"
for u in https://search.rcsb.org https://data.rcsb.org https://zenodo.org https://huggingface.co \
         https://github.com https://media.githubusercontent.com https://ftp.ebi.ac.uk \
         https://alphafold.ebi.ac.uk https://opig.stats.ox.ac.uk https://arxiv.org https://www.biorxiv.org; do
  code="$(curl -sS -o /dev/null -m 20 -w '%{http_code}' "$u" 2>&1 | tail -1)"
  printf '%-40s %s\n' "$u" "$code"
done
echo
echo "--- speed tests (30 MB ranged, output discarded) ---"
curl -sS -m 90 -r 0-29999999 -o /dev/null -w 'zenodo   %{speed_download} bytes/s  http %{http_code}\n' \
  "https://zenodo.org/api/records/22019991/files/splits.tar.gz/content" 2>&1 | tail -2
curl -sS -m 90 -r 0-29999999 -o /dev/null -w 'ebi-ftp  %{speed_download} bytes/s  http %{http_code}\n' \
  "https://ftp.ebi.ac.uk/pub/databases/alphafold/latest/accession_ids.csv" 2>&1 | tail -2
echo
echo "--- rsync port 33444 to RCSB (listing only, 30 s) ---"
have rsync && run timeout 30 rsync --list-only --port=33444 rsync.rcsb.org::

sec "6. THINGS THAT CAN STOP A LONG DOWNLOAD"
run bash -c "ulimit -a"
run bash -c "crontab -l 2>&1 | head -20"
run bash -c "systemctl list-timers --all --no-pager 2>&1 | head -30"
run bash -c "systemctl is-enabled sleep.target suspend.target hibernate.target 2>&1"
run bash -c "ls /etc/tmpfiles.d /usr/lib/tmpfiles.d 2>/dev/null | head -30"
run bash -c "quota -s 2>&1 | head -10"

sec "DONE"
echo "Report saved to: $OUT"
