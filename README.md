# TaskFlow

A full-stack task-and-project management platform with a FastAPI backend, HTML/CSS/JS dashboard, a hand-rolled sorting/search algorithms engine, and an AI-assisted quick-add feature.

## Setup Instructions

### 1. Navigate to backend
### 2. Create and activate a virtual environment
### 3. Install dependencies
### 4. Run the app (two-process run)

**Start the backend:**
Backend runs at `http://127.0.0.1:8000`

**Serve the frontend (separate step):**
Open `frontend/index.html` using VS Code's "Live Server" extension (or any static server on port 5500).
Frontend runs at `http://127.0.0.1:5500`

The backend's CORS config allows requests from `http://127.0.0.1:5500` and `http://localhost:5500`.

### 5. (Optional) Seed sample data for benchmarking
### 6. Run algorithm checks
### 7. Run benchmark

## API Endpoints

### Users

**POST /users** — Create a user
Request:
```json
{ "name": "Rahul Sharma", "email": "rahul@example.com" }
```
Response (201):
```json
{ "id": 1, "name": "Rahul Sharma", "email": "rahul@example.com" }
```

**GET /users** — List all users
Response (200):
```json
[{ "id": 1, "name": "Rahul Sharma", "email": "rahul@example.com" }]
```

### Projects

**POST /projects** — Create a project
Request:
```json
{ "name": "Dark Store Pod A", "owner_id": 1 }
```
Response (201):
```json
{ "id": 1, "name": "Dark Store Pod A", "owner_id": 1 }
```

**GET /projects** — List all projects
Response (200):
```json
[{ "id": 1, "name": "Dark Store Pod A", "owner_id": 1 }]
```

### Tasks (CRUD)

**POST /tasks** — Create a task
Request:
```json
{ "title": "Restock shelves", "priority": "high", "due_date": "2026-08-10", "project_id": 1 }
```
Response (201):
```json
{ "id": 1, "title": "Restock shelves", "priority": "high", "due_date": "2026-08-10", "project_id": 1 }
```

**GET /tasks** — List all tasks (optional `?sort=priority` uses insertion_sort)
Response (200):
```json
[{ "id": 1, "title": "Restock shelves", "priority": "high", "due_date": "2026-08-10", "project_id": 1 }]
```

**GET /tasks/{id}** — Get a single task by id
Response (200): same shape as above. Response (404) if not found:
```json
{ "detail": "Task not found" }
```

**PUT /tasks/{id}** — Update a task (partial update)
Request:
```json
{ "title": "Restock shelves urgently" }
```
Response (200): updated task object.

**DELETE /tasks/{id}** — Delete a task
Response (200):
```json
{ "message": "Task deleted successfully" }
```

### Statistics

**GET /projects/{project_id}/stats** — Task count and count-by-priority for a project (uses SQL COUNT + GROUP BY)
Response (200):
```json
{ "project_id": 1, "total_tasks": 4, "count_by_priority": { "medium": 4 } }
```

### Sorted List & Search

**GET /tasks?sort=priority** — Returns tasks sorted by priority using insertion_sort (low → high)

**GET /tasks/search?title=<exact title>&algo=binary|linear** — Finds a task by exact title using binary_search (default) or linear_search
Response (200): matching task object. Response (404) if no exact match:
```json
{ "detail": "Task not found" }
```

### AI Quick-Add

**POST /tasks/quick-add** — Parses free-text description into a task
Request:
```json
{ "description": "This is urgent, mark it ASAP please", "project_id": 1 }
```
Response (201):
```json
{ "id": 3007, "title": "This is , mark it please", "priority": "high", "due_date": null, "project_id": 1 }
```
Size 10:   insertion_sort=22, binary_search=3, linear_search=10
Size 500:  insertion_sort=41258, binary_search=8, linear_search=500
Size 3000: insertion_sort=1499229, binary_search=11, linear_search=3000

## Algorithms — Complexity & Benchmark Results

### Time Complexity

| Algorithm | Best Case | Worst Case |
|---|---|---|
| insertion_sort | O(n) — already sorted input | O(n²) — reverse sorted input |
| binary_search | O(1) — target is the middle element | O(log n) |
| linear_search | O(1) — target is the first element | O(n) |

### Benchmark Results (comparison counts, measured on real/seeded task data)

| Dataset Size | insertion_sort_count | binary_search_count | linear_search_count |
|---|---|---|---|
| 10 | 22 | 3 | 10 |
| 500 | 41,258 | 8 | 500 |
| 3,000 | 1,499,229 | 11 | 3,000 |

### Is sorting-first worth it?

The numbers show a clear pattern: `insertion_sort`'s comparison count grows quadratically (22 → 41,258 → 1,499,229 as size grows 10 → 500 → 3,000), while `binary_search` barely grows at all (3 → 8 → 11) because it's logarithmic. `linear_search`, in contrast, scales linearly with size (10 → 500 → 3,000), matching the dataset size almost exactly since it's a worst-case scan.

For TaskFlow's actual usage pattern — a team lists/sorts their tasks repeatedly through the day but adds or renames tasks less often — paying the one-time O(n²) cost of `insertion_sort` on `GET /tasks?sort=priority` is reasonable at small-to-medium scale (10–500 tasks), since the sort re-runs on every request but the dataset itself is small. However, at 3,000 tasks, insertion_sort's ~1.5 million comparisons per sort request is expensive if this endpoint is hit frequently — a production system at that scale would benefit from caching the sorted result or using a more efficient sort (e.g., merge sort, O(n log n)) if the task list grows further. For `binary_search`, the near-flat comparison count across all sizes strongly justifies keeping the search index sorted — the lookup cost is negligible even at 3,000 tasks, unlike `linear_search`, which becomes 300x more expensive at the same scale.

## AI Quick-Add — Prompting Technique & Rationale

The system message and mock parsing logic are modeled on a **zero-shot** prompting technique. The system message directly states the task ("extract a clean title, determine priority based on urgency keywords, detect a due-date hint") without providing any example input/output pairs in the prompt itself — the model (or, in this required keyless path, the deterministic mock) is expected to follow the instruction directly rather than learn the pattern from demonstrations.

This choice keeps token usage minimal, since no example pairs are included in the prompt — only the system instruction and the raw user description are sent. The trade-off is that a true LLM following a zero-shot prompt could be less reliable on edge cases (e.g., ambiguous phrasing, multiple keywords) than a few-shot version. This is mitigated here because the actual parsing logic is a deterministic rule-based mock, not a real model call — it follows a fixed, ordered set of keyword checks (priority keywords first, then date-phrase keywords, then title-stripping), so it is 100% reliable and reproducible by design regardless of the prompting technique used to describe the behavior. If a real LLM were wired in later (behind the optional `USE_REAL_LLM` flag), a few-shot version of this same system message — including 2-3 of the worked examples below directly in the prompt — would likely improve reliability at the cost of additional input tokens per request.

## AI Quick-Add — Worked Examples

| # | Input Description | title | priority | due_date_hint |
|---|---|---|---|---|
| 1 | "This is urgent, mark it ASAP please" | "This is , mark it please" | high | null |
| 2 | "   " (whitespace only) | "Untitled task" | medium | null |
| 3 | "Finish the report next Friday, it's urgent" | "Finish the report , it's" | high | "next friday" |
| 4 | "tomorrow review tomorrow" | "review" | medium | "tomorrow" |
| 5 | "Buy groceries whenever" | "Buy groceries" | low | null |

## Acknowledgements

This project was built as part of a full-stack learning exercise covering FastAPI, SQLAlchemy, vanilla JS, custom algorithms, and AI-assisted parsing.