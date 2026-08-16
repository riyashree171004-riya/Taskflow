from algorithms import (
    insertion_sort,
    binary_search,
    linear_search,
    insertion_sort_count,
    binary_search_count,
    linear_search_count,
)


def run_check(case_name, result, expected):
    if result == expected:
        print(f"PASS: {case_name}")
    else:
        print(f"FAIL: {case_name} - expected {expected}, got {result}")


# ---------- Case 1: insertion_sort on empty list ----------
records = []
insertion_sort(records, "value")
run_check("insertion_sort empty list", records, [])

# ---------- Case 2: insertion_sort on single-element list ----------
records = [{"value": 5}]
insertion_sort(records, "value")
run_check("insertion_sort single element", records, [{"value": 5}])

# ---------- Case 3, 4, 5: binary_search finds first/last/middle of sorted distinct values ----------
sorted_list = [{"value": 10}, {"value": 20}, {"value": 30}, {"value": 40}, {"value": 50}]

result = binary_search(sorted_list, 10, "value")
run_check("binary_search finds first index", result, 0)

result = binary_search(sorted_list, 50, "value")
run_check("binary_search finds last index", result, 4)

result = binary_search(sorted_list, 30, "value")
run_check("binary_search finds middle index", result, 2)

# ---------- Case 6: binary_search returns not-found when target absent ----------
result = binary_search(sorted_list, 999, "value")
run_check("binary_search not found", result, -1)

# ---------- Case 7: insertion_sort_count leaves list sorted + returns positive int ----------
records = [{"value": 3}, {"value": 1}, {"value": 2}]
count = insertion_sort_count(records, "value")
sorted_correctly = records == [{"value": 1}, {"value": 2}, {"value": 3}]
is_positive_int = isinstance(count, int) and count > 0
run_check("insertion_sort_count sorts correctly", sorted_correctly, True)
run_check("insertion_sort_count returns positive int", is_positive_int, True)

# ---------- Case 8: binary_search_count returns correct index + positive comparison_count ----------
sorted_list2 = [{"value": 1}, {"value": 2}, {"value": 3}, {"value": 4}, {"value": 5}]
result = binary_search_count(sorted_list2, 4, "value")
run_check("binary_search_count correct index", result["index"], 3)
run_check(
    "binary_search_count positive comparisons",
    isinstance(result["comparison_count"], int) and result["comparison_count"] > 0,
    True,
)

# ---------- Case 9: linear_search_count on absent value ----------
records2 = [{"value": 1}, {"value": 2}, {"value": 3}]
result2 = linear_search_count(records2, 999, "value")
run_check("linear_search_count not found index", result2["index"], -1)
run_check("linear_search_count comparisons equals length", result2["comparison_count"], len(records2))