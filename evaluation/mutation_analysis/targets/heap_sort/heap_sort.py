# type: ignore


def heapify(arr, size, root):
    """Ensures the subtree with root at index 'root' follows the max-heap property.

    Args:
        arr (list[int]): The list to be heapified.
        size (int): Size of the current heap within 'arr'.
        root (int): Current index to fix in the subtree.
    """
    largest = root
    left = 2 * root + 1
    right = 2 * root + 2

    if left < size and arr[left] > arr[largest]:
        largest = left

    if right < size and arr[right] > arr[largest]:
        largest = right

    if largest != root:
        arr[root], arr[largest] = arr[largest], arr[root]
        heapify(arr, size, largest)


def heap_sort(arr):
    """Sorts the list 'arr' in-place using the Heap Sort algorithm.

    Args:
        arr (List[int]): The list to be sorted.

    Returns:
        list[int]: The sorted list.
    """
    n = len(arr)

    # 1) Build a max heap
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)

    # 2) Extract elements from the heap one by one
    for i in range(n - 1, 0, -1):
        # Move the current root (largest) to the end
        arr[i], arr[0] = arr[0], arr[i]
        # Restore the heap property in the reduced heap
        heapify(arr, i, 0)

    return arr
