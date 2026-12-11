import json
import os

TR = bytes.maketrans(b"\n ", b",,")


def solve(data):
    head = data.split(b"\n", 1)[0].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    if not data.endswith(b"\n"):
        data += b"\n"
    # The input is plain decimal integers separated by single spaces and
    # newlines, so turning both separators into commas makes it a JSON
    # array. The C JSON parser then converts every integer exactly
    # (weights run to 2**62 - 1, far past float precision) much faster
    # than split()+map(int). The trailing separator becomes a comma and
    # the appended 0 is a harmless extra element past the last edge.
    nums = json.loads(b"[" + data.translate(TR) + b"0]")
    # Column slices, then sort edge indices by weight with the list's own
    # __getitem__ as key: no tuple per edge, no Python-level key calls,
    # and Kruskal stops the moment the tree is complete. Union-find is
    # inlined with path halving and union by size, so a long chain of
    # unions never degenerates.
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    parent = list(range(n))
    size = [1] * n
    need = n - 1
    total = 0
    if m > 8 * n:
        # Dense graph: only the lightest few thousand edges can matter.
        # Estimate a threshold from a strided sample, run Kruskal on the
        # edges under it, and only if that fails to connect the graph
        # fall through to the rest. Exact either way: every edge at or
        # under the threshold is scanned before any heavier edge.
        sample = sorted(ws[:: max(1, m // 512)])
        thr = sample[min(len(sample) - 1, int(len(sample) * 16 * n / m))]
        orders = (
            sorted((i for i, w in enumerate(ws) if w <= thr), key=ws.__getitem__),
            sorted((i for i, w in enumerate(ws) if w > thr), key=ws.__getitem__),
        )
    else:
        orders = (sorted(range(m), key=ws.__getitem__),)
    for order in orders:
        for i in order:
            u = us[i]
            v = vs[i]
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += ws[i]
                need -= 1
                if not need:
                    return total
    return -1


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    ans = solve(data)
    out = "/output/" + name.rsplit(".", 1)[0] + ".out"
    with open(out, "w") as f:
        f.write(str(ans) + "\n")


if __name__ == "__main__":
    main()
