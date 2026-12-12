"""Build the optional Juiced 2 file list on the same PSP storage as your MP3s."""
import argparse
import ctypes
import os
from pathlib import Path
import struct
import tempfile

RECORD = struct.Struct('<B13s13s256s')


def fat_components(path):
    # Ask the mounted FAT volume for the real aliases. A guessed ~1 can
    # designate a different song or folder when several names share a prefix.
    if os.name != 'nt':
        return b'', b''
    from ctypes import wintypes
    get_short = ctypes.WinDLL('kernel32', use_last_error=True).GetShortPathNameW
    get_short.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    get_short.restype = wintypes.DWORD
    buf = ctypes.create_unicode_buffer(32768)
    n = get_short(str(path), buf, len(buf))
    if not 0 < n < len(buf):
        return b'', b''
    short = Path(buf.value)

    def ascii_alias(name):
        try:
            raw = name.encode('ascii')
        except UnicodeEncodeError:
            return b''
        return raw if 0 < len(raw) <= 12 and ' ' not in name else b''

    return ascii_alias(short.parent.name), ascii_alias(short.name)


def write_index(folder):
    folder = folder.resolve(strict=True)
    if not folder.is_dir() or folder.name.casefold() != 'juiced 2 radio' or folder.parent.name.casefold() != 'music':
        raise ValueError('Select the Juiced 2 Radio folder inside MUSIC on the connected PSP.')
    legacy = folder.parent.parent.name.casefold() == 'psp'
    root = folder.parents[2 if legacy else 1]
    psp = folder.parent.parent if legacy else root / 'PSP'
    if not psp.is_dir():
        raise ValueError('The PSP folder must already exist on the same storage device.')
    songs = sorted((p for p in folder.iterdir() if p.is_file() and p.suffix.casefold()=='.mp3'),
                   key=lambda p: p.name.casefold())
    records = []
    for p in songs:
        name = p.name.encode('utf-8')
        folder_alias, file_alias = fat_components(p)
        if len(name)>255:
            if not file_alias:
                raise ValueError(f'Filename is too long to index: {p.name}')
            name = file_alias
        records.append(RECORD.pack(legacy, folder_alias, file_alias, name))
    dest = psp / 'J2RADIO.IDX'
    with tempfile.NamedTemporaryFile(dir=psp, prefix='J2RADIO-', suffix='.tmp', delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(b'J2RADIO1')
            f.writelines(records)
            f.flush()
            os.fsync(f.fileno())
        except OSError:
            f.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        temp.replace(dest)
    finally:
        temp.unlink(missing_ok=True)
    return len(records),dest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,help='the actual Juiced 2 Radio folder on the PSP')
    args=parser.parse_args()
    try:
        count,dest=write_index(args.folder)
    except (OSError,ValueError) as error:
        parser.exit(1,f'{error}\n')
    print(f'Indexed {count} MP3 file(s) in {dest}')
