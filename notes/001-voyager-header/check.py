"""Reproduce Project Swanson note 001. Python 3.10+, standard library only."""

import cmath
import hashlib
import math
import re
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

BASE = "https://pds-ppi.igpp.ucla.edu/volume/VGPW_1001/DATA/P4/V1P4_018/"
CHECKSUMS = {
    "C6198610.DAT": "4071ae894ee7bb247614758253e3552476a1372cd20993964f7d5d24a96ccad4",
    "C6198610.LBL": "0edd122488b0df1e3fbdeb19c6556761518330a470fe5b05afe8de113336ecc2",
}
N = 1600
STEP_HZ = 28800 // N
BINS = range(math.ceil(2800 / STEP_HZ), math.floor(3400 / STEP_HZ) + 1)


def load(name, directory):
    if directory is None:
        for attempt in range(2):
            try:
                with urlopen(BASE + name, timeout=60) as stream:
                    data = stream.read(700000)
                break
            except OSError as error:
                if attempt:
                    raise SystemExit(f"Cannot read {name}: {error}. Try the offline option in the note.")
    else:
        data = (directory / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != CHECKSUMS[name]:
        raise ValueError(f"{name} differs from the archived bytes. Check the edition and line endings.")
    return data


def power(payload, kernels):
    # hex() yields the high four bits first. Each digit represents one sample.
    samples = [int(digit, 16) - 7.5 for digit in payload.hex()]
    return [abs(sum(x * w for x, w in zip(samples, row))) ** 2 / N for row in kernels]


def compare(data, label):
    for field, record in ((b"ENGINEERING_TABLE", 1), (b"TIME_SERIES", 2)):
        pointer = re.search(rb'\^' + field + rb'\s*=\s*\("C6198610.DAT",\s*(\d+)\)', label)
        if not pointer or int(pointer[1]) != record:
            raise ValueError(f"Unexpected pointer for {field!r}")
    if len(data) != 641 * 1024:
        raise ValueError("Unexpected file length")
    # Take the same byte positions from each block, setting record 1 aside.
    first, *rows = [data[i + 220:i + 1020] for i in range(0, len(data), 1024)]
    counts = Counter(rows)
    if len(counts) != 128 or set(counts.values()) != {5}:
        raise ValueError("Unexpected payload repetitions")

    window = [0.54 - 0.46 * math.cos(math.tau * n / (N - 1)) for n in range(N)]
    kernels = [[w * cmath.exp(-1j * math.tau * k * n / N)
                for n, w in enumerate(window)] for k in BINS]
    # Compute each distinct waveform once, retaining all 640 stored weights.
    totals = [0.0] * len(BINS)
    for payload, weight in counts.items():
        for i, p in enumerate(power(payload, kernels)):
            totals[i] += weight * p
    header = power(first, kernels)
    clean = [s / len(rows) for s in totals]
    mixed = [(s + h) / (len(rows) + 1) for s, h in zip(totals, header)]
    a, b = clean.index(max(clean)), mixed.index(max(mixed))
    peaks = BINS[a] * STEP_HZ, BINS[b] * STEP_HZ
    fraction = header[b] / (totals[b] + header[b])
    return peaks, fraction


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path,
                        help="Folder with both originals. Omit to read them from NASA PDS.")
    folder = parser.parse_args().folder
    peaks, share = compare(load("C6198610.DAT", folder), load("C6198610.LBL", folder))
    print(f"Records 2-641: {peaks[0]} Hz")
    print(f"Records 1-641: {peaks[1]} Hz")
    print(f"Header contribution at {peaks[1]} Hz: {share:.1%}")
    if peaks != (3078, 3384) or round(share * 100) != 61:
        raise SystemExit("The calculation did not reproduce the note.")


if __name__ == "__main__":
    main()
