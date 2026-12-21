"""Module 6: outbreak tracker - Quick Find, Quick Union, weighted Quick Union + path compression."""
import os
from util import rows, lines, timed, save_plot, GRAFIK
import util
from m5 import counting_sort


class QuickFind:
    def __init__(self, n):
        self.id = list(range(n))

    def connected(self, p, q):                 # O(1)
        return self.id[p] == self.id[q]

    def union(self, p, q):                     # O(N): relabel a whole component
        a, b = self.id[p], self.id[q]
        if a != b:
            for i in range(len(self.id)):
                if self.id[i] == a:
                    self.id[i] = b


class QuickUnion:
    def __init__(self, n):
        self.parent = list(range(n))

    def root(self, i):                         # O(height), height up to N
        while self.parent[i] != i:
            i = self.parent[i]
        return i

    def connected(self, p, q):
        return self.root(p) == self.root(q)

    def union(self, p, q):
        self.parent[self.root(p)] = self.root(q)


class WeightedQU:
    """Union by size + path compression (path halving)."""
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n

    def root(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def connected(self, p, q):
        return self.root(p) == self.root(q)

    def union(self, p, q):
        a, b = self.root(p), self.root(q)
        if a == b:
            return False
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        return True


def run():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    contacts = rows('contacts.csv')
    infected = lines('infected.txt')
    index = {}
    for r in contacts:
        for k in ('patient_a', 'patient_b'):
            if r[k] not in index:
                index[r[k]] = len(index)
    for p in infected:
        if p not in index:
            index[p] = len(index)
    N = len(index)
    pairs = [(index[r['patient_a']], index[r['patient_b']], int(r['day'])) for r in contacts]
    print(f'{len(pairs)} contacts, {N} patients, {len(infected)} index cases')

    # ---- 2. clusters ----
    uf = WeightedQU(N)
    for a, b, _ in pairs:
        uf.union(a, b)
    sizes = {}
    for i in range(N):
        r = uf.root(i); sizes[r] = sizes.get(r, 0) + 1
    print(f'clusters: {len(sizes)}, largest: {max(sizes.values())}')
    inf_ids = [index[p] for p in infected]
    inf_roots = {uf.root(i) for i in inf_ids}
    names = list(index)
    test_list = [names[i] for i in range(N) if uf.root(i) in inf_roots]
    os.makedirs(GRAFIK, exist_ok=True)
    with open(os.path.join(GRAFIK, 'testing_list.txt'), 'w') as f:
        f.write('\n'.join(test_list))
    print(f'testing list: {len(test_list)} patients (saved to grafik/testing_list.txt), first 10: {test_list[:10]}')

    # ---- 3. replay by day ----
    ordered = counting_sort(pairs, key=lambda t: t[2])
    uf = WeightedQU(N)
    k = 0; per_day = []; joined = None
    for day in range(1, 31):
        while k < len(ordered) and ordered[k][2] == day:
            uf.union(ordered[k][0], ordered[k][1]); k += 1
        roots = {uf.root(i) for i in inf_ids}
        per_day.append(sum(uf.size[r] for r in roots))
        if joined is None and len(roots) < len(set(inf_ids)):
            joined = day
    print('patients connected to an infected patient, day 1..30:', per_day)
    print('first day two index cases joined the same cluster:', joined)
    plt.figure(figsize=(7, 4))
    plt.plot(range(1, 31), per_day, marker='o'); plt.xlabel('day'); plt.ylabel('patients connected to an index case')
    plt.title('Outbreak replay'); plt.grid(True, alpha=.3)
    save_plot(plt, 'm6_replay.png')

    # ---- 4. speed ----
    print('\nTiming (median of 3), seconds:')
    counts = [c for c in (1000, 2000, 4000) if c < len(pairs)] + [len(pairs)]
    series = {'QuickFind': [], 'QuickUnion': [], 'Weighted+PC': []}
    for name, cls in (('QuickFind', QuickFind), ('QuickUnion', QuickUnion), ('Weighted+PC', WeightedQU)):
        for c in counts:
            def work():
                u = cls(N)
                for a, b, _ in pairs[:c]:
                    u.union(a, b)
                    u.connected(a, b)
            series[name].append(timed(work)[0])
        print(f'   {name:<12}' + '  '.join(f'{c}: {t:.4f}' for c, t in zip(counts, series[name])))
    plt.figure(figsize=(7, 4.5))
    for name, ts in series.items():
        plt.plot(counts, ts, marker='o', label=name)
    plt.xscale('log'); plt.yscale('log'); plt.xlabel('contacts processed'); plt.ylabel('seconds (median of 3)')
    plt.title('Union-find timings'); plt.legend(); plt.grid(True, alpha=.3)
    save_plot(plt, 'm6_unionfind.png')


if __name__ == '__main__':
    run()
