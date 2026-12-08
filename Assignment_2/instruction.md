# SWS405 DIGITAL FORENSICS

**Royal University of Bhutan**
**College of Science and Technology**
Rinchending: Bhutan
Software Engineering Programme

## ASSIGNMENT 2

*MemLabs Memory Forensics Challenge — Labs 1 to 6*

- **Semester:** Autumn Semester 2026
- **Module:** SWS405 – Digital Forensics
- **Module Tutor:** Pema Thinley
- **Total Marks:** 10
- **Submission:** Individual Assignment

---

## Instructions

1. Attempt Labs 1–5 (compulsory, 10 marks). Lab 6 is an OPTIONAL bonus worth up to 2 extra marks — see the warning in that section before attempting it.

### What Is MemLabs, and Why This Assignment Uses It

MemLabs ([github.com/stuxnet999/MemLabs](https://github.com/stuxnet999/MemLabs)) is a free, open, educational set of CTF-style memory forensics challenges built entirely on Windows memory images. It requires no registration, no purchase, and no special hardware — only free, open-source tools. Each lab is a single memory dump; your job is to use the plugins covered in your Volatility notes (`imageinfo`, `pslist`, `pstree`, `cmdscan`, `envars`, `filescan`, `dumpfiles`, `hashdump`, `mftparser`, and a few browser/history plugins) to reconstruct what the fictional user was doing and recover one or more hidden "flags" — short strings in the form `flag{...}` or `inctf{...}` that prove you found the evidence.

This assignment is **NOT** asking you to just find flags. Each lab section below asks you to also explain, in your own words, which forensic principle each technique demonstrates — the same discipline you practiced in your Volatility notes.

---

## Part A — Installation & Setup (Do This Once)

These challenges were built for Volatility 2 (they rely on Windows profiles like `Win7SP1x64`, which Volatility 2 uses directly). Follow Option A first. Volatility 3 usually cannot auto-detect these older images reliably, so it is listed only as a fallback.

### Step 1 — Get a Linux Environment

Use Kali Linux (VM, live USB, or WSL) as recommended by the MemLabs README. Ubuntu/Debian also work. macOS works but some package names differ slightly.

### Step 2 — Install Volatility 2 and Core Tools (Option A — Recommended)

```bash
sudo apt update
sudo apt install -y python volatility ghex steghide unrar gimp git unzip
```

This mirrors the official MemLabs `setup.sh` script plus a few extras (unrar, gimp, git, unzip) you will need for specific labs below. On recent Kali releases the `volatility` apt package already bundles everything Volatility 2 needs to run as the `vol.py` / `volatility` command.

Verify it works:

```bash
volatility --info | head -20
```

> 🛠 If `apt install volatility` is not available on your distribution, use Option B below instead — do not spend more than 15 minutes fighting the apt package before switching.

### Step 2 (Fallback) — Install Volatility 2 from Source (Option B)

```bash
sudo apt install -y python2 git
git clone https://github.com/volatilityfoundation/volatility.git
cd volatility
python2 vol.py --info | head -20
```

From here, every command in this assignment that starts with `volatility` should instead start with `python2 vol.py` (run from inside the cloned volatility folder, or add it to your PATH).

### Step 3 — Get the Community Plugin Pack (Needed for Labs 2 and 6)

The standard Volatility 2 install does not include the `chromehistory` plugin used in Labs 2 and 6. Clone the well-known community plugin repository:

```bash
git clone https://github.com/superponible/volatility-plugins.git
```

Then add `--plugins=/full/path/to/volatility-plugins` to any command that needs a plugin from this pack, for example:

```bash
volatility --plugins=/home/kali/volatility-plugins -f MemoryDump_LabX.raw --profile=<profile> chromehistory
```

### Step 4 — Download the Lab Files

- Open <https://github.com/stuxnet999/MemLabs> in your browser (this page cannot be scraped automatically, so open it yourself).
- Click into each Lab 1–5 folder. Each folder's own README gives the lab's short story/description and a download link (Google Drive or Mega).
- Download and, if needed, extract each lab's archive (`.7z` or `.zip`) into its own folder, e.g. `~/memlabs/Lab1/`, `~/memlabs/Lab2/`, etc. Install 7-Zip if needed: `sudo apt install p7zip-full`, then `7z x <file>.7z`.
- You should end up with one `.raw` memory image per lab, e.g. `MemoryDump_Lab1.raw`.

### Step 5 — Identify the Windows Profile for Each Image

```bash
volatility -f MemoryDump_LabX.raw imageinfo
```

This suggests one or more profiles (e.g. `Win7SP1x64`). Use the first suggested profile for every subsequent command on that image. If `imageinfo` is slow, `kdbgscan` gives the same information with more certainty but takes longer — either is acceptable.

---

## Part B — General Investigation Workflow (Applies to Every Lab)

Do not jump straight to searching for the flag. For every lab, work through this checklist and record what each step showed you, even if it led nowhere — a documented dead end is still good forensic practice and earns credit in your investigation log.

1. **Scope the image**
   `volatility -f <image> --profile=<p> imageinfo`, then `pslist` and `pstree`. What OS, and what processes are running or were running?
2. **Check command-line activity**
   `cmdscan` and `consoles` — was anything typed into a terminal? Encoded or unusual strings?
3. **Check environment variables**
   `envars` — sometimes a custom variable (a password, a note, a flag fragment) is hiding here.
4. **Search files in memory**
   `filescan`, then grep the output for interesting extensions or names (`.txt`, `.rar`, `.zip`, `.kdbx`, `.jpg`, `.png`). Use `dumpfiles -Q <offset> -D .` to extract anything interesting.
5. **Check credentials**
   `hashdump` can recover Windows account password hashes directly from memory — useful whenever an archive or account seems to need "the user's password."
6. **Check deleted/residual data**
   If a file you expect is missing or was deleted, `mftparser` can sometimes recover its content directly from Master File Table records still resident in memory, even when `dumpfiles` cannot produce the file.
7. **Check browser artifacts**
   `iehistory` (built-in) or `chromehistory` (needs the plugin pack from Part A, Step 3) can reveal URLs, downloads, or search terms the user visited.
8. **Correlate and conclude**
   Once you have a flag or a password, write one sentence connecting the evidence: which plugin, which artifact, what it proved.

---

## Part C — The Labs (10 Marks)

### Overview of Marks

| Lab | Difficulty | Marks |
|---|---|---|
| Lab 1 — Beginner's Luck | Easy | 2 |
| Lab 2 — A New World | Easy | 2 |
| Lab 3 — The Evil's Den | Easy–Medium | 2 |
| Lab 4 — Obsession | Medium | 2 |
| Lab 5 — Black Tuesday | Medium–Hard | 2 |
| **Total (core)** | | **10** |

### Per-Lab Marking Breakdown

(Applied to each of Labs 1–5, and to Lab 6 if attempted.)

| Criteria | Marks | What is Expected |
|---|---|---|
| Correct flag(s) + evidence | ~40% | The flag(s) for the lab, each backed by a labeled screenshot of the actual Volatility/tool output that produced it. |
| Investigation log | ~35% | The actual sequence of commands you ran (including dead ends), showing a real investigation rather than a copied solution. |
| Forensic reasoning | ~25% | A short paragraph per lab explaining, in your own words, WHY each plugin/technique revealed what it did. |

---

### Lab 1 — Beginner's Luck

*Difficulty: Easy | Marks: 2*

A relative's computer crashed while she was in the middle of several tasks. Your job is to recover her important files from the memory dump and reconstruct what she was doing at the time of the crash. This lab contains **THREE** flags.

#### Investigation Guidance (not a full solution — you must still do the work)

1. Identify the Windows profile and list the running processes. Which processes look like they belong to normal use, and which look like forensic/incident tools rather than the user's own activity?
2. At least one process's terminal history contains an encoded string. Identify which plugin surfaces terminal/console history, and decode what you find.
3. One running application is an archive manager. Locate the archive it had open, extract it from memory, and determine what credential is needed to open it — recall that Windows stores account password hashes that Volatility can recover directly.
4. The scenario mentions the user was "trying to draw something." Identify the relevant process, and investigate what happens when you dump its process memory directly (rather than looking for a file) and search the raw dump for image-file signatures/strings.

#### What to Submit for This Lab

- The 3 flags, each with a labeled screenshot of the command/output that revealed it
- Your investigation log (the real command sequence you ran, including anything that didn't work)
- A short paragraph (3–5 sentences) explaining, for at least 2 of the 3 flags, why the plugin you used was the right tool

---

### Lab 2 — A New World

*Difficulty: Easy | Marks: 2*

A Windows 7 memory image with an active password manager and browser session. This lab contains **THREE** flags, and one of them requires a flag you already found in Lab 1.

#### Investigation Guidance (not a full solution — you must still do the work)

1. Identify the profile and running processes. Two applications stand out: one manages a browsing session, the other manages passwords. Investigate each separately.
2. Check environment variables early — something is encoded there.
3. Password managers typically store credentials in a database file with a distinctive extension. Locate and extract it. Its own "master password" will not be sitting next to it in plain text — think about what other memory artifact from Part B's checklist could reveal it, and where a deleted/recovered record inside the password database (check anything resembling a "Recycle Bin" entry) might hide a flag.
4. You will need the community plugin pack (Part A, Step 3) to read browser history. Somewhere in that history is a link to an external file-sharing service. Once you retrieve the file it points to, it is protected — the instructions bundled with it tell you exactly how to derive the password from a flag you already hold from a previous lab, and what hash function and case (upper/lower) to use.

#### What to Submit for This Lab

- The 3 flags, each with a labeled screenshot
- Your investigation log
- A short paragraph explaining how you derived the password for the final archive from a previous lab's flag, including the exact transformation (hash function + case) you applied

---

### Lab 3 — The Evil's Den

*Difficulty: Easy–Medium | Marks: 2*

A malicious script has encrypted a secret piece of information on this system. This lab has **ONE** flag, split into two halves — you need the first half to unlock the second.

> 🛠 Requires `steghide`, already installed in Part A, Step 2: `sudo apt install steghide`

#### Investigation Guidance (not a full solution — you must still do the work)

1. Identify a text-editing process that was in use. Its command-line history should point you to two suspicious files — a script and its output. Extract both.
2. Read the script carefully rather than just running it — understand what transformation(s) it applies to its input (look for encoding/XOR-style operations) so you can explain the logic in your report, then reverse it (by hand, or with a short script of your own) on the output file to recover the first half of the flag.
3. The task hints that steganography is involved. Search memory for image files with extensions associated with photos, and identify one file whose name looks out of place compared to the others.
4. Steghide requires a passphrase to extract hidden data. What is the natural passphrase to try, given what Note-2 in the lab's own description tells you about the two halves?

#### What to Submit for This Lab

- The complete flag (both halves, correctly joined) with a labeled screenshot of the steghide extraction
- A short explanation (in your own words, or your own reversing script) of exactly what transformation the malicious script applied and how you reversed it
- Your investigation log

---

### Lab 4 — Obsession

*Difficulty: Medium | Marks: 2*

A Windows 7 memory image with several desktop files, at least one of which has been deleted. This lab has **ONE** flag.

#### Investigation Guidance (not a full solution — you must still do the work)

1. List files on the Desktop. You will find at least one image file that looks suspicious and a text file that looks important — investigate the image file with basic steganography tools first, expecting it to be a deliberate distraction, and note in your report why a dead end still counts as a documented investigative step.
2. Attempt to dump the important text file the normal way. If it fails or produces nothing useful, consider why — what does it mean, forensically, if a file still shows up in a file listing but cannot be extracted by the normal file-dumping plugin?
3. Investigate the NTFS Master File Table (MFT) directly. A dedicated plugin can parse MFT records still resident in memory and may show you file content or filename fragments even after the file object itself is gone. Search its output for the filename you are missing.

#### What to Submit for This Lab

- The flag, with a labeled screenshot of the MFT-based recovery
- A short paragraph explaining why `dumpfiles` failed here but the MFT-parsing approach succeeded — this is the core forensic concept this lab is testing
- Your investigation log, including the steganography dead-end and why you moved on from it

---

### Lab 5 — Black Tuesday

*Difficulty: Medium–Hard | Marks: 2*

A Windows 7 memory image where an archive manager was in use. This lab has **TWO** flags — the first is required to unlock the second.

> 🛠 Requires an unrar/rar utility, already installed in Part A, Step 2: `sudo apt install unrar`

#### Investigation Guidance (not a full solution — you must still do the work)

1. List running processes. One is an archive manager — locate the archive it had open in memory and extract it. It will ask for a password immediately; do not brute-force it.
2. Nothing in the process list looks suspicious on its own, so widen your search to browser history — but this system uses a different browser type than the one you investigated in Lab 2, so you will need the matching built-in history plugin rather than the community one.
3. Somewhere in that browsing history is a filename that is unusually long and looks encoded rather than descriptive. Decode it.
4. Use the decoded string as the password for the archive from step 1 to reveal the second flag.

#### What to Submit for This Lab

- Both flags, each with a labeled screenshot
- Your investigation log
- One sentence naming the specific browser-history plugin you used and why it was the correct choice for this browser (as opposed to the one from Lab 2)

For your reference: <https://www.youtube.com/watch?v=6jWfP7h8K-o>

---

*— END OF ASSIGNMENT —*

*SWS405 Digital Forensics │ Assignment 2 │ Autumn Semester 2026 │ CST, Phuentsholing*