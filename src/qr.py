"""Tiny QR encoder: byte mode, error level L, versions 1-5 (up to 106 characters)."""

DATA = {1: 19, 2: 34, 3: 55, 4: 80, 5: 108}
ECC = {1: 7, 2: 10, 3: 15, 4: 20, 5: 26}


def _mul(a, b):
    r = 0
    for i in range(7, -1, -1):
        r = (r << 1) ^ ((r >> 7) * 0x11D)
        r ^= ((b >> i) & 1) * a
    return r


def _ecc(data, n):
    gen = [0] * (n - 1) + [1]
    root = 1
    for _ in range(n):
        for j in range(n):
            gen[j] = _mul(gen[j], root)
            if j + 1 < n:
                gen[j] ^= gen[j + 1]
        root = _mul(root, 2)
    rem = [0] * n
    for b in data:
        f = b ^ rem.pop(0)
        rem.append(0)
        rem = [r ^ _mul(g, f) for r, g in zip(rem, gen)]
    return rem


def _mask(k, x, y):
    return [(x + y) % 2, y % 2, x % 3, (x + y) % 3, (x // 3 + y // 2) % 2,
            x * y % 2 + x * y % 3, (x * y % 2 + x * y % 3) % 2,
            ((x + y) % 2 + x * y % 3) % 2][k] == 0


def _penalty(m):
    n, score = len(m), 0
    for grid in (m, [list(c) for c in zip(*m)]):
        for row in grid:
            run = 1
            for i in range(1, n + 1):
                if i < n and row[i] == row[i - 1]:
                    run += 1
                else:
                    if run >= 5:
                        score += run - 2
                    run = 1
            s = "".join(map(str, row))
            score += 40 * sum(s.startswith(p, i) for i in range(n)
                              for p in ("10111010000", "00001011101"))
    for y in range(n - 1):
        for x in range(n - 1):
            if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                score += 3
    dark = sum(map(sum, m))
    return score + 10 * (abs(dark * 20 - n * n * 10) // (n * n))


def encode(text):
    """Return the QR code as a list of '0'/'1' strings, without a quiet zone."""
    raw = text.encode()
    ver = next(v for v in DATA if len(raw) + 2 <= DATA[v])
    bits = "0100" + f"{len(raw):08b}" + "".join(f"{b:08b}" for b in raw)
    bits += "0" * min(4, DATA[ver] * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    pad = (0xEC, 0x11)
    data += [pad[i % 2] for i in range(DATA[ver] - len(data))]
    stream = "".join(f"{b:08b}" for b in data + _ecc(data, ECC[ver]))

    n = 17 + 4 * ver
    m = [[0] * n for _ in range(n)]
    fixed = [[False] * n for _ in range(n)]

    def put(x, y, v):
        m[y][x], fixed[y][x] = int(v), True

    for i in range(n):
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if 0 <= cx + dx < n and 0 <= cy + dy < n:
                    put(cx + dx, cy + dy, max(abs(dx), abs(dy)) not in (2, 4))
    if ver > 1:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                put(n - 7 + dx, n - 7 + dy, max(abs(dx), abs(dy)) != 1)

    def fmt(k):
        d = 1 << 3 | k  # level L
        r = d
        for _ in range(10):
            r = (r << 1) ^ ((r >> 9) * 0x537)
        b = (d << 10 | r) ^ 0x5412
        bit = [(b >> i) & 1 for i in range(15)]
        for i in range(6):
            put(8, i, bit[i])
        put(8, 7, bit[6])
        put(8, 8, bit[7])
        put(7, 8, bit[8])
        for i in range(9, 15):
            put(14 - i, 8, bit[i])
        for i in range(8):
            put(n - 1 - i, 8, bit[i])
        for i in range(8, 15):
            put(8, n - 15 + i, bit[i])
        put(8, n - 8, 1)

    fmt(0)
    i = 0
    for right in range(n - 1, 0, -2):
        if right <= 6:
            right -= 1
        for vert in range(n):
            for j in range(2):
                x = right - j
                y = n - 1 - vert if (right + 1) & 2 == 0 else vert
                if not fixed[y][x] and i < len(stream):
                    m[y][x] = int(stream[i])
                    i += 1

    best = None
    base = [r[:] for r in m]
    for k in range(8):
        for y in range(n):
            for x in range(n):
                m[y][x] = base[y][x] ^ (not fixed[y][x] and _mask(k, x, y))
        fmt(k)
        s = _penalty(m)
        if best is None or s < best[0]:
            best = (s, ["".join(map(str, map(int, r))) for r in m])
    return best[1]


def text(rows):
    """The code as text for a dark console window: two rows per line, light on dark, with a light border."""
    n = len(rows) + 4
    dark = lambda y, x: 0 <= y - 2 < len(rows) and 0 <= x - 2 < len(rows) and rows[y - 2][x - 2] == "1"
    shape = {(0, 0): "\u2588", (0, 1): "\u2580", (1, 0): "\u2584", (1, 1): " "}
    return "\n".join("  " + "".join(shape[dark(y, x), y + 1 < n and dark(y + 1, x)] for x in range(n))
                     for y in range(0, n, 2))
