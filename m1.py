"""Module 1: patient registry - ID check, BST, hash set, anagram typos, allergy bitmask."""
import sys, time
from util import rows, timed
from m5 import merge_sort


def valid_id(s):
    if len(s) != 11 or not s.isdigit() or s[0] == '0':
        return False
    d = [int(c) for c in s]                        # d[0] is digit 1
    d10 = (7 * (d[0] + d[2] + d[4] + d[6] + d[8]) - (d[1] + d[3] + d[5] + d[7])) % 10
    return d[9] == d10 and d[10] == sum(d[:10]) % 10


# ---------------- BST ----------------
class Node:
    def __init__(self, key, rec):
        self.key, self.rec, self.left, self.right = key, rec, None, None


def insert_rec(node, key, rec):
    if node is None:
        return Node(key, rec)
    if key < node.key:
        node.left = insert_rec(node.left, key, rec)
    elif key > node.key:
        node.right = insert_rec(node.right, key, rec)
    return node


def insert_iter(root, key, rec):
    if root is None:
        return Node(key, rec)
    cur = root
    while True:
        if key == cur.key:
            return root
        side = 'left' if key < cur.key else 'right'
        nxt = getattr(cur, side)
        if nxt is None:
            setattr(cur, side, Node(key, rec))
            return root
        cur = nxt


def search_rec(node, key):
    if node is None or node.key == key:
        return node
    return search_rec(node.left if key < node.key else node.right, key)


def search_iter(node, key):
    while node is not None and node.key != key:
        node = node.left if key < node.key else node.right
    return node


def delete(node, key):
    if node is None:
        return None
    if key < node.key:
        node.left = delete(node.left, key)
    elif key > node.key:
        node.right = delete(node.right, key)
    else:
        if node.left is None:                      # case 1 (leaf) and case 2 (one child)
            return node.right
        if node.right is None:
            return node.left
        s = node.right                             # case 3: two children -> inorder successor
        while s.left is not None:
            s = s.left
        node.key, node.rec = s.key, s.rec
        node.right = delete(node.right, s.key)
    return node


def inorder(root):                                 # iterative: deep trees must not overflow
    out, stack, cur = [], [], root
    while stack or cur:
        while cur:
            stack.append(cur); cur = cur.left
        cur = stack.pop(); out.append(cur)
        cur = cur.right
    return out


def level_counts(root):                            # BFS, queue = list + head index
    counts, q, head = [], [root], 0
    while head < len(q):
        counts.append(len(q) - head)
        for _ in range(counts[-1]):
            n = q[head]; head += 1
            if n.left: q.append(n.left)
            if n.right: q.append(n.right)
    return counts


def node_with_children(root, k):
    q, head = [root], 0
    while head < len(q):
        n = q[head]; head += 1
        kids = [c for c in (n.left, n.right) if c]
        if len(kids) == k:
            return n
        q.extend(kids)


# ---------------- primes + hash set ----------------
def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def next_prime(n):
    while not is_prime(n):
        n += 1
    return n


class HashSet:
    """Separate chaining, prime number of buckets, h(K) = K mod M."""
    def __init__(self, m):
        self.m = m
        self.b = [[] for _ in range(m)]

    def add(self, key, rec):
        """Returns the record already stored under key, or None after storing rec."""
        chain = self.b[int(key) % self.m]
        for k, old in chain:
            if k == key:
                return old
        chain.append((key, rec))
        return None


# ---------------- anagram, bitmask ----------------
def is_anagram(a, b):
    a, b = a.lower(), b.lower()
    return len(a) == len(b) and merge_sort(list(a)) == merge_sort(list(b))


ALLERGIES = ['penicillin', 'latex', 'sulfa', 'aspirin', 'ibuprofen', 'iodine', 'codeine', 'peanut']


def has_allergy(mask, bit):
    return (mask & (1 << bit)) != 0


def add_allergy(mask, bit):
    return mask | (1 << bit)


def allergy_names(mask):
    return [ALLERGIES[b] for b in range(8) if has_allergy(mask, b)]


def run():
    data = rows('patients.csv')
    print(f'{len(data)} rows read')
    bad = [r['patient_id'] for r in data if not valid_id(r['patient_id'])]
    print(f'1. invalid IDs: {len(bad)}')
    for i in range(0, len(bad), 8):
        print('   ' + '  '.join(bad[i:i + 8]))
    good = [r for r in data if valid_id(r['patient_id'])]

    root = None
    for r in good:
        root = insert_iter(root, int(r['patient_id']), r)
    ordered = inorder(root)
    lv = level_counts(root)
    print(f'2/3. BST nodes {len(ordered)}, height {len(lv) - 1}, in-order sorted: '
          f'{all(ordered[i].key < ordered[i + 1].key for i in range(len(ordered) - 1))}')
    print('     nodes per level:', lv)
    masks = [int(n.rec['allergy_mask']) for n in ordered]        # read before delete() moves records
    k = good[len(good) // 2]['patient_id']
    print(f'     search {k}: recursive {search_rec(root, int(k)) is not None}, iterative {search_iter(root, int(k)) is not None}')
    size = len(ordered)
    for children, case in ((0, 'leaf'), (1, 'one child'), (2, 'two children')):
        key = node_with_children(root, children).key
        root = delete(root, key)
        size -= 1
        left = inorder(root)
        ok = (search_iter(root, key) is None and len(left) == size
              and all(left[i].key < left[i + 1].key for i in range(size - 1)))
        print(f'     delete {case} ({key}): tree still correct: {ok}')

    # 4. duplicates
    first = data[:5000]

    def pairwise():
        d = 0
        for i in range(len(first)):
            for j in range(i + 1, len(first)):
                if first[i]['patient_id'] == first[j]['patient_id']:
                    d += 1
        return d
    t_pair, d_pair = timed(pairwise)
    m = next_prime(int(len(data) * 1.3))

    def hashing():
        hs = HashSet(m); dups = []
        for r in data:
            old = hs.add(r['patient_id'], r)
            if old is not None:
                dups.append((old, r))
        return dups, hs
    t_hash, (dups, hs) = timed(hashing)
    print(f'4. duplicates: pairwise on 5000 rows found {d_pair} in {t_pair:.3f} s; '
          f'hash set ({m} buckets, longest chain {max(len(c) for c in hs.b)}) found {len(dups)} on all rows in {t_hash:.3f} s')

    # 5. anagrams
    typos = [(a['first_name'], b['first_name']) for a, b in dups
             if a['first_name'] != b['first_name'] and is_anagram(a['first_name'], b['first_name'])]
    other = sum(1 for a, b in dups if a['first_name'] != b['first_name']) - len(typos)
    print(f'5. duplicate IDs with different first names that are anagrams (likely typos): {len(typos)}, e.g. {typos[:3]}; '
          f'different and not anagrams: {other}')

    # 6. bitmask
    one = sum(1 for m in masks if m != 0 and m & (m - 1) == 0)  # power-of-two test
    print(f'6. patients with exactly one allergy: {one} (of {len(masks)} unique valid patients)')
    m0 = add_allergy(add_allergy(0, 1), 7)
    print(f'   demo mask {m0}: {allergy_names(m0)}, has penicillin: {has_allergy(m0, 0)}')

    # analysis (a)
    sys.setrecursionlimit(1000)
    ids = merge_sort([int(r['patient_id']) for r in good[:5000]])
    r_ = None
    try:
        for x in ids:
            r_ = insert_rec(r_, x, None)
        print('(a) recursive insert of 5000 sorted IDs: no error')
    except RecursionError:
        print('(a) recursive insert of 5000 sorted IDs: RecursionError (tree is a chain, depth ~ 5000 > limit 1000)')
    r_ = None
    for x in ids:
        r_ = insert_iter(r_, x, None)
    print(f'    iterative insert works: height {len(level_counts(r_)) - 1}, a linked list in disguise (O(n) search)')
    try:
        search_rec(r_, ids[-1])
        print('    recursive search for the deepest key: no error')
    except RecursionError:
        print('    recursive search for the deepest key: RecursionError (one stack frame per level, ~5000 levels)')
    print(f'    iterative search for the same key finds it: {search_iter(r_, ids[-1]) is not None}')


if __name__ == '__main__':
    run()
