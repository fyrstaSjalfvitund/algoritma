"""Module 4: doubly linked timeline and Floyd loop detection."""
from util import rows
from m5 import merge_sort


class Visit:
    def __init__(self, ts, rid):
        self.ts, self.rid, self.prev, self.next = ts, rid, None, None


class Timeline:
    def __init__(self):
        self.head = self.tail = None

    def append(self, ts, rid):
        n = Visit(ts, rid)
        if self.tail is None:
            self.head = self.tail = n
        else:
            n.prev, self.tail.next = self.tail, n
            self.tail = n

    def insert_in_order(self, ts, rid):
        cur = self.head
        while cur and cur.ts <= ts:
            cur = cur.next
        if cur is None:
            return self.append(ts, rid)
        n = Visit(ts, rid)
        n.next, n.prev = cur, cur.prev
        if cur.prev: cur.prev.next = n
        else: self.head = n
        cur.prev = n

    def search(self, ts):
        cur = self.head
        while cur and cur.ts != ts:
            cur = cur.next
        return cur

    def search_day(self, day):                  # day 1 = first 86400 seconds
        out, cur = [], self.head
        while cur:
            if cur.ts // 86400 + 1 == day:
                out.append(cur.rid)
            cur = cur.next
        return out

    def remove(self, ts):
        n = self.search(ts)
        if n is None:
            return False
        if n.prev: n.prev.next = n.next
        else: self.head = n.next
        if n.next: n.next.prev = n.prev
        else: self.tail = n.prev
        return True

    def reverse(self):                          # in place: swap prev/next of every node
        cur = self.head
        while cur:
            cur.prev, cur.next = cur.next, cur.prev
            cur = cur.prev
        self.head, self.tail = self.tail, self.head

    def show(self):
        out, cur = [], self.head
        while cur:
            out.append(cur.ts); cur = cur.next
        return out


class DNode:
    def __init__(self, name):
        self.name, self.next = name, None


def floyd(head):
    """Returns the node where the loop starts, or None."""
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            slow = head
            while slow is not fast:
                slow, fast = slow.next, fast.next
            return slow
    return None


def run():
    lab = rows('lab_results.csv')
    counts = {}
    for r in lab:
        counts[r['patient_id']] = counts.get(r['patient_id'], 0) + 1
    pid = max(counts, key=counts.get)
    tl = Timeline()
    mine = merge_sort([(int(r['timestamp_s']), r['result_id']) for r in lab if r['patient_id'] == pid])
    late_ts, late_id = mine[len(mine) // 2]         # one result that "arrives late"
    for ts, rid in mine:
        if rid != late_id:
            tl.append(ts, rid)
    print(f'timeline of patient {pid}: {len(mine)} visits')
    print('   appended (late one missing):', tl.show())
    tl.insert_in_order(late_ts, late_id)
    print(f'   after insert_in_order({late_ts}):', tl.show())
    day = late_ts // 86400 + 1
    print(f'   search by date, day {day}: {tl.search_day(day)}')
    print('   search by time', late_ts, '->', tl.search(late_ts).rid, '; remove it ->', tl.remove(late_ts), tl.show())
    tl.reverse()
    print('   reversed in place (newest first):', tl.show())

    chains = {}
    for r in rows('referrals.csv'):
        chains.setdefault(r['chain_id'], []).append(r)
    loops = 0
    for cid, rs in chains.items():
        nodes = {}
        for r in rs:
            nodes.setdefault(r['doctor'], DNode(r['doctor']))
        for r in rs:
            nodes[r['doctor']].next = nodes.get(r['refers_to'])
        start = floyd(nodes[rs[0]['doctor']])
        if start:
            loops += 1
            print(f'   chain {cid}: LOOP, starts at {start.name}')
    print(f'{loops} of {len(chains)} chains contain a loop')


if __name__ == '__main__':
    run()
