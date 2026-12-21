"""Module 5: lab results engine - ten sorts, five searches, experiments."""
import random, sys
from util import rows, timed, save_plot

# ---------------- Part A: ten sorts (comparison sorts use only `<`) ----------------

def selection_sort(a):
    a = a[:]
    for i in range(len(a) - 1):
        m = i
        for j in range(i + 1, len(a)):
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return a


def bubble_sort(a):
    a = a[:]
    for end in range(len(a) - 1, 0, -1):
        swapped = False
        for j in range(end):
            if a[j + 1] < a[j]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def insertion_sort(a):
    a = a[:]
    for i in range(1, len(a)):
        x = a[i]; j = i - 1
        while j >= 0 and x < a[j]:
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = x
    return a


def merge(l, r):
    out = []; i = j = 0
    while i < len(l) and j < len(r):
        if r[j] < l[i]:
            out.append(r[j]); j += 1
        else:
            out.append(l[i]); i += 1
    out.extend(l[i:]); out.extend(r[j:])
    return out


def merge_sort(a):
    if len(a) <= 1:
        return a[:]
    mid = len(a) // 2
    return merge(merge_sort(a[:mid]), merge_sort(a[mid:]))


def _partition(a, lo, hi):
    """Lecture partition: pivot a[lo], i/j scans, pivot swapped into position j."""
    p = a[lo]; i = lo; j = hi + 1
    while True:
        i += 1
        while i <= hi and a[i] < p:
            i += 1
        j -= 1
        while p < a[j]:
            j -= 1
        if i >= j:
            break
        a[i], a[j] = a[j], a[i]
    a[lo], a[j] = a[j], a[lo]
    return j


def quick_sort(a, pivot='first', stat=None):
    """Recursive quick sort. stat[0] receives the maximum recursion depth."""
    a = a[:]
    if stat is not None:
        stat[0] = 0

    def rec(lo, hi, depth):
        if stat is not None and depth > stat[0]:
            stat[0] = depth
        if lo >= hi:
            return
        if pivot == 'random':
            r = random.randint(lo, hi)
            a[lo], a[r] = a[r], a[lo]
        j = _partition(a, lo, hi)
        rec(lo, j - 1, depth + 1)
        rec(j + 1, hi, depth + 1)
    rec(0, len(a) - 1, 1)
    return a


def comb_sort(a, shrink=1.3, stat=None):
    """stat[0] receives the number of comparisons."""
    a = a[:]; n = len(a); gap = n; swapped = True; c = 0
    while gap > 1 or swapped:
        gap = max(1, int(gap / shrink))
        swapped = False
        for i in range(n - gap):
            c += 1
            if a[i + gap] < a[i]:
                a[i], a[i + gap] = a[i + gap], a[i]
                swapped = True
    if stat is not None:
        stat[0] = c
    return a


def counting_sort(a, key=lambda x: x):
    """Lecture version: cumulative '<= v' counts, placement walks from the end (stable)."""
    if not a:
        return []
    ks = [key(x) for x in a]
    lo, hi = min(ks), max(ks)
    C = [0] * (hi - lo + 1)
    for k in ks:
        C[k - lo] += 1
    for v in range(1, len(C)):
        C[v] += C[v - 1]
    out = [None] * len(a)
    for i in range(len(a) - 1, -1, -1):
        C[ks[i] - lo] -= 1
        out[C[ks[i] - lo]] = a[i]
    return out


def radix_sort(a, key=lambda x: x, base=10):
    """LSD radix sort: one stable counting pass per digit."""
    if not a:
        return []
    ks = [key(x) for x in a]
    items = list(zip(ks, a))
    exp = 1
    while exp <= max(ks):
        C = [0] * base
        for k, _ in items:
            C[(k // exp) % base] += 1
        for d in range(1, base):
            C[d] += C[d - 1]
        out = [None] * len(items)
        for i in range(len(items) - 1, -1, -1):
            d = (items[i][0] // exp) % base
            C[d] -= 1
            out[C[d]] = items[i]
        items = out
        exp *= base
    return [x for _, x in items]


def bucket_sort(a, key=lambda x: x):
    """Keys in [0, 1). One bucket per element, insertion sort inside a bucket."""
    n = len(a)
    B = [[] for _ in range(n)]
    for x in a:
        B[min(int(key(x) * n), n - 1)].append(x)   # a value of exactly 1.0 goes to the last bucket
    out = []
    for b in B:
        for i in range(1, len(b)):          # insertion sort, stable
            x = b[i]; j = i - 1
            while j >= 0 and key(x) < key(b[j]):
                b[j + 1] = b[j]; j -= 1
            b[j + 1] = x
        out.extend(b)
    return out


def tim_sort(a, run=32):
    """Simplified Tim sort: insertion-sorted runs of 32, then bottom-up merging."""
    runs = [insertion_sort(a[i:i + run]) for i in range(0, len(a), run)]
    while len(runs) > 1:
        runs = [merge(runs[i], runs[i + 1]) if i + 1 < len(runs) else runs[i]
                for i in range(0, len(runs), 2)]
    return runs[0] if runs else []


COMPARISON = {'selection': selection_sort, 'bubble': bubble_sort, 'insertion': insertion_sort,
              'merge': merge_sort, 'quick': quick_sort, 'comb': comb_sort, 'tim': tim_sort}
ALL = dict(COMPARISON, counting=counting_sort, radix=radix_sort, bucket=bucket_sort)


def selftest():
    random.seed(1)
    n = 300
    inputs = {'random': [random.randint(0, 999) for _ in range(n)]}
    inputs['sorted'] = sorted(inputs['random'])
    inputs['reversed'] = inputs['sorted'][::-1]
    near = inputs['sorted'][:]
    for _ in range(6):
        i, j = random.randrange(n), random.randrange(n)
        near[i], near[j] = near[j], near[i]
    inputs['nearly sorted'] = near
    for name, fn in ALL.items():
        for iname, data in inputs.items():
            if name == 'bucket':
                data = [x / 1000 for x in data]
            assert fn(data) == sorted(data), (name, iname)     # sorted() = test reference only
    print('Part A: all 10 sorts match sorted() on random, sorted, reversed and nearly sorted input.')


# ---------------- Part D: searches ----------------

class MonitorLog:
    """A live stream: only get(i); IndexError past the end."""
    def __init__(self, data):
        self._d = data

    def get(self, i):
        if i >= len(self._d):
            raise IndexError(i)
        return self._d[i]


def linear_search(a, x):
    for i, v in enumerate(a):
        if v == x:
            return i, i + 1
    return -1, len(a)


def jump_search(a, x):
    n = len(a); step = int(n ** 0.5); prev = 0; c = 0
    while prev < n:
        c += 1
        if a[min(prev + step, n) - 1] >= x:
            break
        prev += step
    for i in range(prev, min(prev + step, n)):
        c += 1
        if a[i] == x:
            return i, c
    return -1, c


def binary_search(a, x, lo=0, hi=None):
    hi = len(a) - 1 if hi is None else hi; c = 0
    while lo <= hi:
        mid = (lo + hi) // 2; c += 1
        if a[mid] == x:
            return mid, c
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, c


def exponential_search(log, x):
    c = 1
    bound = 1
    try:
        if log.get(0) == x:
            return 0, c
        while True:
            c += 1
            if log.get(bound) >= x:
                break
            bound *= 2
    except IndexError:
        pass
    lo, hi = bound // 2, bound
    while lo <= hi:                         # binary search; hi may be past the end
        mid = (lo + hi) // 2
        try:
            v = log.get(mid); c += 1
        except IndexError:
            hi = mid - 1
            continue
        if v == x:
            return mid, c
        if v < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, c


def fibonacci_search(a, x):
    n = len(a); f2, f1 = 0, 1; f = 1; c = 0
    while f < n:
        f2, f1, f = f1, f, f1 + f
    off = -1
    while f > 1:
        i = min(off + f2, n - 1); c += 1
        if a[i] < x:
            f, f1, f2 = f1, f2, f1 - f2; off = i
        elif a[i] > x:
            f, f1, f2 = f2, f1 - f2, f2 - (f1 - f2)    # shift two Fibonacci numbers down
        else:
            return i, c
    if f1 and off + 1 < n:
        c += 1
        if a[off + 1] == x:
            return off + 1, c
    return -1, c


def fib_rec(n):
    return n if n < 2 else fib_rec(n - 1) + fib_rec(n - 2)


def fib_iter(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def fib_memo(n, memo=None):
    memo = {} if memo is None else memo
    if n < 2:
        return n
    if n not in memo:
        memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]


def run():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    random.seed(5)
    selftest()
    lab = rows('lab_results.csv')
    pats = rows('patients.csv')
    er = rows('er_arrivals.csv')
    print(f'{len(lab)} lab results, {len(pats)} patients, {len(er)} ER rows\n')

    # ---- Part B ----
    def bench(title, data, algos, **kw):
        print(title)
        for name, fn in algos:
            t, _ = timed(lambda: fn(data, **kw) if kw else fn(data))
            print(f'   {name:<22}{t * 1000:>11.1f} ms')

    print('Part B: right sort for each job (median of 3)')
    levels = [int(r['triage_level']) for r in er]
    bench('1. ER list by triage level (keys 1-5):', levels,
          [('counting sort', counting_sort), ('insertion sort', insertion_sort), ('merge sort', merge_sort)])
    er_out = counting_sort(er, key=lambda r: int(r['triage_level']))
    for lv in range(1, 6):
        mins = [int(r['arrival_minute']) for r in er_out if int(r['triage_level']) == lv]
        kept = all(mins[i] <= mins[i + 1] for i in range(len(mins) - 1))
        print(f'   -> level {lv}: {len(mins)} patients, arrival minutes {mins[:5]} ..., arrival order kept: {kept}')
    ids = [int(r['patient_id']) for r in pats]
    bench(f'2. {len(ids)} patient IDs:', ids,
          [('radix base 10', radix_sort), ('merge sort', merge_sort), ('quick sort', quick_sort)])
    by_id = radix_sort(pats, key=lambda r: int(r['patient_id']))
    print('   -> first patients by ID:', [f"{r['patient_id']} {r['first_name']} {r['last_name']}" for r in by_id[:3]])
    vals = [float(r['norm_value']) for r in lab]
    bench(f'3. {len(vals)} lab values in [0,1):', vals,
          [('bucket sort', bucket_sort), ('merge sort', merge_sort), ('quick sort', quick_sort)])
    ordered = bucket_sort(vals)
    hist, i = [], 0
    for b in range(1, 11):                          # sorted data: one walk gives the histogram
        start = i
        while i < len(ordered) and (ordered[i] < b / 10 or b == 10):
            i += 1
        hist.append(i - start)
    print('   -> histogram (bins of width 0.1):', hist)
    ts = [int(r['timestamp_s']) for r in lab]
    bench(f'4. {len(ts)} nearly sorted timestamps:', ts,
          [('insertion sort', insertion_sort), ('tim sort', tim_sort), ('merge sort', merge_sort)])
    by_time = insertion_sort([(int(r['timestamp_s']), r['result_id']) for r in lab])
    print('   -> first results by time (timestamp, id):', by_time[:3], '... last:', by_time[-1])
    pairs = [(r['test_code'], float(r['norm_value'])) for r in lab]
    bench('5. by test code, then value:', pairs,
          [('merge sort', merge_sort), ('quick sort', quick_sort), ('tim sort', tim_sort)])
    by_code = merge_sort(pairs)
    start = 0
    for i in range(1, len(by_code) + 1):
        if i == len(by_code) or by_code[i][0] != by_code[start][0]:
            print(f'   -> {by_code[start][0]}: {i - start} results, values {by_code[start][1]} .. {by_code[i - 1][1]}')
            start = i
    t10, _ = timed(lambda: radix_sort(ids, base=10)); t16, _ = timed(lambda: radix_sort(ids, base=65536))
    print(f'   radix base 10: {t10 * 1000:.0f} ms, base 65536: {t16 * 1000:.0f} ms (analysis question a)')

    # ---- Part C ----
    print('\nPart C1: growth (median of 3)')
    sizes_small, sizes_big = [1000, 5000, 10000], [50000, 100000, 300000]
    result = {}
    names = list(ALL)
    base = [random.randint(0, 10 ** 6) for _ in range(300000)]
    for name in names + ['sorted() baseline']:
        result[name] = {}
        for n in sizes_small + sizes_big:
            if n in sizes_big and name not in ('merge', 'quick', 'comb', 'tim', 'sorted() baseline'):
                continue
            data = base[:n]
            if name == 'bucket':
                data = [x / (10 ** 6 + 1) for x in data]
            fn = sorted if name == 'sorted() baseline' else ALL[name]
            result[name][n] = timed(lambda: fn(data))[0]
        print(f'   {name:<18}' + ''.join(f'{n}:{t * 1000:>9.1f}ms ' for n, t in result[name].items()))
    plt.figure(figsize=(8, 5))
    for name, d in result.items():
        style = {'color': 'black', 'linestyle': '--'} if name == 'sorted() baseline' else {}
        plt.plot(list(d), list(d.values()), marker='o', label=name, **style)
    plt.xscale('log'); plt.yscale('log'); plt.xlabel('n'); plt.ylabel('seconds (median of 3)')
    plt.title('Sorting growth'); plt.legend(fontsize=7); plt.grid(True, alpha=.3)
    save_plot(plt, 'm5_sorting_growth.png')

    print('\nPart C2: quick sort pivot on already sorted data (n=3000)')
    sys.setrecursionlimit(20000)
    srt = list(range(3000))
    for p in ('first', 'random'):
        st = [0]; t, _ = timed(lambda: quick_sort(srt, p, st))
        print(f'   pivot={p:<7} max recursion depth {st[0]:>5}   {t * 1000:.1f} ms')

    print('\nPart C3: comb sort comparisons (n=10000 random)')
    for s in (1.1, 1.3, 2.0):
        st = [0]; comb_sort(base[:10000], s, st)
        print(f'   shrink {s}: {st[0]} comparisons')

    print('\nPart C4: stability (5000 rows sorted by timestamp, then by test code)')
    class Rec:                                  # compares by key only, keeps the row
        def __init__(self, k, row):
            self.k, self.row = k, row

        def __lt__(self, o):
            return self.k < o.k
    codes = []
    for r in lab:
        if r['test_code'] not in codes:
            codes.append(r['test_code'])
    sample = merge_sort([Rec(int(r['timestamp_s']), r) for r in lab[:5000]])
    sample = [x.row for x in sample]            # sorted by timestamp
    cidx = lambda r: codes.index(r['test_code'])
    for name, fn in ALL.items():
        if name in ('counting', 'radix'):
            out = fn(sample, key=cidx)
        elif name == 'bucket':
            out = fn(sample, key=lambda r: cidx(r) / len(codes))
        else:
            out = [x.row for x in fn([Rec(cidx(r), r) for r in sample])]
        bad = sum(1 for i in range(1, len(out))
                  if out[i]['test_code'] == out[i - 1]['test_code']
                  and int(out[i]['timestamp_s']) < int(out[i - 1]['timestamp_s']))
        print(f'   {name:<10}{"STABLE" if bad == 0 else "not stable":<12}({bad} out-of-order pairs)')

    # ---- Part D ----
    print('\nPart D: searching (10,000 lookups each)')
    rid = merge_sort([int(r['result_id'][1:]) for r in lab])
    n = len(rid)
    targets = [random.choice(rid) for _ in range(9500)] + [n + random.randint(0, 999) for _ in range(500)]
    log = MonitorLog(rid)
    tests = [('linear', lambda x: linear_search(rid, x)), ('jump', lambda x: jump_search(rid, x)),
             ('binary', lambda x: binary_search(rid, x)), ('exponential', lambda x: exponential_search(log, x)),
             ('fibonacci', lambda x: fibonacci_search(rid, x))]
    xs, ys = [], []
    for name, fn in tests:
        def one_pass():
            total = 0
            for x in targets:
                i, c = fn(x)
                assert (rid[i] == x) if i >= 0 else (x >= n)
                total += c
            return total
        t, cmp_total = timed(one_pass)
        print(f'   {name:<12}{t:>9.3f} s   {cmp_total / len(targets):>11.1f} comparisons per lookup')
        xs.append(name); ys.append(cmp_total / len(targets))
    plt.figure(figsize=(7, 4.5))
    plt.bar(xs, ys); plt.yscale('log'); plt.ylabel('average comparisons per lookup')
    plt.title(f'Search comparisons, n={n}, 10,000 lookups')
    save_plot(plt, 'm5_search_comparisons.png')

    print('\nFibonacci numbers, three versions (time for fib(27) / fib(900)):')
    for name, fn, arg in (('recursive', fib_rec, 27), ('iterative', fib_iter, 27), ('memoized', fib_memo, 27),
                          ('iterative', fib_iter, 900), ('memoized', fib_memo, 900)):
        t, _ = timed(lambda: fn(arg))
        print(f'   {name:<10} fib({arg}) {t * 1e6:>12.1f} us')


if __name__ == '__main__':
    run()
