import csv, os, sys, time

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')  # main.py may change it
GRAFIK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grafik')


def rows(name):
    with open(os.path.join(DATA, name), newline='') as f:
        return list(csv.DictReader(f))


def lines(name):
    with open(os.path.join(DATA, name)) as f:
        return [l.rstrip('\n') for l in f if l.strip()]


def timed(fn, repeat=3):
    """Run fn `repeat` times; return (median seconds, last result)."""
    ts = []
    for _ in range(repeat):
        t = time.perf_counter()
        r = fn()
        ts.append(time.perf_counter() - t)
    for i in range(1, len(ts)):          # tiny insertion sort for the median
        x = ts[i]; j = i - 1
        while j >= 0 and x < ts[j]:
            ts[j + 1] = ts[j]; j -= 1
        ts[j + 1] = x
    return ts[len(ts) // 2], r


def save_plot(plt, name):
    os.makedirs(GRAFIK, exist_ok=True)
    plt.savefig(os.path.join(GRAFIK, name), dpi=110, bbox_inches='tight')
    plt.close()
