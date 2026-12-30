#!/usr/bin/env python3
"""Entrypoint sandbox make.fun untuk entri gambar Kortopi.

Menyalin entry.png (satu gambar final) ke /output/entry.png setelah
validasi tanda tangan PNG dan batas ukuran gate (maks 1 MiB).
Tidak ada jaringan atau kredensial di file ini.
"""
import os
import shutil
import struct

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_DIMENSION = 1024


def find_source():
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in ("/bot/entry.png", "entry.png",
                      os.path.join(here, "entry.png")):
        if os.path.isfile(candidate):
            return candidate
    return None


def main():
    src = find_source()
    if src is None:
        raise SystemExit("entry.png tidak ditemukan")
    size = os.path.getsize(src)
    if size <= 0 or size > MAX_BYTES:
        raise SystemExit(f"entry.png harus 1..{MAX_BYTES} byte, dapat {size}")
    with open(src, "rb") as f:
        header = f.read(24)
    if header[:len(PNG_SIGNATURE)] != PNG_SIGNATURE:
        raise SystemExit("entry.png bukan PNG yang valid")
    if header[12:16] != b"IHDR":
        raise SystemExit("entry.png tidak punya chunk IHDR")
    width, height = struct.unpack(">II", header[16:24])
    if not (0 < width <= MAX_DIMENSION and 0 < height <= MAX_DIMENSION):
        raise SystemExit(
            f"entry.png harus maks {MAX_DIMENSION}x{MAX_DIMENSION}, "
            f"dapat {width}x{height}")
    os.makedirs("/output", exist_ok=True)
    tmp = "/output/entry.png.tmp"
    shutil.copyfile(src, tmp)
    fd = os.open(tmp, os.O_RDWR)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    if os.path.getsize(tmp) != size:
        raise SystemExit("Salinan entry.png tidak lengkap")
    os.replace(tmp, "/output/entry.png")


if __name__ == "__main__":
    main()
