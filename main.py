import os
import sys
import array


def _find_input_file(input_dir):
    # The only file in /input is the .in file; be robust anyway.
    try:
        with os.scandir(input_dir) as it:
            for entry in it:
                name = entry.name
                if name.endswith('.in') and entry.is_file():
                    return os.path.join(input_dir, name)
        # fallback: any file
        with os.scandir(input_dir) as it:
            for entry in it:
                if entry.is_file():
                    return os.path.join(input_dir, entry.name)
    except FileNotFoundError:
        pass
    raise FileNotFoundError('no input file found in ' + repr(input_dir))


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')

    in_path = _find_input_file(input_dir)

    with open(in_path, 'rb') as f:
        data = f.read()

    # Fast parse: C-speed split + int
    tokens = data.split()
    if not tokens:
        # empty input -> treat as n=0
        n = 0
        m = 0
    else:
        # int() on bytes is fine
        n = int(tokens[0])
        m = int(tokens[1]) if len(tokens) > 1 else 0

    if n <= 1:
        ans = 0
    else:
        # Build edge keys as single ints: (w << 40) | (u << 20) | v
        # n <= 50000 < 2^20 so u,v fit in 20 bits; w < 2^62.
        # This preserves numeric order by w first, then u, then v.
        edges = []
        append = edges.append
        # tokens[2:] are u,v,w triples
        # iterate by index for speed (avoids iterator overhead in Python)
        # but range over len with local vars is ok
        t = tokens
        # m may be inconsistent with token count; trust actual triples present
        limit = 2 + 3 * m
        if limit > len(t):
            limit = 2 + ((len(t) - 2) // 3) * 3
        # Localize for loop speed
        _int = int
        for i in range(2, limit, 3):
            u = _int(t[i])
            v = _int(t[i + 1])
            if u == v:
                continue  # skip self-loops
            w = _int(t[i + 2])
            append((w << 40) | (u << 20) | v)

        if len(edges) < n - 1:
            ans = -1
        else:
            edges.sort()

            # Inline union-find (path halving + union by size)
            parent = list(range(n))
            size = [1] * n
            # local bindings
            _parent = parent
            _size = size

            total = 0
            taken = 0
            need = n - 1
            mask20 = 0xFFFFF

            for e in edges:
                w = e >> 40
                u = (e >> 20) & mask20
                v = e & mask20

                # find u
                x = u
                while _parent[x] != x:
                    _parent[x] = _parent[_parent[x]]
                    x = _parent[x]
                ru = x
                # find v
                x = v
                while _parent[x] != x:
                    _parent[x] = _parent[_parent[x]]
                    x = _parent[x]
                rv = x

                if ru == rv:
                    continue

                # union by size
                su = _size[ru]
                sv = _size[rv]
                if su < sv:
                    ru, rv = rv, ru
                    su, sv = sv, su
                _parent[rv] = ru
                _size[ru] = su + sv

                total += w
                taken += 1
                if taken == need:
                    break

            if taken == need:
                ans = total
            else:
                ans = -1

    # Determine output path.
    base = os.path.basename(in_path)
    if base.endswith('.in'):
        out_name = base[:-3] + '.out'
    else:
        out_name = base + '.out'
    out_path = os.path.join(output_dir, out_name)

    try:
        os.makedirs(output_dir, exist_ok=True)
    except Exception:
        pass

    with open(out_path, 'wb') as f:
        if ans < 0:
            f.write(b'-1\n')
        else:
            f.write(str(ans).encode())
            f.write(b'\n')


if __name__ == '__main__':
    main()
