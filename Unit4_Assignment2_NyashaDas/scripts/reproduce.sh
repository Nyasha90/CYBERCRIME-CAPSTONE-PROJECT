#!/bin/bash
# Rebuilds the sample FAT16 image used in the report (needs sleuthkit, dosfstools, mtools)
set -e
export MTOOLS_SKIP_CHECK=1
python3 - <<'P'
t=b"CONFIDENTIAL: Project Falcon budget approved. Account 4421-9987-1102. "
open('secret_old.txt','wb').write((t*200)[:11000])
open('report.txt','wb').write(b"Quarterly report: all systems nominal.\n"*28)
open('notes.txt','wb').write(b"Meeting notes v2. "*300)
P
dd if=/dev/zero of=disk.img bs=1M count=32 status=none
mkfs.vfat -F 16 -s 8 -S 512 -n FORENSIC disk.img
mcopy -i disk.img secret_old.txt ::SECRET.TXT
mdel  -i disk.img ::SECRET.TXT
mcopy -i disk.img report.txt ::REPORT.TXT
mcopy -i disk.img notes.txt ::NOTES.TXT
fls -r -a disk.img; istat disk.img 4; istat disk.img 5
python3 analyze.py   # copy scripts/analyze.py next to disk.img first
