import time
from database import SessionLocal
import models
from algorithms import insertion_sort_count, binary_search_count, linear_search_count

PRIORITY_RANK = {"low": 1, "medium": 2, "high": 3}


def get_task_dicts(limit):
    db = SessionLocal()
    try:
        tasks = db.query(models.Task).limit(limit).all()
        return [
            {
                "id": t.id,
                "title": t.title,
                "priority": t.priority.value,
                "_rank": PRIORITY_RANK[t.priority.value],
            }
            for t in tasks
        ]
    finally:
        db.close()


def run_benchmark(size):
    print(f"\n=== Dataset size: {size} ===")

    # ---------- insertion_sort_count ----------
    records = get_task_dicts(size)
    comparisons = insertion_sort_count(records, "_rank")
    print(f"insertion_sort_count: {comparisons} comparisons (sorted by priority rank)")

    # ---------- binary_search_count ----------
    # records is already sorted from insertion_sort_count above
    target_id = records[len(records) // 2]["id"]  # pick a real existing id
    # search must be done on the SAME key it's sorted by -> use title (sorted separately)
    title_records = get_task_dicts(size)
    insertion_sort_count(title_records, "title")  # sort by title first (not counted here)
    target_title = title_records[len(title_records) // 2]["title"]
    result = binary_search_count(title_records, target_title, "title")
    print(f"binary_search_count: index={result['index']}, comparisons={result['comparison_count']}")

    # ---------- linear_search_count ----------
    unsorted_records = get_task_dicts(size)
    target_title2 = unsorted_records[-1]["title"]  # last element = worst case for linear
    result2 = linear_search_count(unsorted_records, target_title2, "title")
    print(f"linear_search_count: index={result2['index']}, comparisons={result2['comparison_count']}")


if __name__ == "__main__":
    for size in [10, 500, 3000]:
        run_benchmark(size)