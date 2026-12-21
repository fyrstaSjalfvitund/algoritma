"""Module 8: pharmacy, data exchange, genomics."""
import os, random, sys
from util import rows, lines, timed, GRAFIK
from m5 import merge_sort


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def merge_lists(a, b):                              # O(n + m)
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]: out.append(a[i]); i += 1
        else: out.append(b[j]); j += 1
    return out + a[i:] + b[j:]


def intersect_two_pointer(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]: out.append(a[i]); i += 1; j += 1
        elif a[i] < b[j]: i += 1
        else: j += 1
    return out


def intersect_set(a, b):
    s = set(a)
    return [x for x in b if x in s]


def move_zeros(a):                                  # in place, keeps order of the others
    w = 0
    for r in range(len(a)):
        if a[r] != 0:
            a[w], a[r] = a[r], a[w]; w += 1
    return a


def rightmost_digit(s):
    for i in range(len(s) - 1, -1, -1):
        if '0' <= s[i] <= '9':
            return s[i]
    return None


def caesar(text, key):
    out = ''
    for c in text:
        if 'a' <= c <= 'z': out += chr((ord(c) - 97 + key) % 26 + 97)
        elif 'A' <= c <= 'Z': out += chr((ord(c) - 65 + key) % 26 + 65)
        else: out += c
    return out


COMP = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}


def rc_palindromes(seq, L):
    pos = []
    for i in range(len(seq) - L + 1):
        w = seq[i:i + L]; ok = True
        for k in range(L // 2):
            if COMP[w[k]] != w[L - 1 - k]:
                ok = False; break
        if ok:
            pos.append(i)
    return pos


def run():
    random.seed(8)
    # ---- Pharmacy ----
    drugs = rows('drugs.csv')
    di = {d['drug_code']: i for i, d in enumerate(drugs)}
    cost = [float(d['unit_cost_tl']) for d in drugs]
    pres = rows('prescriptions.csv')
    pidx = {}
    for r in pres:
        if r['patient_id'] not in pidx:
            pidx[r['patient_id']] = len(pidx)
    P, D = len(pidx), len(drugs)
    dense = [[0] * D for _ in range(P)]
    for r in pres:
        dense[pidx[r['patient_id']]][di[r['drug_code']]] = int(r['doses_per_day'])
    sparse = [(i, j, dense[i][j]) for i in range(P) for j in range(D) if dense[i][j]]
    mem_d = sys.getsizeof(dense) + sum(sys.getsizeof(r) for r in dense)
    mem_s = sys.getsizeof(sparse) + sum(sys.getsizeof(t) for t in sparse)
    print(f'1. sparse matrix: {P} patients x {D} drugs = {P * D} cells, {len(sparse)} non-zero '
          f'({100 * len(sparse) / (P * D):.1f}%); memory dense {mem_d} B, sparse triples {mem_s} B')

    daily = [sum(dense[i][j] * cost[j] for j in range(D)) for i in range(P)]
    daily_s = [0.0] * P
    for i, j, v in sparse:
        daily_s[i] += v * cost[j]
    print(f'2. daily cost = matrix x cost vector: total {sum(daily):.1f} TL, sparse gives same: '
          f'{all(abs(a - b) < 1e-9 for a, b in zip(daily, daily_s))}')
    T = [[dense[i][j] for i in range(P)] for j in range(D)]
    print('   transpose -> total daily doses per drug (stock order):', {drugs[j]['drug_code']: sum(T[j]) for j in range(D)})
    extra = [[random.randint(1, 3) if random.random() < 0.05 else 0 for _ in range(D)] for _ in range(P)]
    total = [[dense[i][j] + extra[i][j] for j in range(D)] for i in range(P)]
    print(f'   plus random emergency doses (matrix addition): {sum(sum(r) for r in extra)} extra doses, '
          f'new total {sum(sum(r) for r in total)}')

    interval = [int(d['interval_hours']) for d in drugs]
    per = {}
    for r in pres:
        per.setdefault(r['patient_id'], []).append(di[r['drug_code']])
    table = {}
    for plist in per.values():
        for x in range(len(plist)):
            for y in range(x + 1, len(plist)):
                a, b = interval[plist[x]], interval[plist[y]]
                lo, hi = (a, b) if a < b else (b, a)
                table[(lo, hi)] = table.get((lo, hi), 0) + 1
    report = []
    for p, plist in per.items():
        if len(plist) < 2:
            continue
        parts = []
        for x in range(len(plist)):
            for y in range(x + 1, len(plist)):
                a, b = interval[plist[x]], interval[plist[y]]
                hours = list(range(0, 24, a * b // gcd(a, b)))
                parts.append(f'{drugs[plist[x]]["drug_code"]}&{drugs[plist[y]]["drug_code"]} at hours {hours}')
        report.append(f'patient {p}: ' + '; '.join(parts))
    os.makedirs(GRAFIK, exist_ok=True)
    with open(os.path.join(GRAFIK, 'dose_times.txt'), 'w') as f:
        f.write('\n'.join(report))
    print(f'3. coinciding doses for each of {len(report)} patients on 2+ drugs saved to grafik/dose_times.txt, first 3:')
    for line in report[:3]:
        print('   ' + line)
    print(f'3. dose timing: {sum(1 for v in per.values() if len(v) >= 2)} patients take 2+ drugs; coinciding hours per interval pair:')
    for (a, b), cnt in table.items():
        l = a * b // gcd(a, b)
        print(f'   every {a}h & every {b}h: gcd {gcd(a, b)}, lcm {l}h -> together at hours {list(range(0, 24, l))}  ({cnt} drug pairs)')

    # ---- Data exchange ----
    card = [int(x) for x in lines('cardiology_visits.txt')]
    neur = [int(x) for x in lines('neurology_visits.txt')]
    if any(card[i] > card[i + 1] for i in range(len(card) - 1)): card = merge_sort(card)
    if any(neur[i] > neur[i + 1] for i in range(len(neur) - 1)): neur = merge_sort(neur)
    merged = merge_lists(card, neur)
    print(f'\n1. merged sorted lists: {len(card)} + {len(neur)} = {len(merged)}, sorted: '
          f'{all(merged[i] <= merged[i + 1] for i in range(len(merged) - 1))}')
    t1, a1 = timed(lambda: intersect_two_pointer(card, neur)); t2, a2 = timed(lambda: intersect_set(card, neur))
    print(f'2. patients seen by both: {len(a1)}; two-pointer {t1 * 1000:.2f} ms, set method {t2 * 1000:.2f} ms, same result: {a1 == a2}')
    sched = [int(x) for x in lines('clinic_schedule.txt')[0].split()]
    zeros = sched.count(0)
    move_zeros(sched)
    print(f'3. clinic schedule: {zeros} no-shows moved to the end in place: ...{sched[-zeros - 2:]}')
    print('4. bed number = rightmost digit of each note:')
    for s in lines('bed_notes.txt'):
        print(f'   {s:<45} -> {rightmost_digit(s)}')
    names = [r['first_name'] + ' ' + r['last_name'] for r in rows('patients.csv')[:3]]
    enc = [caesar(n, 7) for n in names]
    print('5. caesar key 7:', list(zip(names, enc)), '-> decrypted:', [caesar(e, -7) for e in enc])
    print('   brute force on', enc[0] + ':', ' | '.join(f'{k}:{caesar(enc[0], -k)}' for k in range(26)))
    print('   Only 25 keys exist, so anyone can try them all in microseconds and read the names.'
          ' Letter frequencies are preserved, so it is not acceptable for real patient data.')

    # ---- Genomics ----
    samples, cur = {}, None
    for l in lines('dna_samples.txt'):
        if l.startswith('>'):
            cur = l[1:]; samples[cur] = ''
        else:
            samples[cur] += l
    print('\ngenomics: positions (0-based) of reverse-complement palindromes')
    for name, seq in samples.items():
        print(f'   {name} (len {len(seq)}): 6-letter {rc_palindromes(seq, 6)}  8-letter {rc_palindromes(seq, 8)}')


if __name__ == '__main__':
    run()
