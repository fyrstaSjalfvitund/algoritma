"""Module 3: clinical tools - parentheses, postfix, undo stack, min stack, reverse."""
import random
import m1
from util import rows, lines

PREC = {'+': 1, '-': 1, '*': 2, '/': 2}


def check_balanced(f):
    """Returns the position of the first error, or -1 if balanced."""
    st = []
    for i, c in enumerate(f):
        if c == '(':
            st.append(i)
        elif c == ')':
            if not st:
                return i
            st.pop()
    return st[0] if st else -1


def tokens(f):
    out, i = [], 0
    while i < len(f):
        c = f[i]
        if c == ' ':
            i += 1
        elif c in PREC or c in '()':
            out.append(c); i += 1
        else:
            j = i
            while j < len(f) and f[j] not in PREC and f[j] not in '() ':
                j += 1
            out.append(f[i:j]); i = j
    return out


def to_postfix(f, trace=False):
    out, st = [], []
    for t in tokens(f):
        if t in PREC:
            while st and st[-1] in PREC and PREC[st[-1]] >= PREC[t]:
                out.append(st.pop())
            st.append(t)
        elif t == '(':
            st.append(t)
        elif t == ')':
            while st[-1] != '(':
                out.append(st.pop())
            st.pop()
        else:
            out.append(t)
        if trace:
            print(f'      read {t:<7} stack {st}  output {out}')
    while st:
        out.append(st.pop())
        if trace:
            print(f'      end          stack {st}  output {out}')
    return out


def evaluate(post, env):
    st = []
    for t in post:
        if t in PREC:
            b, a = st.pop(), st.pop()
            st.append(a + b if t == '+' else a - b if t == '-' else a * b if t == '*' else a / b)
        else:
            st.append(env[t] if t in env else float(t))
    return st[0]


class UndoStack:
    """Holds at most 10 changes; the 11th push drops the oldest."""
    def __init__(self, cap=10):
        self.cap, self.items = cap, []

    def push(self, x):
        if len(self.items) == self.cap:
            for i in range(1, self.cap):
                self.items[i - 1] = self.items[i]
            self.items.pop()
        self.items.append(x)

    def edit(self, rec, field, value):
        self.push((rec, field, rec[field]))
        rec[field] = value

    def undo(self):
        """Restores the last change; returns False if there is nothing to undo."""
        if not self.items:
            return False
        rec, field, old = self.items.pop()
        rec[field] = old
        return True


class MinStack:
    """Lecture version: the current minimum is pushed on a second stack with every push."""
    def __init__(self):
        self.data, self.mins = [], []

    def push(self, x):
        self.data.append(x)
        self.mins.append(x if not self.mins or x < self.mins[-1] else self.mins[-1])

    def pop(self):
        self.mins.pop()
        return self.data.pop()

    def get_min(self):
        return self.mins[-1]


def ask(prompt, default):
    try:
        s = input(f'{prompt} [{default}]: ').strip()
        v = float(s) if s else default
    except (EOFError, ValueError):
        print(f'\n   using {default}')
        return default
    if v <= 0:
        print(f'   must be positive, using {default}')
        return default
    return v


def run():
    print('1/2. dose formulas')
    env = {'weight': ask('weight (kg)', 20.0), 'age': ask('age (years)', 6.0), 'height': ask('height (cm)', 115.0)}
    for f in lines('dose_formulas.txt'):
        pos = check_balanced(f)
        if pos >= 0:
            print(f'   REJECT  {f}   (parenthesis error at position {pos})')
        else:
            post = to_postfix(f)
            try:
                print(f'   OK      {f}   postfix: {" ".join(post)}   = {evaluate(post, env):.2f}')
            except ZeroDivisionError:
                print(f'   REJECT  {f}   (division by zero for these values)')
    print('   step by step for (weight - 5) * 4 / (age + 3):')
    to_postfix('(weight - 5) * 4 / (age + 3)', trace=True)

    print('3. undo stack (max 10 changes), editing patient records from Module 1')
    root = None                                     # Module 1 BST holds the records
    for r in rows('patients.csv')[:1000]:
        if m1.valid_id(r['patient_id']):
            root = m1.insert_iter(root, int(r['patient_id']), r)
    rec = m1.search_iter(root, root.key).rec
    u = UndoStack()
    print(f'   patient {rec["patient_id"]}, first name: {rec["first_name"]}')
    for i in range(1, 13):
        u.edit(rec, 'first_name', f'Edit{i}')
    print(f'   after 12 edits: {rec["first_name"]}, stack holds {len(u.items)} changes (2 oldest dropped)')
    u.undo()
    print(f'   undo -> {rec["first_name"]}')
    while u.undo():
        pass
    print(f'   undo until empty -> {rec["first_name"]}')

    print('4. SpO2 min stack: 1000 readings, minimum shown after each pop (runs of equal values)')
    random.seed(3)
    ms = MinStack()
    for _ in range(1000):
        ms.push(random.randint(85, 100))
    mins = []
    for _ in range(1000):
        ms.pop()
        mins.append(ms.get_min() if ms.mins else 'empty')
    i = 0
    while i < 1000:
        j = i
        while j + 1 < 1000 and mins[j + 1] == mins[i]:
            j += 1
        print(f'   after pops {i + 1}-{j + 1}: min {mins[i]}')
        i = j + 1

    print('5. reverse a name three ways')
    name = rec['last_name']
    st = []
    for c in name:
        st.append(c)
    by_stack = ''
    while st:
        by_stack += st.pop()
    by_loop = ''
    for c in name:
        by_loop = c + by_loop
    print(f'   {name} -> slicing {name[::-1]}, loop {by_loop}, stack {by_stack}')


if __name__ == '__main__':
    run()
