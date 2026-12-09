"""DATA STRUCTURES used for speed and low memory:
 - SearchIndex (Trie): prefix search over thousands of terms in O(length of word), not O(number of terms).
 - top_k (min-heap): best K careers in O(n log k) instead of sorting everything.
Elsewhere: dict hash maps (CBN, DOM) give O(1) lookups; db.py keeps a running average (EMA) per skill so reading
a user's skills is O(#skills) instead of scanning every game ever played; SQL indexes make queries use B-trees."""
import heapq

class _Node:
    __slots__ = ("kids", "items")
    def __init__(self): self.kids, self.items = {}, []

class SearchIndex:
    def __init__(self): self.root = _Node()
    def add(self, key, item):
        for word in key.lower().split():              # index every word, so 'developer' finds 'Software Developer'
            n = self.root
            for ch in word: n = n.kids.setdefault(ch, _Node())
            n.items.append(item)
    def search(self, text, limit=10):
        sets = []
        for tok in text.lower().split():
            n = self.root
            for ch in tok:
                n = n.kids.get(ch)
                if n is None: return []
            found, stack = [], [n]
            while stack:
                x = stack.pop(); found += x.items; stack.extend(x.kids.values())
            sets.append(set(found))
        if not sets: return []
        return sorted(set.intersection(*sets))[:limit]

def top_k(items, k, key): return heapq.nlargest(k, items, key=key)
