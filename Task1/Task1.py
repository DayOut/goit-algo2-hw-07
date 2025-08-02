import random
import time
from copy import deepcopy
from typing import Optional, Tuple, Dict, Any, List

class Node:
    def __init__(self, key: Any, value: Any):
        self.data: Tuple[Any, Any] = (key, value)
        self.next: Optional['Node'] = None
        self.prev: Optional['Node'] = None

class DoublyLinkedList:
    def __init__(self):
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None

    def push(self, key: Any, value: Any) -> Node:
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node: Node) -> None:
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = node.next = None

    def move_to_front(self, node: Node) -> None:
        if node != self.head:
            self.remove(node)
            node.next = self.head
            if self.head:
                self.head.prev = node
            self.head = node
            node.prev = None

    def remove_last(self) -> Optional[Node]:
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None

class LRUCache:
    """Простий LRU-кеш на базі словника і двозв'язаного списку."""
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache: Dict[Any, Node] = {}
        self.list = DoublyLinkedList()

    def get(self, key: Any) -> Any:
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.data[1]
        return -1

    def put(self, key: Any, value: Any) -> None:
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.data[0]]
            new_node = self.list.push(key, value)
            self.cache[key] = new_node

def range_sum_no_cache(array: List[int], left: int, right: int) -> int:
    """Повертає суму без кешу."""
    return sum(array[left:right + 1])

def update_no_cache(array: List[int], index: int, value: int) -> None:
    """Оновлює елемент без кешу."""
    array[index] = value

def range_sum_with_cache(array: List[int], left: int, right: int, cache: LRUCache) -> int:
    key = (left, right)
    cached_value = cache.get(key)
    if cached_value != -1:
        return cached_value
    result = sum(array[left:right + 1])
    cache.put(key, result)
    return result

def update_with_cache(array: List[int], index: int, value: int, cache: LRUCache) -> None:
    array[index] = value
    keys_to_delete = [key for key in cache.cache if key[0] <= index <= key[1]]
    for key in keys_to_delete:
        del cache.cache[key]

def make_queries(n: int, q: int, hot_pool: int = 30, p_hot: float = 0.95, p_update: float = 0.03) -> List[Tuple[str, int, int]]:
    hot = [(random.randint(0, n // 2), random.randint(n // 2, n - 1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries

def run_queries_no_cache(array: List[int], queries: List[Tuple[str, int, int]]) -> None:
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_no_cache(array, left, right)
        elif query[0] == "Update":
            _, idx, val = query
            update_no_cache(array, idx, val)

def run_queries_with_cache(array: List[int], queries: List[Tuple[str, int, int]], cache: LRUCache) -> None:
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_with_cache(array, left, right, cache)
        elif query[0] == "Update":
            _, idx, val = query
            update_with_cache(array, idx, val, cache)

def print_table(results: List[Tuple[str, float]]) -> None:
    print(f"{'Метод':<12} | {'Час виконання':^14}")
    print("-" * 29)
    for name, elapsed in results:
        print(f"{name:<12} | {elapsed:^14.2f} c")

if __name__ == "__main__":
    N = 100_000
    Q = 50_000
    K = 1000

    array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(n=N, q=Q)

    print(f"{'Метод':<12} | {'Час виконання':^14}")
    print("-" * 29)

    # No cache
    print(f"{'Без кешу':<12} | {'В процесі...':^14}", end="")
    array1 = deepcopy(array)
    start = time.perf_counter()
    run_queries_no_cache(array1, queries)
    elapsed = time.perf_counter() - start
    print(f"\r{'Без кешу':<12} | {elapsed:^12.2f} c")

    # With cache
    print(f"{'LRU-кеш':<12} | {'В процесі...':^14}", end="")
    array2 = deepcopy(array)
    cache = LRUCache(K)
    start = time.perf_counter()
    run_queries_with_cache(array2, queries, cache)
    elapsed = time.perf_counter() - start
    print(f"\r{'LRU-кеш':<12} | {elapsed:^12.2f} c")
