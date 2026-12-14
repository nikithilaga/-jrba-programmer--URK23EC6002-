"""Task 1 - search, sort and route functions for Vaigai Parcel Service."""

# AI-assisted (Claude), checked by me
def binary_search(sorted_items, target):
    """Return the index of target in an ascending list with no repeats, or -1 if absent."""
    low, high = 0, len(sorted_items) - 1
    while low <= high:                      # <= so a one-item range is still checked
        mid = (low + high) // 2
        value = sorted_items[mid]
        if value == target:
            return mid
        if value < target:
            low = mid + 1                   # target can only be in the right half
        else:
            high = mid - 1                  # target can only be in the left half
    return -1


# AI-assisted (Claude), checked by me
def merge_sort(items, key=None):
    """Return a new list sorted ascending by key(item) (or the item itself); stable."""
    if key is None:
        key = _identity
    items = list(items)                     # work on a copy: the caller's list is never changed
    if len(items) <= 1:
        return items
    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    return _merge(left, right, key)


def _identity(item):
    """Return the item unchanged (default sort key)."""
    return item


# AI-assisted (Claude), checked by me
def _merge(left, right, key):
    """Merge two sorted lists into one sorted list, keeping equal items in left-first order."""
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # "<=" (not "<") takes from the left list on a tie - this is what makes the sort stable
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# AI-assisted (Claude), checked by me
def find_duplicates(ids):
    """Return the ids that appear more than once, each listed once, sorted A-Z."""
    seen = set()
    repeated = set()
    for parcel_id in ids:                   # one pass, O(1) set look-ups -> O(n)
        if parcel_id in seen:
            repeated.add(parcel_id)
        else:
            seen.add(parcel_id)
    return merge_sort(repeated)


# AI-assisted (Claude), checked by me
def top_k_heaviest(parcels, k):
    """Return the ids of the k heaviest (id, weight) pairs, heaviest first, ties by smaller id."""
    if k <= 0:
        return []
    # Sort key: heaviest first (negative weight), then smaller id first on equal weight
    ranked = merge_sort(parcels, key=lambda parcel: (-parcel[1], parcel[0]))
    return [parcel_id for parcel_id, _ in ranked[:k]]   # slicing past the end returns all
