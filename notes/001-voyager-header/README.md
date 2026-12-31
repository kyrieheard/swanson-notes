# Voyager 1 plasma waves: how a 1,024-byte header changes the strongest frequency bin

**Hector Alvarez · Project Swanson**

Technical note 001 · 31 December 2026 · No peer review · [Version 1.0 on Zenodo](https://doi.org/10.5281/zenodo.25839988)

One extra record changes which frequency looks strongest in a Voyager 1 recording. The spacecraft measured the same signal in both calculations. The difference comes from where the reader starts.

## What changed

For the 48-second interval starting at **20:41:25.777 UTC on 14 September 1993**, we compared the strongest bin between 2,800 and 3,400 Hz.

| Records included | Peak in this band |
| --- | ---: |
| 2–641 · waveform records | **3,078 Hz** |
| 1–641 · also treating engineering data as a waveform | **3,384 Hz** |

The extra record accounts for **61.0%** of the summed power at 3,384 Hz in the second calculation.

## How to avoid it

Read the [PDS3 label](https://pds-ppi.igpp.ucla.edu/volume/VGPW_1001/DATA/P4/V1P4_018/C6198610.LBL) before decoding the [binary file](https://pds-ppi.igpp.ucla.edu/volume/VGPW_1001/DATA/P4/V1P4_018/C6198610.DAT). Record numbers start at one. Here, `^ENGINEERING_TABLE` points to record 1 and `^TIME_SERIES` to record 2. The [format guide](https://pds-ppi.igpp.ucla.edu/volume/VGPW_1001/DOCUMENT/DATATIPS.TXT) explains the layout. Follow each file’s label when adapting a reader to another product.

## Reproduce it

Run [check.py](check.py) in the note folder with Python 3.10 or later. It reads the two original files into memory and verifies their SHA-256 checksums. No packages are required.

```sh
python check.py
```

For offline use, save both original files unchanged in one folder and run `python check.py /path/to/folder`.

For each record we decoded bytes 221–1020 (one-based), high four bits first, subtracted 7.5 from each of 1,600 samples, and applied a symmetric Hamming window. At 28,800 samples per second the Fourier bins are 18 Hz apart. We averaged squared Fourier magnitudes across records at bins 156–188. All 128 distinct waveform payloads occur five times each. We kept all 640 weights in both calculations.

## Scope

We selected an unusually clear example after screening other files. It shows how to test a reader. It cannot estimate how often this happens or establish that any published result changed.

**Data credit.** W. S. Kurth and L. J. Granroth, [Voyager 1 PWS raw waveform data](https://doi.org/10.17189/1519903), NASA Planetary Data System, volume VGPW_1001, product VG1P04C6198610. NASA/JPL-Caltech and the University of Iowa. The DOI identifies the source dataset.

**Methods disclosure.** Project Swanson used AI assistance for the analysis, code and writing. A separate Fourier calculation reproduced both peaks.

## Citation and reuse

Alvarez, H. (2026). *Voyager 1 plasma waves: how a 1,024-byte header changes the strongest frequency bin* (Version 1.0). Project Swanson, Technical note 001. Zenodo. https://doi.org/10.5281/zenodo.25839988

The [archived note and Python script](https://zenodo.org/records/25839988) are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). If this check informs your work, please cite the note. If you use the underlying measurements, please also cite [the NASA dataset](https://doi.org/10.17189/1519903).
