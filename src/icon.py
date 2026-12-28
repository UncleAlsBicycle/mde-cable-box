"""Draws the phone's home screen icon (a small remote) as a PNG."""
import struct
import zlib

N = 180


def _box(x, y, l, t, r, b, rad):
    dx = max(l + rad - x, 0, x - (r - rad))
    dy = max(t + rad - y, 0, y - (b - rad))
    return l <= x <= r and t <= y <= b and dx * dx + dy * dy <= rad * rad


def _color(x, y):
    d2 = (x - 90) ** 2 + (y - 88) ** 2
    if not _box(x, y, 50, 12, 130, 168, 16):
        return (29, 63, 156) if (y // 6) % 2 else (24, 54, 138)
    if not _box(x, y, 54, 16, 126, 164, 13):
        return (0, 0, 0)
    if _box(x, y, 76, 21, 104, 28, 2):
        return (190, 30, 20)
    if _box(x, y, 62, 34, 118, 54, 3):
        return (37, 255, 6) if 40 <= y <= 43 and 67 <= x <= 104 or 46 <= y <= 48 and 67 <= x <= 92 else (4, 8, 11)
    if d2 <= 81:
        return (255, 241, 5)
    if d2 <= 27 ** 2:
        return (20, 22, 24)
    for cy in (127, 146):
        for cx in (70, 90, 110):
            if _box(x, y, cx - 7, cy - 6, cx + 7, cy + 6, 3):
                return (20, 22, 24)
    return (84, 92, 98) if x < 62 else (66, 73, 79)


def png():
    rows = bytearray()
    for y in range(N):
        rows.append(0)
        for x in range(N):
            c = [_color(x + a, y + b) for a in (.25, .75) for b in (.25, .75)]
            rows += bytes(sum(v) // 4 for v in zip(*c))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))
