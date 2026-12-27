"""Pure-Python QR code encoder (byte mode, versions 1-10, error levels L/M/Q/H), no dependencies.

Written for the str-host-wifi-sign kit so per-order QR codes are generated inside the normal generator
python (which has no segno/qrcode). Follows ISO/IEC 18004 (Model 2), structured after the public-domain
algorithm description by Project Nayuki. Checked module-for-module against segno by
`kit_str_host_wifi_sign.py --selftest`.

    matrix, info = encode("WIFI:T:WPA;S:LakeHouse;P:sunset2026;;", ecl="M")
    matrix[row][col] -> True for a dark module; no quiet zone.
"""

ECL_FORMAT = {"L": 1, "M": 0, "Q": 3, "H": 2}
# versions 1..10 (index 0 unused)
ECC_PER_BLOCK = {
    "L": [None, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18],
    "M": [None, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26],
    "Q": [None, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24],
    "H": [None, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28],
}
NUM_BLOCKS = {
    "L": [None, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4],
    "M": [None, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5],
    "Q": [None, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8],
    "H": [None, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8],
}
MAX_VERSION = 10


def _raw_modules(ver):
    r = (16 * ver + 128) * ver + 64
    if ver >= 2:
        na = ver // 7 + 2
        r -= (25 * na - 10) * na - 55
        if ver >= 7:
            r -= 36
    return r


def _data_codewords(ver, ecl):
    return _raw_modules(ver) // 8 - ECC_PER_BLOCK[ecl][ver] * NUM_BLOCKS[ecl][ver]


def _gf_mul(x, y):
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def _rs_divisor(degree):
    result = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(len(result)):
            result[j] = _gf_mul(result[j], root)
            if j + 1 < len(result):
                result[j] ^= result[j + 1]
        root = _gf_mul(root, 0x02)
    return result


def _rs_remainder(data, divisor):
    result = [0] * len(divisor)
    for b in data:
        factor = b ^ result.pop(0)
        result.append(0)
        for i, coef in enumerate(divisor):
            result[i] ^= _gf_mul(coef, factor)
    return result


def _align_positions(ver):
    if ver == 1:
        return []
    na = ver // 7 + 2
    size = ver * 4 + 17
    step = (ver * 8 + na * 3 + 5) // (na * 4 - 4) * 2
    return list(reversed([size - 7 - i * step for i in range(na - 1)] + [6]))


MASKS = [
    lambda x, y: (x + y) % 2 == 0,
    lambda x, y: y % 2 == 0,
    lambda x, y: x % 3 == 0,
    lambda x, y: (x + y) % 3 == 0,
    lambda x, y: (x // 3 + y // 2) % 2 == 0,
    lambda x, y: x * y % 2 + x * y % 3 == 0,
    lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
    lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0,
]


class _Q:
    def __init__(self, ver, ecl):
        self.ver, self.ecl = ver, ecl
        self.size = ver * 4 + 17
        self.mod = [[False] * self.size for _ in range(self.size)]
        self.fn = [[False] * self.size for _ in range(self.size)]

    def setf(self, x, y, dark):
        self.mod[y][x] = dark
        self.fn[y][x] = True

    def function_patterns(self):
        s = self.size
        for i in range(s):
            self.setf(6, i, i % 2 == 0)
            self.setf(i, 6, i % 2 == 0)
        for cx, cy in ((3, 3), (s - 4, 3), (3, s - 4)):
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    d = max(abs(dx), abs(dy))
                    x, y = cx + dx, cy + dy
                    if 0 <= x < s and 0 <= y < s:
                        self.setf(x, y, d not in (2, 4))
        pos = _align_positions(self.ver)
        n = len(pos)
        for i in range(n):
            for j in range(n):
                if (i, j) in ((0, 0), (0, n - 1), (n - 1, 0)):
                    continue
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        self.setf(pos[i] + dx, pos[j] + dy, max(abs(dx), abs(dy)) != 1)
        self.format_bits(0)
        self.version_bits()

    def format_bits(self, mask):
        data = ECL_FORMAT[self.ecl] << 3 | mask
        rem = data
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        bits = (data << 10 | rem) ^ 0x5412
        b = lambda i: (bits >> i) & 1 != 0  # noqa: E731
        s = self.size
        for i in range(6):
            self.setf(8, i, b(i))
        self.setf(8, 7, b(6))
        self.setf(8, 8, b(7))
        self.setf(7, 8, b(8))
        for i in range(9, 15):
            self.setf(14 - i, 8, b(i))
        for i in range(8):
            self.setf(s - 1 - i, 8, b(i))
        for i in range(8, 15):
            self.setf(8, s - 15 + i, b(i))
        self.setf(8, s - 8, True)

    def version_bits(self):
        if self.ver < 7:
            return
        rem = self.ver
        for _ in range(12):
            rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
        bits = self.ver << 12 | rem
        for i in range(18):
            bit = (bits >> i) & 1 != 0
            a, b = self.size - 11 + i % 3, i // 3
            self.setf(a, b, bit)
            self.setf(b, a, bit)

    def codewords(self, data):
        nb, el = NUM_BLOCKS[self.ecl][self.ver], ECC_PER_BLOCK[self.ecl][self.ver]
        raw = _raw_modules(self.ver) // 8
        nshort = nb - raw % nb
        shortlen = raw // nb
        div = _rs_divisor(el)
        blocks, k = [], 0
        for i in range(nb):
            dat = data[k:k + shortlen - el + (0 if i < nshort else 1)]
            k += len(dat)
            ecc = _rs_remainder(dat, div)
            if i < nshort:
                dat = dat + [0]
            blocks.append(dat + ecc)
        out = []
        for i in range(len(blocks[0])):
            for j, blk in enumerate(blocks):
                if i != shortlen - el or j >= nshort:
                    out.append(blk[i])
        return out

    def draw(self, cw):
        s, i, right = self.size, 0, self.size - 1
        while right >= 1:
            if right == 6:
                right = 5
            for vert in range(s):
                for j in range(2):
                    x = right - j
                    up = ((right + 1) & 2) == 0
                    y = s - 1 - vert if up else vert
                    if not self.fn[y][x] and i < len(cw) * 8:
                        self.mod[y][x] = (cw[i >> 3] >> (7 - (i & 7))) & 1 != 0
                        i += 1
            right -= 2

    def apply_mask(self, m):
        f = MASKS[m]
        for y in range(self.size):
            for x in range(self.size):
                if not self.fn[y][x] and f(x, y):
                    self.mod[y][x] = not self.mod[y][x]

    def penalty(self):
        s, mod, res = self.size, self.mod, 0

        def add_hist(run, h):
            if h[0] == 0:
                run += s
            h.pop()
            h.insert(0, run)

        def count(h):
            n = h[1]
            core = n > 0 and h[2] == h[4] == h[5] == n and h[3] == n * 3
            return (1 if core and h[0] >= n * 4 and h[6] >= n else 0) + (1 if core and h[6] >= n * 4 and h[0] >= n else 0)

        def term(color, run, h):
            if color:
                add_hist(run, h)
                run = 0
            run += s
            add_hist(run, h)
            return count(h)

        for line in [mod[y] for y in range(s)] + [[mod[y][x] for y in range(s)] for x in range(s)]:
            color, run, h = False, 0, [0] * 7
            for v in line:
                if v == color:
                    run += 1
                    if run == 5:
                        res += 3
                    elif run > 5:
                        res += 1
                else:
                    add_hist(run, h)
                    if not color:
                        res += count(h) * 40
                    color, run = v, 1
            res += term(color, run, h) * 40
        for y in range(s - 1):
            for x in range(s - 1):
                c = mod[y][x]
                if c == mod[y][x + 1] == mod[y + 1][x] == mod[y + 1][x + 1]:
                    res += 3
        dark = sum(sum(r) for r in mod)
        tot = s * s
        k = (abs(dark * 20 - tot * 10) + tot - 1) // tot - 1
        return res + k * 10


def encode(text, ecl="M", mask=None, version=None, segno_padding=False):
    """-> (matrix rows of bool, info dict). Byte mode (UTF-8), smallest version that fits (1-10).
    segno_padding=True copies a segno quirk (it adds a whole zero byte after the terminator when the stream is
    already byte-aligned; harmless, decoders stop at the terminator) - used only to compare with segno."""
    ecl = ecl.upper()
    data = text.encode("utf-8")
    ver = version
    if ver is None:
        for v in range(1, MAX_VERSION + 1):
            cc = 8 if v <= 9 else 16
            if 4 + cc + 8 * len(data) <= _data_codewords(v, ecl) * 8:
                ver = v
                break
        if ver is None:
            raise ValueError(f"too long for a version {MAX_VERSION} QR ({len(data)} bytes)")
    cc = 8 if ver <= 9 else 16
    cap = _data_codewords(ver, ecl) * 8
    bits = [0, 1, 0, 0] + [(len(data) >> i) & 1 for i in reversed(range(cc))]
    for byte in data:
        bits += [(byte >> i) & 1 for i in reversed(range(8))]
    if len(bits) > cap:
        raise ValueError("data does not fit the requested version")
    bits += [0] * min(4, cap - len(bits))
    bits += [0] * ((8 - len(bits) % 8) if segno_padding else (-len(bits) % 8))
    cw = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = 0xEC
    while len(cw) * 8 < cap:
        cw.append(pad)
        pad ^= 0xEC ^ 0x11
    q = _Q(ver, ecl)
    q.function_patterns()
    q.draw(q.codewords(cw))
    if mask is None:
        best, mask = None, 0
        for m in range(8):
            q.apply_mask(m)
            q.format_bits(m)
            p = q.penalty()
            if best is None or p < best:
                best, mask = p, m
            q.apply_mask(m)
    q.apply_mask(mask)
    q.format_bits(mask)
    return [row[:] for row in q.mod], dict(version=ver, ecl=ecl, mask=mask, modules=q.size, lib="qr_pure (vendored)")


def read_format(matrix):
    """Decode the format info (primary copy) -> (ecl, mask) or None: a structural self-check."""
    bits = 0
    pos = [(8, i) for i in range(6)] + [(8, 7), (8, 8), (7, 8)] + [(14 - i, 8) for i in range(9, 15)]
    for i, (x, y) in enumerate(pos):
        bits |= int(matrix[y][x]) << i
    for data in range(32):
        rem = data
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        if ((data << 10 | rem) ^ 0x5412) == bits:
            e = {v: k for k, v in ECL_FORMAT.items()}[data >> 3]
            return e, data & 7
    return None


def _interleave_order(ver, ecl):
    """List of (block, index_in_block, is_data) in the order the codewords are placed."""
    nb, el = NUM_BLOCKS[ecl][ver], ECC_PER_BLOCK[ecl][ver]
    raw = _raw_modules(ver) // 8
    nshort = nb - raw % nb
    lens = [raw // nb - el + (0 if i < nshort else 1) for i in range(nb)]
    # data part: i < len; ecc part follows the same column-wise order
    order = [(j, i, True) for i in range(max(lens)) for j in range(nb) if i < lens[j]]
    order += [(j, i, False) for i in range(el) for j in range(nb)]
    return order, lens, el


def decode(matrix):
    """Independent read-back: format -> unmask -> codewords -> Reed-Solomon check -> byte-mode payload.
    Returns the decoded text, or raises ValueError. Used to round-trip every engraved QR."""
    size = len(matrix)
    ver = (size - 17) // 4
    fmt = read_format(matrix)
    if fmt is None:
        raise ValueError("format information unreadable")
    ecl, mask = fmt
    q = _Q(ver, ecl)
    q.function_patterns()
    f = MASKS[mask]
    bits, right = [], size - 1
    while right >= 1:
        if right == 6:
            right = 5
        for vert in range(size):
            for j in range(2):
                x = right - j
                up = ((right + 1) & 2) == 0
                y = size - 1 - vert if up else vert
                if not q.fn[y][x]:
                    bits.append(int(bool(matrix[y][x]) ^ f(x, y)))
        right -= 2
    cw = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits) - len(bits) % 8, 8)]
    order, lens, el = _interleave_order(ver, ecl)
    data = [[0] * lens[j] for j in range(len(lens))]
    ecc = [[0] * el for _ in lens]
    for k, (j, i, is_data) in enumerate(order):
        (data[j] if is_data else ecc[j])[i] = cw[k]
    div = _rs_divisor(el)
    for j in range(len(lens)):
        if _rs_remainder(data[j], div) != ecc[j]:
            raise ValueError(f"Reed-Solomon check failed in block {j}")
    stream = [b for blk in data for b in blk]
    sbits = "".join(f"{b:08b}" for b in stream)
    if sbits[:4] != "0100":
        raise ValueError("not a byte-mode segment")
    cc = 8 if ver <= 9 else 16
    n = int(sbits[4:4 + cc], 2)
    body = sbits[4 + cc:4 + cc + 8 * n]
    return bytes(int(body[i:i + 8], 2) for i in range(0, 8 * n, 8)).decode("utf-8"), dict(version=ver, ecl=ecl, mask=mask)
