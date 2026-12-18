import os, sys
from math import gcd

_SMALL = []

def _sieve(limit):
    is_c = bytearray(limit + 1)
    ps = []
    for i in range(2, limit + 1):
        if not is_c[i]:
            ps.append(i)
            for j in range(i * i, limit + 1, i):
                is_c[j] = 1
    return ps

_SMALL = _sieve(100000)
_SSET = set(_SMALL)
_SMALL_BIG = tuple(_SMALL)

# deterministic MR bases for < 2^64
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def _mr(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in _MR_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _brent(n, c):
    if not n & 1:
        return 2
    y = 2
    m = 128
    g = 1
    r = 1
    q = 1
    while g == 1:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            lim = min(m, r - k)
            for _ in range(lim):
                y = (y * y + c) % n
                q = q * (x - y) % n
            g = gcd(q, n)
            k += m
        r <<= 1
    if g == n:
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(x - ys, n)
    return g


def _pollard(n):
    if not n & 1:
        return 2
    c = 1
    while True:
        d = _brent(n, c)
        if d != n:
            return d
        c += 1


def factor(n):
    acc = []
    for p in _SMALL_BIG:
        if p * p > n:
            break
        if n % p == 0:
            while n % p == 0:
                acc.append(p)
                n //= p
            if n == 1:
                return acc
    if n == 1:
        return acc
    if _mr(n):
        acc.append(n)
        return acc
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if m in _SSET:
            acc.append(m)
            continue
        if _mr(m):
            acc.append(m)
            continue
        d = _pollard(m)
        stack.append(d)
        stack.append(m // d)
    acc.sort()
    return acc


def main():
    inp_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    inp = None
    name = None
    if os.path.isdir(inp_dir):
        for fn in os.listdir(inp_dir):
            if fn.endswith('.in'):
                inp = os.path.join(inp_dir, fn)
                name = fn
                break
    if inp is None:
        if len(sys.argv) > 1:
            inp = sys.argv[1]
        else:
            inp = '/dev/stdin'
    if name is None:
        name = os.path.basename(inp)
        if name.endswith('.in'):
            name = name[:-3] + '.out'
    with open(inp, 'rb') as f:
        data = f.read()
    lines = data.split(b'\n')
    n = int(lines[0])
    out = []
    cache = {}
    for i in range(1, n + 1):
        x = int(lines[i])
        r = cache.get(x)
        if r is None:
            r = factor(x)
            cache[x] = r
        out.append(' '.join(map(str, r)))
    res = '\n'.join(out) + '\n'
    if os.path.isdir(out_dir):
        p = os.path.join(out_dir, name)
    elif len(sys.argv) > 2:
        p = sys.argv[2]
    else:
        sys.stdout.write(res)
        return
    with open(p, 'w') as f:
        f.write(res)


if __name__ == '__main__':
    main()
