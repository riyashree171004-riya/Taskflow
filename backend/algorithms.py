def insertion_sort(records, key):
    """Sorts a list of dicts in place by record[key]."""
    for i in range(1, len(records)):
        current = records[i]
        j = i - 1
        while j >= 0 and records[j][key] > current[key]:
            records[j + 1] = records[j]
            j -= 1
        records[j + 1] = current


def binary_search(sorted_records, target_value, key):
    """Returns index of record whose record[key] == target_value, or -1 if not found."""
    low = 0
    high = len(sorted_records) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_value = sorted_records[mid][key]

        if mid_value == target_value:
            return mid
        elif mid_value < target_value:
            low = mid + 1
        else:
            high = mid - 1

    return -1


def linear_search(records, target_value, key):
    """Scans every record in order, returns index of first match, or -1 if absent."""
    for i, record in enumerate(records):
        if record[key] == target_value:
            return i
    return -1

def insertion_sort_count(records, key):
    """Same as insertion_sort but returns only the comparison count (int)."""
    comparisons = 0
    for i in range(1, len(records)):
        current = records[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if records[j][key] > current[key]:
                records[j + 1] = records[j]
                j -= 1
            else:
                break
        records[j + 1] = current
    return comparisons


def binary_search_count(sorted_records, target_value, key):
    """Same as binary_search but returns {'index': ..., 'comparison_count': ...}."""
    low = 0
    high = len(sorted_records) - 1
    comparisons = 0

    while low <= high:
        mid = (low + high) // 2
        mid_value = sorted_records[mid][key]
        comparisons += 1

        if mid_value == target_value:
            return {"index": mid, "comparison_count": comparisons}
        elif mid_value < target_value:
            low = mid + 1
        else:
            high = mid - 1

    return {"index": -1, "comparison_count": comparisons}


def linear_search_count(records, target_value, key):
    """Same as linear_search but returns {'index': ..., 'comparison_count': ...}."""
    comparisons = 0
    for i, record in enumerate(records):
        comparisons += 1
        if record[key] == target_value:
            return {"index": i, "comparison_count": comparisons}
    return {"index": -1, "comparison_count": comparisons}