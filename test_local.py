import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
KIT = Path('/root/makefun/mst-blitz/kit/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit')
EXAMPLES_IN = KIT / 'examples' / 'input'
EXAMPLES_REF = KIT / 'examples' / 'reference'


class UF:
    def __init__(self, n):
        self.p = list(range(n))
        self.r = [0] * n

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a = self.find(a)
        b = self.find(b)
        if a == b:
            return False
        if self.r[a] < self.r[b]:
            a, b = b, a
        self.p[b] = a
        if self.r[a] == self.r[b]:
            self.r[a] += 1
        return True


def ref_mst(n, edges):
    # edges: list of (u,v,w)
    if n <= 1:
        return 0
    es = [(w, u, v) for (u, v, w) in edges if u != v]
    es.sort()
    uf = UF(n)
    total = 0
    taken = 0
    for w, u, v in es:
        if uf.union(u, v):
            total += w
            taken += 1
            if taken == n - 1:
                return total
    return -1


def run_solver_on_text(text, name='case.in'):
    tmp = Path(tempfile.mkdtemp())
    inp = tmp / 'input'
    out = tmp / 'output'
    inp.mkdir()
    out.mkdir()
    (inp / name).write_bytes(text if isinstance(text, (bytes, bytearray)) else text.encode())
    env = os.environ.copy()
    env['MAKEFUN_INPUT_DIR'] = str(inp)
    env['MAKEFUN_OUTPUT_DIR'] = str(out)
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, '-P', '-s', str(ROOT / 'main.py')], env=env, capture_output=True, text=True)
    dt = time.perf_counter() - t0
    out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    out_path = out / out_name
    ans = None
    if out_path.exists():
        ans = out_path.read_bytes()
    shutil.rmtree(tmp)
    return r.returncode, ans, r.stdout, r.stderr, dt


def normalize_out(b):
    if b is None:
        return None
    # normalize line endings / trailing whitespace per rules
    # Rules: CR before LF, spaces/tabs at end of line, empty lines after last ignored,
    # LF after last line optional. BOM and trailing VT/FF ignored. Lone CR counts as line break.
    # For comparison we'll be strict about the core answer but tolerant as rules say.
    s = b
    # strip BOM
    if s.startswith(b'\xef\xbb\xbf'):
        s = s[3:]
    # normalize CRLF/CR to LF
    s = s.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
    # strip trailing spaces/tabs/VT/FF on lines and trailing empty lines
    lines = s.split(b'\n')
    # remove trailing empty lines
    while lines and lines[-1] == b'':
        lines.pop()
    # rstrip spaces/tabs/vt/ff on each line
    cleaned = []
    for line in lines:
        cleaned.append(line.rstrip(b' \t\x0b\x0c'))
    return b'\n'.join(cleaned)


def check_case_text(text, expected, name='case.in'):
    rc, ans, out, err, dt = run_solver_on_text(text, name)
    if rc != 0:
        return False, f'rc={rc} stderr={err[:200]}', dt
    got = normalize_out(ans)
    exp = normalize_out(expected if isinstance(expected, (bytes, bytearray)) else str(expected).encode())
    if got != exp:
        return False, f'expected={exp!r} got={ans!r}', dt
    return True, 'ok', dt


def test_examples():
    print('== examples ==')
    ok_all = True
    for inp in sorted(EXAMPLES_IN.glob('*.in')):
        ref = EXAMPLES_REF / (inp.stem + '.out')
        expected = ref.read_bytes()
        ok, msg, dt = check_case_text(inp.read_bytes(), expected, inp.name)
        status = 'PASS' if ok else 'FAIL'
        print(f'{status} {inp.name} ({dt:.3f}s) {"" if ok else msg}')
        if not ok:
            ok_all = False
    return ok_all


def make_random_case(n, m, weight_max=10**6, seed=0, ensure_connected=False):
    rng = random.Random(seed)
    edges = []
    if ensure_connected and n > 1:
        # make a random tree first
        perm = list(range(n))
        rng.shuffle(perm)
        for i in range(1, n):
            u = perm[i]
            v = perm[rng.randrange(i)]
            w = rng.randrange(weight_max + 1)
            edges.append((u, v, w))
        # add extra edges
        while len(edges) < m:
            u = rng.randrange(n)
            v = rng.randrange(n)
            w = rng.randrange(weight_max + 1)
            edges.append((u, v, w))
    else:
        for _ in range(m):
            u = rng.randrange(n)
            v = rng.randrange(n)
            w = rng.randrange(weight_max + 1)
            edges.append((u, v, w))
    # shuffle edge order
    rng.shuffle(edges)
    # format
    lines = [f"{n} {len(edges)}\n"]
    for u, v, w in edges:
        lines.append(f"{u} {v} {w}\n")
    return ''.join(lines), edges


def test_random():
    print('== random stress ==')
    ok_all = True
    cases = []
    # small random
    for i in range(200):
        n = random.randint(1, 20)
        m = random.randint(0, 60)
        txt, edges = make_random_case(n, m, weight_max=100, seed=1000 + i, ensure_connected=False)
        cases.append((f'rand-small-{i}', txt, edges, n))
    # connected
    for i in range(100):
        n = random.randint(2, 50)
        m = random.randint(n - 1, 200)
        txt, edges = make_random_case(n, m, weight_max=10**9, seed=2000 + i, ensure_connected=True)
        cases.append((f'rand-conn-{i}', txt, edges, n))
    # larger
    for i in range(20):
        n = random.randint(100, 2000)
        m = random.randint(0, 5000)
        txt, edges = make_random_case(n, m, weight_max=10**18, seed=3000 + i, ensure_connected=(i % 2 == 0))
        cases.append((f'rand-mid-{i}', txt, edges, n))
    # edge cases
    cases.append(('one-vertex', '1 0\n', [], 1))
    cases.append(('one-vertex-loop', '1 1\n0 0 5\n', [(0,0,5)], 1))
    cases.append(('two-disconnected', '2 0\n', [], 2))
    cases.append(('two-selfloop', '2 1\n0 0 7\n', [(0,0,7)], 2))
    cases.append(('two-connected-zero', '2 1\n0 1 0\n', [(0,1,0)], 2))
    cases.append(('parallel', '2 3\n0 1 5\n0 1 2\n0 1 9\n', [(0,1,5),(0,1,2),(0,1,9)], 2))
    cases.append(('big-weight', '2 1\n0 1 4611686018427387903\n', [(0,1,4611686018427387903)], 2))
    # all zero weights
    txt, edges = make_random_case(10, 30, weight_max=0, seed=4000, ensure_connected=True)
    cases.append(('all-zero', txt, edges, 10))
    # heavy weights near 2^62
    rng = random.Random(5000)
    n = 15
    edges = []
    for i in range(40):
        u = rng.randrange(n)
        v = rng.randrange(n)
        w = (2**62 - 1) - rng.randrange(1000)
        edges.append((u, v, w))
    txt = f"{n} {len(edges)}\n" + ''.join(f"{u} {v} {w}\n" for u,v,w in edges)
    cases.append(('huge-weights', txt, edges, n))

    for name, txt, edges, n in cases:
        expected = ref_mst(n, edges)
        ok, msg, dt = check_case_text(txt, str(expected) + '\n', name + '.in')
        if not ok:
            print(f'FAIL {name}: {msg}')
            ok_all = False
    if ok_all:
        print(f'PASS {len(cases)} random/edge cases')
    return ok_all


def test_timing_practice():
    print('== timing (practice) ==')
    inp = EXAMPLES_IN / 'p1-practice.in'
    ref = (EXAMPLES_REF / 'p1-practice.out').read_bytes()
    times = []
    for i in range(3):
        ok, msg, dt = check_case_text(inp.read_bytes(), ref, inp.name)
        times.append(dt)
        print(f' run {i+1}: {dt:.3f}s {"ok" if ok else "FAIL " + msg}')
        if not ok:
            return False
    print(f' min={min(times):.3f}s median={sorted(times)[1]:.3f}s')
    return True


def main():
    random.seed(12345)
    all_ok = True
    all_ok &= test_examples()
    all_ok &= test_random()
    all_ok &= test_timing_practice()
    if not all_ok:
        print('SOME TESTS FAILED')
        sys.exit(1)
    print('ALL TESTS PASSED')


if __name__ == '__main__':
    main()
