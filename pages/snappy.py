"""Raw Snappy and iWork's small custom framing.

iWork uses blocks consisting of byte 0 followed by a 24-bit little-endian
compressed length and a raw (not standard framed-stream) Snappy block.
"""

from __future__ import annotations


class SnappyError(ValueError):
    pass


def _read_varint(data: bytes, pos: int = 0) -> tuple[int, int]:
    value = 0
    shift = 0
    while pos < len(data) and shift < 35:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7
    raise SnappyError("invalid Snappy length varint")


def _varint(value: int) -> bytes:
    out = bytearray()
    while value >= 0x80:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def decompress_raw(data: bytes) -> bytes:
    expected, pos = _read_varint(data)
    out = bytearray()
    while pos < len(data):
        if len(out) > expected: raise SnappyError("Incorrect block length")
        tag = data[pos]
        pos += 1
        kind = tag & 3
        if kind == 0:
            n = tag >> 2
            if n < 60:
                length = n + 1
            else:
                width = n - 59
                if width > 4 or pos + width > len(data):
                    raise SnappyError("invalid literal length")
                length = int.from_bytes(data[pos : pos + width], "little") + 1
                pos += width
            if pos + length > len(data):
                raise SnappyError("truncated literal")
            out += data[pos : pos + length]
            pos += length
            continue

        if kind == 1:
            if pos >= len(data):
                raise SnappyError("truncated COPY_1")
            length = ((tag >> 2) & 7) + 4
            offset = ((tag & 0xE0) << 3) | data[pos]
            pos += 1
        elif kind == 2:
            if pos + 2 > len(data):
                raise SnappyError("truncated COPY_2")
            length = (tag >> 2) + 1
            offset = int.from_bytes(data[pos : pos + 2], "little")
            pos += 2
        else:
            if pos + 4 > len(data):
                raise SnappyError("truncated COPY_4")
            length = (tag >> 2) + 1
            offset = int.from_bytes(data[pos : pos + 4], "little")
            pos += 4
        if offset <= 0 or offset > len(out):
            raise SnappyError(f"invalid copy offset {offset}")
        for _ in range(length):
            out.append(out[-offset])

    if len(out) != expected:
        raise SnappyError(f"decoded {len(out)} bytes, expected {expected}")
    return bytes(out)


def compress_raw_literal(data: bytes) -> bytes:
    """Create a valid raw Snappy block using literals only.

    It is deliberately simple: ZIP will deflate the outer .pages archive, and
    correctness/preservation is more important here than IWA-level ratio.
    """
    out = bytearray(_varint(len(data)))
    pos = 0
    while pos < len(data):
        length = min(len(data) - pos, 65536)
        n = length - 1
        if n < 60:
            out.append(n << 2)
        else:
            width = max(1, (n.bit_length() + 7) // 8)
            out.append((59 + width) << 2)
            out += n.to_bytes(width, "little")
        out += data[pos : pos + length]
        pos += length
    return bytes(out)


def decompress_iwork(data: bytes) -> tuple[bytes, list[int]]:
    out = bytearray()
    decoded_sizes: list[int] = []
    pos = 0
    while pos < len(data):
        if pos + 4 > len(data) or data[pos] != 0:
            raise SnappyError(f"bad iWork frame at offset {pos}")
        length = int.from_bytes(data[pos + 1 : pos + 4], "little")
        pos += 4
        if pos + length > len(data):
            raise SnappyError("truncated iWork frame")
        if len(out) + _read_varint(data, pos)[0] > 48 * 1024**2: raise SnappyError("IWA too large")
        block = decompress_raw(data[pos : pos + length])
        out += block
        decoded_sizes.append(len(block))
        pos += length
    return bytes(out), decoded_sizes


def compress_iwork(data: bytes, decoded_sizes: list[int] | None = None) -> bytes:
    if not decoded_sizes or sum(decoded_sizes) != len(data):
        decoded_sizes = [min(65536, len(data) - pos) for pos in range(0, len(data), 65536)]
    out = bytearray()
    pos = 0
    for size in decoded_sizes:
        compressed = compress_raw_literal(data[pos : pos + size])
        if len(compressed) >= 1 << 24:
            raise SnappyError("compressed iWork block exceeds 24-bit length")
        out.append(0)
        out += len(compressed).to_bytes(3, "little")
        out += compressed
        pos += size
    return bytes(out)
