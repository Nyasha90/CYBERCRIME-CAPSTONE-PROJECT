# Comparative Study of Forensic Tools and Slack Space Analysis

**Course:** Digital Forensics, Unit 4, Assignment 2
**Author:** Nyasha Das

## Overview

This project compares how three widely used digital forensic tools handle **slack space**, and demonstrates slack recovery on a sample file system.

Slack space is the unused tail of the last cluster allocated to a file. It has two parts:

- **RAM slack:** the bytes between the end of the file and the end of its last sector.
- **Drive slack:** the remaining whole sectors up to the end of the cluster.

These bytes can retain fragments of earlier, often deleted, files, which makes slack space a valuable source of evidence.

## Report

The full report is in [`Unit4_Assignment2_NyashaDas.pdf`](Unit4_Assignment2_NyashaDas.pdf) (4 pages). It covers:

1. Introduction to slack space and its forensic relevance
2. Side-by-side comparison of **Autopsy / The Sleuth Kit**, **FTK / FTK Imager** and **EnCase** (interface, slack visibility, extraction, search, automation, reporting, strengths and weaknesses)
3. Method for the slack space analysis
4. Findings, with screenshots and a slack map
5. Tool performance comments
6. Conclusion

## Key results

A 32 MiB FAT16 test image (512-byte sectors, 4096-byte clusters) was used. A file containing recognisable text was written and deleted, then two new files reused its clusters.

| File | Logical size | Allocated | Slack | RAM slack | Drive slack | Slack with residual data |
|---|---|---|---|---|---|---|
| REPORT.TXT | 1,092 B | 4,096 B | 3,004 B | 444 B | 2,560 B | 3,004 B (100%) |
| NOTES.TXT | 5,400 B | 8,192 B | 2,792 B | 232 B | 2,560 B | 1,504 B (53.9%) |
| **Total** | 6,492 B | 12,288 B | 5,796 B (47.2% of allocation) | 676 B | 5,120 B | 4,508 B |

- Slack made up 47.2% of the space allocated to the two files.
- The deleted file no longer appeared in the directory listing, but its text was recovered from the slack of the files that reused its clusters.

![Slack map](evidence/fig_slackmap.png)

## Repository structure

```
.
├── README.md
├── Unit4_Assignment2_NyashaDas.pdf     # submitted report
├── evidence/
│   ├── fig_slackmap.png                # slack map of the clusters in use
│   ├── shot1.png                       # fsstat output
│   ├── shot2.png                       # fls / istat output
│   ├── shot3.png                       # slack extraction (icat -s, hex view)
│   └── t1.txt, t2.txt, t3.txt          # raw command output behind the screenshots
└── scripts/
    ├── reproduce.sh                    # rebuilds the test image and runs the analysis
    └── analyze.py                      # measures RAM slack, drive slack and residual data
```

## How to reproduce

Tested on Ubuntu 24.04 with The Sleuth Kit 4.12.1.

```bash
# 1. Install the tools
sudo apt install sleuthkit dosfstools mtools

# 2. Run from the scripts folder (creates disk.img there and analyzes it)
cd scripts
bash reproduce.sh
```

`reproduce.sh` creates `disk.img`, performs the write, delete and rewrite sequence, lists the files with `fls` and `istat`, and runs `analyze.py`, which extracts each file plus its slack with `icat -s` and reports the totals.

Useful commands for manual inspection:

```bash
fls -r -a disk.img             # list files
istat disk.img 4               # metadata and sectors of a file
icat -s disk.img 5 > out.bin   # file content plus slack
xxd -s 5376 -l 80 out.bin      # hex view past end of file
```

## Notes and limitations

- The practical analysis uses the Sleuth Kit command line. FTK Imager exposes the same bytes in its hex view.
- RAM slack held old data in this test because `mtools` does not zero-pad the last sector. Modern Windows normally zero-fills it, so real RAM slack may be empty while drive slack would still hold residue.
- The tool comparison is based on vendor documentation and commonly reported behaviour. Features vary by version and licence.

## Tools used

The Sleuth Kit, dosfstools (`mkfs.vfat`), mtools, Python 3, matplotlib, ReportLab.
