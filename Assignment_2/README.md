# Assignment 2 - MemLabs Memory Forensics (Labs 1-5)

**SWS405 Digital Forensics** | Tandin Wangchuk (02230304) | Tutor: Pema Thinley | Autumn 2026

Memory forensics on the five compulsory MemLabs Windows memory images using Volatility 2.6.1. All 10 flags were recovered. Lab 6 (optional bonus) was not attempted.

## Start here

- **[Report.md](Report.md)** - the full report: flags, investigation log, forensic reasoning and screenshots for every lab
- **[Investigation_Log.md](Investigation_Log.md)** - every command in the order it was run, with times and exit codes
- [instruction.md](instruction.md) - the assignment brief

## Results

| Lab | Name | Flags |
|---|---|---|
| 1 | Beginner's Luck | `flag{th1s_1s_th3_1st_st4g3!!}`, `flag{G00d_BoY_good_girL}`, `flag{w3ll_3rd_stage_was_easy}` |
| 2 | A New World | `flag{w3lc0m3_T0_$T4g3_!_Of_L4B_2}`, `flag{w0w_th1s_1s_Th3_SeC0nD_ST4g3_!!}`, `flag{oK_So_Now_St4g3_3_is_DoNE!!}` |
| 3 | The Evil's Den | `inctf{0n3_h4lf_1s_n0t_3n0ugh}` |
| 4 | Obsession | `inctf{1_is_n0t_EQu4l_7o_2_bUt_th1s_d0s3nt_m4ke_s3ns3}` |
| 5 | Black Tuesday | `flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}`, `flag{W1th_th1s_$taGe_2_1s_c0mPL3T3_!!}` |

## Folder contents

| Path | What it holds |
|---|---|
| `Report.md` | Main report (Markdown). `Report.html` / `Report.pdf` are the same report in other formats |
| `Investigation_Log.md` | Command log for all five labs |
| `screenshots/labN/NN.png` | Labelled screenshot of each step (Figure N.NN in the report) |
| `evidence/labN/NN.txt` | Full output of each command, with start time, duration and exit code |
| `evidence/image_hashes.txt` | MD5 and SHA-256 of the five memory images |
| `work/labN/` | Files recovered from memory: archives, flag images, KeePass database, process dump |
| `tools/` | Scripts used: `evidence.py` (runs steps, saves output, makes screenshots), `build_report.py`, `find_canvas.py`, `render_canvas.py`, `reverse_evilscript.py`, `mft_data.py` |

## Tools used

Kali Linux, Volatility 2.6.1 (run in Docker), community plugins from `github.com/superponible/volatility-plugins` (`chromehistory`), keepassxc-cli, 7-Zip, unrar, unzip, steghide, exiftool, Python 3 (Pillow, NumPy).

## How to re-run

The memory images (about 1 GB each) are not in this folder. They are expected at `~/memlabs/LabN/MemoryDump_LabN.raw`, downloaded from [github.com/stuxnet999/MemLabs](https://github.com/stuxnet999/MemLabs).

```bash
cd Assignment_2
python3 tools/evidence.py 1 2 3 4 5     # run every step, save output and screenshots
python3 tools/evidence.py 1:07,17       # re-run selected steps of one lab
python3 tools/build_report.py           # rebuild Report.md, Report.html and Investigation_Log.md
```

Note: `work/lab1/2424.dmp` (the mspaint process dump, 255 MB) is not in the repository because it is too large for GitHub. Re-create it with step 1:14 (`volatility ... memdump -p 2424`). The rendered drawing `work/lab1/mspaint_canvas.png` is included.
