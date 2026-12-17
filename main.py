import os, sys
from math import gcd

FULL = 0


def main():
    inp_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    inp = None
    if os.path.isdir(inp_dir):
        fs = os.listdir(inp_dir)
        if fs:
            inp = os.path.join(inp_dir, fs[0])
    if inp is None:
        inp = sys.argv[1]
    with open(inp, 'rb') as f:
        lines = f.read().decode().split('\n')
    n = int(lines[0])
    out = []
    for i in range(1, n + 1):
        x = int(lines[i])
        out.append(' '.join(map(str, factor(x))))
    res = '\n'.join(out) + '\n'
    if os.path.isdir(out_dir):
        name = os.path.basename(inp)
        if name.endswith('.in'):
            name = name[:-3] + '.out'
        p = os.path.join(out_dir, name)
    else:
        p = sys.argv[2]
    with open(p, 'w') as f:
        f.write(res)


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


def mr(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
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


def _pollard(n):
    if n % 2 == 0:
        return 2
    # deterministic seed progression
    for c in range(1, 64):
        x = 2
        y = 2
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(x - y, n)
        if d != n:
            return d
    return None


def factor(n, acc=None):
    if acc is None:
        acc = []
    if n == 1:
        return acc
    for p in _SMALL:
        if p * p > n:
            break
        while n % p == 0:
            acc.append(p)
            n //= p
        if n == 1:
            return acc
    if n == 1:
        return acc
    if mr(n):
        acc.append(n)
        return acc
    # try small divisors batch up to 100000 already done; go rho
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if mr(m):
            acc.append(m)
            continue
        d = _pollard(m)
        if d is None:
            # fallback trial division to sqrt
            i = 2
            r = int(m ** 0.5)
            while i <= r:
                if m % i == 0:
                    stack.append(i)
                    stack.append(m // i)
                    break
                i += 1
            else:
                acc.append(m)
            continue
        stack.append(d)
        stack.append(m // d)
    acc.sort()
    return acc


main()
