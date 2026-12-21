"""Module 2: ER triage - circular queue, deque, queue from two stacks, FizzBuzz."""
from util import rows

CAP = 40
DOCTORS, CONSULT = 2, 6


class CircularDeque:
    """Bounded circular queue (lecture version): n = cap+1 slots, empty: front==rear, full: (rear+1)%n==front."""
    def __init__(self, cap):
        self.n = cap + 1
        self.a = [None] * self.n
        self.front = self.rear = 0

    def __len__(self):
        return (self.rear - self.front) % self.n

    def is_full(self):
        return (self.rear + 1) % self.n == self.front

    def enqueue(self, x):                       # add at rear
        if self.is_full():
            raise IndexError('queue is full')
        self.rear = (self.rear + 1) % self.n
        self.a[self.rear] = x

    def dequeue(self):                          # remove from front
        if not len(self):
            raise IndexError('queue is empty')
        self.front = (self.front + 1) % self.n
        return self.a[self.front]

    def push_front(self, x):
        if self.is_full():
            raise IndexError('queue is full')
        self.a[self.front] = x
        self.front = (self.front - 1) % self.n

    def pop_back(self):                         # remove from rear
        if not len(self):
            raise IndexError('queue is empty')
        x = self.a[self.rear]
        self.rear = (self.rear - 1) % self.n
        return x


class TwoStackQueue:
    """Same interface, built from two stacks (Python lists used only with append/pop)."""
    def __init__(self, cap):
        self.cap = cap
        self.inbox, self.outbox = [], []

    def __len__(self):
        return len(self.inbox) + len(self.outbox)

    def is_full(self):
        return len(self) == self.cap

    def enqueue(self, x):
        self.inbox.append(x)

    def dequeue(self):                          # amortized O(1): an item is moved once between stacks
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())
        return self.outbox.pop()

    def push_front(self, x):                    # the front is the top of the outbox
        self.outbox.append(x)

    def pop_back(self):
        if not self.inbox:
            while self.outbox:
                self.inbox.append(self.outbox.pop())
        return self.inbox.pop()


def simulate(make_queue, arrivals, doctors=DOCTORS):
    qs = {lv: make_queue(CAP) for lv in range(1, 6)}
    waits = {lv: [] for lv in range(1, 6)}
    served, left, diversions, moved = [], 0, [], None
    free_at = [0] * doctors
    i, t = 0, 0
    while i < len(arrivals) or any(len(q) for q in qs.values()) or max(free_at) > t:
        while i < len(arrivals) and arrivals[i][0] == t:
            _, pid, lv, outcome = arrivals[i]; i += 1
            ahead = sum(len(qs[l]) for l in range(1, lv + 1))
            if qs[lv].is_full():
                diversions.append((t, pid, lv))             # ambulance diversion log
                continue
            qs[lv].enqueue((t, pid))
            if outcome == 'left' and ahead > 10:
                qs[lv].pop_back(); left += 1
        if t == 300 and len(qs[3]) and not qs[2].is_full():
            moved = qs[3].dequeue()
            qs[2].push_front(moved)
        for d in range(doctors):
            if free_at[d] <= t:
                for lv in range(1, 6):
                    if len(qs[lv]):
                        arr, pid = qs[lv].dequeue()
                        waits[lv].append(t - arr); served.append(pid)
                        free_at[d] = t + CONSULT
                        break
        t += 1
    return waits, served, left, diversions, moved


def fizzbuzz():
    out = []
    for h in range(1, 25):
        if h % 3 == 0 and h % 5 == 0: out.append('FULL ROUND')
        elif h % 3 == 0: out.append('VITALS')
        elif h % 5 == 0: out.append('MEDS')
        else: out.append(str(h))
    return out


def report(res, title):
    waits, served, left, div, moved = res
    print(title)
    for lv in range(1, 6):
        w = waits[lv]
        print(f'   level {lv}: {len(w):>3} seen, avg wait {sum(w) / len(w) if w else 0:6.1f} min, max {max(w) if w else 0}')
    print(f'   left: {left}, ambulance diversions: {len(div)}')
    for t, pid, lv in div[:5]:
        print(f'   minute {t:>4}: AMBULANCE DIVERSION, patient {pid} (level {lv} queue full)')
    if len(div) > 5:
        print(f'   ... {len(div) - 5} more diversion events')
    print(f'   minute 300: ' + (f'patient {moved[1]} moved from level 3 to the front of level 2'
                                if moved else 'nobody to move (level 3 empty or level 2 full)'))


def run():
    arr = [(int(r['arrival_minute']), r['patient_id'], int(r['triage_level']), r['outcome'])
           for r in rows('er_arrivals.csv')]
    r1 = simulate(CircularDeque, arr)
    report(r1, 'Simulation with circular deques (2 doctors):')
    r2 = simulate(TwoStackQueue, arr)
    print('Two-stack queue gives identical results:', r1 == r2)
    report(simulate(CircularDeque, arr, doctors=1), 'One doctor (analysis b):')
    print('Nurse rounds:', ' '.join(fizzbuzz()))


if __name__ == '__main__':
    run()
