"""Apply Juiced 2 Enhanced v001 to the US PSP release (ULUS10312, 1.02)."""
import argparse
import hashlib
import mmap
import os
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import zlib

SOURCE_SIZE = 1_134_362_624
TARGET_SIZE = 1_469_712_384
SOURCE_HASH = "25baa63243cbcbb0df90a7169e666d46b747d50d39fbaffeb9e56cfe7b772e46"
TARGET_HASH = "639732417a378c0439d2757368efe75f01ec67881141de132c118722d16b3500"
PATCH_HASH = "2dd0319b16c24a3775f3ab64fae404b4f2c13ef02755ced0c920a8e42f8e2b0d"
NAME = "Juiced-2-Enhanced-v001"
PATCH = Path(__file__).resolve().with_name(NAME + ".bps")
WRONG = ("Select a clean US Juiced 2 PSP ISO (ULUS10312, v1.02).\n"
         "Other regions, compressed images and earlier mods are unsupported.")
BAD = "Patch verification failed. Extract a fresh copy of the entire v001 ZIP."
BLOCK = 4 << 20


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(BLOCK), b""):
            h.update(chunk)
    return h.hexdigest()


def select_iso():
    try:
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        try:
            selected = filedialog.askopenfilename(
                title="Juiced 2 Enhanced v001 | Select your original US PSP ISO",
                filetypes=[("PSP disc image", "*.iso"), ("All files", "*.*")])
        finally:
            root.destroy()
    except Exception as err:
        raise ValueError("File picker unavailable. Pass the ISO path to Install.py "
                         "or drag the ISO onto Install.cmd on Windows.") from err
    return Path(selected) if selected else None


def apply_bps(source, patch, target):
    """Apply the checksummed BPS1 stream. Never execute anything from the patch."""
    end = len(patch) - 12
    if end < 7 or patch[:4] != b"BPS1":
        raise ValueError(BAD)
    src_crc, dst_crc, crc = struct.unpack_from("<III", patch, end)
    if crc != zlib.crc32(memoryview(patch)[:-4]) or src_crc != zlib.crc32(source):
        raise ValueError(BAD)
    cursor = 4

    def number():
        nonlocal cursor
        value, step = 0, 1
        while cursor < end and step <= 1 << 56:
            v = patch[cursor]
            cursor += 1
            value += (v & 127) * step
            if v & 128:
                return value
            step <<= 7
            value += step
        raise ValueError(BAD)

    if number() != len(source) or number() != len(target):
        raise ValueError(BAD)
    metadata = number()
    cursor += metadata
    out = 0
    relative = [0, 0]
    next_status = 10
    while cursor < end:
        code = number()
        mode, count = code & 3, (code >> 2) + 1
        finish = out + count
        if finish > len(target):
            raise ValueError(BAD)
        if mode == 0:
            data, pos, limit = source, out, len(source)
        elif mode == 1:
            data, pos, limit = patch, cursor, end
            cursor += count
        else:
            shift = number()
            pos = relative[mode - 2] + (-(shift >> 1) if shift & 1 else shift >> 1)
            relative[mode - 2] = pos + count
            data, limit = (source, len(source)) if mode == 2 else (target, out)
        if pos < 0 or pos >= limit or (mode != 3 and pos + count > limit):
            raise ValueError(BAD)
        # A target copy may repeat a pattern beyond the bytes already written.
        if mode == 3 and pos + count > out:
            period = out - pos
            step = max(period, (BLOCK // period) * period)
            seed = target[pos:out]
            block = (seed * ((min(step, count) + period - 1) // period))[:min(step, count)]
            while out < finish:
                n = min(len(block), finish - out)
                target[out:out+n] = block[:n]
                out += n
        elif count <= BLOCK:
            target[out:finish] = data[pos:pos+count]
        else:
            for offset in range(0, count, BLOCK):
                n = min(BLOCK, count - offset)
                target[out+offset:out+offset+n] = data[pos+offset:pos+offset+n]
        out = finish
        if out * 100 >= next_status * len(target):
            print(f"  {next_status}%", flush=True)
            next_status += 10
    if cursor != end or out != len(target) or zlib.crc32(target) != dst_crc:
        raise ValueError(BAD)


def install(source, output=None, check=False):
    if not source.is_file() or source.stat().st_size not in (SOURCE_SIZE, TARGET_SIZE):
        raise ValueError(WRONG)
    print("Checking your ISO...", flush=True)
    digest = sha256(source)
    if digest == TARGET_HASH:
        print("Verified. This ISO already matches Juiced 2 Enhanced v001.")
        return
    if digest != SOURCE_HASH:
        raise ValueError(WRONG + "\nSelected SHA-256  " + digest)
    print("Verified US v1.02. Checking the patch...", flush=True)
    if not PATCH.is_file() or sha256(PATCH) != PATCH_HASH:
        raise ValueError(BAD)
    if check:
        print("Verified. This ISO and patch are ready to use. No files changed.")
        return
    if sys.maxsize < 2**32:
        raise ValueError("Use 64-bit Python to build the ISO.")
    dest = output or source.with_name(NAME + ".iso")
    if dest.suffix.lower() != ".iso":
        raise ValueError("Use an output filename ending in .iso.")
    if dest.exists() or dest.is_symlink():
        if dest.is_file() and dest.stat().st_size == TARGET_SIZE and sha256(dest) == TARGET_HASH:
            print("Verified an existing v001 ISO at", dest.resolve())
            return
        raise ValueError("Output already exists. Pick a different name. No files changed.")
    if shutil.disk_usage(str(dest.parent)).free < TARGET_SIZE + (32 << 20):
        raise ValueError("Allow at least 1.6 GB free in the output folder.")
    with tempfile.TemporaryDirectory(prefix=".j2-", dir=str(dest.parent)) as scratch:
        temp = Path(scratch) / "building.iso"
        print("Building Juiced 2 Enhanced v001...", flush=True)
        with source.open("rb") as f, PATCH.open("rb") as p, temp.open("x+b") as w:
            w.truncate(TARGET_SIZE)
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as original, \
                 mmap.mmap(p.fileno(), 0, access=mmap.ACCESS_READ) as delta, \
                 mmap.mmap(w.fileno(), 0, access=mmap.ACCESS_WRITE) as new:
                apply_bps(original, delta, new)
                new.flush()
            w.flush()
            os.fsync(w.fileno())
        print("Verifying the finished ISO...", flush=True)
        if temp.stat().st_size != TARGET_SIZE or sha256(temp) != TARGET_HASH:
            raise ValueError("The output did not match v001. The temporary copy was discarded.")
        # Both operations refuse to replace a file created during installation.
        if os.name == "nt":
            os.rename(temp, dest)
        else:
            try:
                os.link(temp, dest)
            except FileExistsError:
                raise ValueError("Output appeared during installation. Choose a different name.")
            except OSError as err:
                raise ValueError("Choose a local computer drive that supports hard links.") from err
    print("Verified. Copy the new ISO to your PSP's ISO folder.")
    print(dest.resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iso", nargs="?", type=Path, help="Your original US PSP ISO")
    parser.add_argument("output", nargs="?", type=Path, help="Optional new ISO path")
    parser.add_argument("--check", action="store_true", help="Check compatibility without creating an ISO")
    args = parser.parse_args()
    source = args.iso or select_iso()
    if source is None:
        print("Cancelled. No files changed.")
    else:
        install(source, args.output, args.check)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Cancelled.")
    except (ValueError, OSError, OverflowError, struct.error, MemoryError) as error:
        sys.exit("Installation stopped. " + (str(error) or "Insufficient memory."))
