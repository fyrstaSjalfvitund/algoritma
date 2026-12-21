"""Module 7: campus MST (Kruskal, Prim), distance matrices, org chart trees."""
from util import rows
from m5 import merge_sort
from m6 import WeightedQU


# ---------------- Part A ----------------
def kruskal(edges, n):
    uf = WeightedQU(n); chosen = []
    for e in merge_sort(edges):                     # edges are (cost, a, b)
        if uf.union(e[1], e[2]):                    # False -> would close a cycle
            chosen.append(e)
    return chosen


def prim(M, start):
    n = len(M); in_tree = [False] * n; best = [None] * n; frm = [-1] * n
    best[start] = 0; chosen = []
    for _ in range(n):
        u = -1
        for v in range(n):                          # scan for the cheapest edge to a new building
            if not in_tree[v] and best[v] is not None and (u == -1 or best[v] < best[u]):
                u = v
        in_tree[u] = True
        if frm[u] >= 0:
            chosen.append((best[u], frm[u], u))
        for v in range(n):
            if M[u][v] != 0 and not in_tree[v] and (best[v] is None or M[u][v] < best[v]):
                best[v], frm[v] = M[u][v], u
    return chosen


def tri_index(i, j):
    """Lower triangle incl. diagonal, row by row: (i, j) with i >= j -> i(i+1)/2 + j."""
    if i < j:
        i, j = j, i
    return i * (i + 1) // 2 + j


# ---------------- Part B ----------------
class BNode:
    def __init__(self, name):
        self.name, self.left, self.right = name, None, None


def headcount(node, kids):
    return sum(1 + headcount(c, kids) for c in kids[node])


def to_binary(node, kids, names):
    """Left child = first child, right child = next sibling."""
    def build(ids):
        if not ids:
            return None
        b = BNode(names[ids[0]])
        b.left = build(kids[ids[0]])
        b.right = build(ids[1:])
        return b
    return build([node])


def pre(n, o):
    if n: o.append(n.name); pre(n.left, o); pre(n.right, o)
    return o


def ino(n, o):
    if n: ino(n.left, o); o.append(n.name); ino(n.right, o)
    return o


def post(n, o):
    if n: post(n.left, o); post(n.right, o); o.append(n.name)
    return o


def bfs(root):
    q, h = [root], 0
    while h < len(q):
        n = q[h]; h += 1
        if n.left: q.append(n.left)
        if n.right: q.append(n.right)
    return [n.name for n in q]


def invert(n):
    if n:
        n.left, n.right = invert(n.right), invert(n.left)
    return n


def height(n):
    return 0 if n is None else 1 + max(height(n.left), height(n.right))


def is_balanced(n):
    return n is None or (abs(height(n.left) - height(n.right)) <= 1 and is_balanced(n.left) and is_balanced(n.right))


def is_full(n):
    return n is None or ((n.left is None) == (n.right is None) and is_full(n.left) and is_full(n.right))


def is_complete(root):
    q, h, seen_gap = [root], 0, False
    while h < len(q):
        n = q[h]; h += 1
        for c in (n.left, n.right):
            if c is None:
                seen_gap = True
            else:
                if seen_gap:
                    return False
                q.append(c)
    return True


def run():
    links = rows('campus_links.csv')
    names = []
    for r in links:
        for k in ('building_a', 'building_b'):
            if r[k] not in names:
                names.append(r[k])
    n = len(names); idx = {b: i for i, b in enumerate(names)}
    edges = [(int(r['cost_k_tl']), idx[r['building_a']], idx[r['building_b']]) for r in links]
    total_all = sum(e[0] for e in edges)

    k = kruskal(edges, n)
    M = [[0] * n for _ in range(n)]
    for c, a, b in edges:
        M[a][b] = M[b][a] = c
    p = prim(M, idx['Data Center'])
    tk, tp = sum(e[0] for e in k), sum(e[0] for e in p)
    print(f'{n} buildings, {len(edges)} routes, all routes cost {total_all}')
    print(f'Kruskal: {len(k)} routes, total {tk}   Prim (from Data Center): {len(p)} routes, total {tp}   same: {tk == tp}')
    print(f'saving vs building all routes: {total_all - tk} ({100 * (total_all - tk) / total_all:.1f}%)')
    for c, a, b in k:
        print(f'   {names[a]} - {names[b]}: {c}')

    tri = [0] * (n * (n + 1) // 2)
    for i in range(n):
        for j in range(i + 1):
            tri[tri_index(i, j)] = M[i][j]
    assert all(tri[tri_index(i, j)] == M[i][j] for i in range(n) for j in range(n))
    print(f'distance matrix {n}x{n} = {n * n} cells; lower-triangular array = {len(tri)} cells '
          f'(index of (i,j), i>=j: i(i+1)/2 + j) -> saves {n * n - len(tri)} cells ({100 * (n * n - len(tri)) / (n * n):.0f}%)')

    # ---- Part B ----
    org = rows('org_chart.csv')
    nm = {int(r['node_id']): r['name'] for r in org}
    kids = {i: [] for i in nm}
    root = None
    for r in org:
        if r['parent_id'] == '':
            root = int(r['node_id'])
        else:
            kids[int(r['parent_id'])].append(int(r['node_id']))
    level = {root: 0}; order = [root]; h = 0
    while h < len(order):
        u = order[h]; h += 1
        for c in kids[u]:
            level[c] = level[u] + 1; order.append(c)
    leaves = [nm[i] for i in nm if not kids[i]]
    print(f'\norg chart: {len(nm)} staff, degree of the tree {max(len(v) for v in kids.values())}, '
          f'{max(level.values()) + 1} levels, {len(leaves)} leaves')
    for lv in range(max(level.values()) + 1):
        print(f'   level {lv}: ' + ', '.join(nm[i] for i in order if level[i] == lv))
    print('   leaves:', ', '.join(leaves))
    print(f'   headcount under {nm[root]}: {headcount(root, kids)}; under {nm[kids[root][0]]}: {headcount(kids[root][0], kids)}')

    b = to_binary(root, kids, nm)
    for title, f in (('pre-order', lambda: pre(b, [])), ('in-order', lambda: ino(b, [])),
                     ('post-order', lambda: post(b, [])), ('breadth-first', lambda: bfs(b))):
        print(f'{title}:', ', '.join(f()))
    print('pre-order lists a manager before the team (node, then its first child chain, then siblings).')
    before = pre(b, [])
    invert(b); mirrored = pre(b, [])
    invert(b)
    print(f'invert: changed order {mirrored != before}; inverting twice restores the original: {pre(b, []) == before}')
    print(f'binary tree: {height(b)} levels, full {is_full(b)}, complete {is_complete(b)}, perfect {len(bfs(b)) == 2 ** height(b) - 1}, balanced {is_balanced(b)}')


if __name__ == '__main__':
    run()
