#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""
ZTE Firmware Packager / Header Generator for OpenWrt
"""

import argparse
import datetime
import struct
import sys
import zlib
from pathlib import Path

ZTE_MAGIC1 = bytes.fromhex("99 99 99 99 44 44 44 44 55 55 55 55 aa aa aa aa")
ZTE_MAGIC2 = bytes.fromhex("33 33 33 33 66 66 66 66 99 99 99 99 cc cc cc cc")

HEADER_SIZE = 532
KERNEL_PREFIX_SIZE = 32
FLASH_SLOT1_OFFSET = 0x00700000
FLASH_SLOT1_SIZE = 0x01C00000  # 28 MiB
FLASH_SLOT2_OFFSET = 0x02300000
FLASH_SLOT2_SIZE = 0x01C00000  # 28 MiB
FLASH_TOTAL_SIZE = 0x08000000  # 128 MiB


def crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def create_zte_header(
    kernel_data: bytes,
    rootfs_data: bytes,
    model: str = "ZXHN E2631 V1.0.0",
    version: str = "V1.0.0.7B5.8000",
) -> tuple[bytes, bytes]:
    kernel_size = len(kernel_data)
    rootfs_size = len(rootfs_data)

    kernel_offset = HEADER_SIZE + KERNEL_PREFIX_SIZE
    # Rootfs is aligned to 4 bytes
    rootfs_offset = (kernel_offset + kernel_size + 3) & ~3
    gap_size = rootfs_offset - (kernel_offset + kernel_size)

    payload_size = KERNEL_PREFIX_SIZE + kernel_size + gap_size + rootfs_size

    header = bytearray(HEADER_SIZE)

    # Magic 1
    header[0x00:0x10] = ZTE_MAGIC1
    struct.pack_into("<I", header, 0x1C, 0x00001351)
    struct.pack_into("<I", header, 0x20, 0x00005211)

    # Version string
    ver_bytes = version.encode("ascii")[:31] + b"\0"
    header[0x24 : 0x24 + len(ver_bytes)] = ver_bytes

    struct.pack_into("<I", header, 0x40, 1)
    struct.pack_into("<I", header, 0x44, payload_size)
    struct.pack_into("<I", header, 0x48, kernel_size)
    struct.pack_into("<I", header, 0x4C, kernel_offset)
    struct.pack_into("<I", header, 0x50, crc32(kernel_data))
    struct.pack_into("<I", header, 0x54, rootfs_size)
    struct.pack_into("<I", header, 0x58, rootfs_offset)
    struct.pack_into("<I", header, 0x5C, crc32(rootfs_data))

    # Slot 1 & Slot 2 info
    struct.pack_into("<I", header, 0x60, FLASH_SLOT1_OFFSET)
    struct.pack_into("<I", header, 0x64, FLASH_SLOT1_SIZE)
    struct.pack_into("<I", header, 0x70, FLASH_SLOT2_OFFSET)
    struct.pack_into("<I", header, 0x74, FLASH_SLOT2_SIZE)

    # Model string
    model_bytes = model.encode("ascii")[:47] + b"\0"
    header[0x80 : 0x80 + len(model_bytes)] = model_bytes

    struct.pack_into("<I", header, 0xB0, 1)
    struct.pack_into("<I", header, 0xB4, 1)
    struct.pack_into("<I", header, 0xB8, 0x6E61DFDB)

    ts = datetime.datetime.now().strftime("%Y%m%d%H%M%S").encode("ascii") + b"\0"
    header[0xBC : 0xBC + len(ts)] = ts

    # Flash properties
    for i in range(8):
        header[0xD0 + i] = 0xFF
    struct.pack_into("<I", header, 0xD8, FLASH_TOTAL_SIZE)
    struct.pack_into("<I", header, 0xDC, 0x00010000)

    # Magic 2
    header[0x108:0x118] = ZTE_MAGIC2
    header[0x124:0x12B] = b"V1.0.0\0"

    # Endian/Slot markers
    for i in range(0x1A5, 0x1F0):
        header[i] = 0xFF
    header[0x1CA] = 0x07
    header[0x1CB:0x1D2] = b"\0" * 7

    struct.pack_into("<I", header, 0x1F4, FLASH_SLOT1_OFFSET)
    struct.pack_into("<I", header, 0x1F8, FLASH_SLOT2_OFFSET)
    struct.pack_into("<I", header, 0x1FC, FLASH_SLOT2_OFFSET)
    struct.pack_into("<I", header, 0x200, FLASH_SLOT2_OFFSET + FLASH_SLOT2_SIZE)
    struct.pack_into("<I", header, 0x208, 1)

    # Calculate Header CRC (0..0x20F)
    h_crc = crc32(bytes(header[:0x210]))
    struct.pack_into("<I", header, 0x210, h_crc)

    prefix = bytearray(KERNEL_PREFIX_SIZE)
    prefix[0:4] = b"ZTEK"

    payload = bytes(header) + bytes(prefix) + kernel_data + (b"\0" * gap_size) + rootfs_data
    return bytes(header), payload


def main() -> int:
    parser = argparse.ArgumentParser(description="ZTE Firmware Packager for OpenWrt")
    parser.add_argument("-k", "--kernel", type=Path, required=True, help="uImage kernel file")
    parser.add_argument("-r", "--rootfs", type=Path, required=True, help="rootfs (squashfs) file")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output firmware .bin")
    parser.add_argument("-m", "--model", default="ZXHN E2631 V1.0.0", help="Model name")
    parser.add_argument("-v", "--version", default="V1.0.0.7B5.8000", help="Firmware version")

    args = parser.parse_args()

    kdata = args.kernel.read_bytes()
    rdata = args.rootfs.read_bytes()

    header, image = create_zte_header(kdata, rdata, model=args.model, version=args.version)
    args.output.write_bytes(image)

    print(
        f"[+] Built ZTE firmware {args.output}: size={len(image)} bytes "
        f"(kernel={len(kdata)} B, rootfs={len(rdata)} B)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
