const API_BASE = "http://127.0.0.1:8000";
const DEFAULT_PROJECT_ID = 1; // apna project id yahan daalo

const taskForm = document.getElementById("task-form");
const titleInput = document.getElementById("title");
const priorityInput = document.getElementById("priority");
const dueDateInput = document.getElementById("due_date");
const titleError = document.getElementById("title-error");
const taskListEl = document.getElementById("task-list");

let tasks = [];

// ---------- Load from cache first ----------
function loadFromCache() {
  const cached = localStorage.getItem("tasks");
  if (cached) {
    tasks = JSON.parse(cached);
    renderTasks();
  }
}

function saveToCache() {
  localStorage.setItem("tasks", JSON.stringify(tasks));
}

// ---------- Fetch tasks from backend ----------
async function fetchTasks() {
  try {
    const res = await fetch(`${API_BASE}/tasks`);
    const data = await res.json();
    tasks = data;
    saveToCache();
    renderTasks();
  } catch (err) {
    console.error("Failed to fetch tasks:", err);
  }
}

// ---------- Render tasks into DOM ----------
function renderTasks() {
  taskListEl.innerHTML = ""; // clearing container is fine; we don't inject raw HTML from user data

  tasks.forEach((task) => {
    const taskItem = document.createElement("div");
    taskItem.className = "task-item";

    const infoDiv = document.createElement("div");
    infoDiv.className = "task-info";

    const titleEl = document.createElement("h3");
    titleEl.textContent = task.title;

    const metaEl = document.createElement("p");
    metaEl.textContent = `Priority: ${task.priority} | Due: ${task.due_date || "N/A"}`;

    infoDiv.appendChild(titleEl);
    infoDiv.appendChild(metaEl);

    const actionsDiv = document.createElement("div");
    actionsDiv.className = "task-actions";

    const editBtn = document.createElement("button");
    editBtn.textContent = "Edit";
    editBtn.className = "edit-btn";
    editBtn.addEventListener("click", () => editTask(task.id));

    const deleteBtn = document.createElement("button");
    deleteBtn.textContent = "Delete";
    deleteBtn.className = "delete-btn";
    deleteBtn.addEventListener("click", () => deleteTask(task.id));

    actionsDiv.appendChild(editBtn);
    actionsDiv.appendChild(deleteBtn);

    taskItem.appendChild(infoDiv);
    taskItem.appendChild(actionsDiv);

    taskListEl.appendChild(taskItem);
  });
}

// ---------- Add task ----------
taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const title = titleInput.value.trim();

  if (!title) {
    titleError.textContent = "Title cannot be empty";
    return;
  }
  titleError.textContent = "";

  const newTask = {
    title: title,
    priority: priorityInput.value,
    due_date: dueDateInput.value.trim() || null,
    project_id: DEFAULT_PROJECT_ID,
  };

  try {
    const res = await fetch(`${API_BASE}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(newTask),
    });

    if (!res.ok) {
      throw new Error("Failed to add task");
    }

    taskForm.reset();
    priorityInput.value = "medium";
    await fetchTasks();
  } catch (err) {
    console.error(err);
  }
});

// ---------- Edit task (simple prompt-based edit) ----------
async function editTask(taskId) {
  const task = tasks.find((t) => t.id === taskId);
  if (!task) return;

  const newTitle = prompt("Edit title:", task.title);
  if (newTitle === null) return;

  const trimmedTitle = newTitle.trim();
  if (!trimmedTitle) {
    alert("Title cannot be empty");
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/tasks/${taskId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: trimmedTitle }),
    });

    if (!res.ok) {
      throw new Error("Failed to update task");
    }

    await fetchTasks();
  } catch (err) {
    console.error(err);
  }
}

// ---------- Delete task ----------
async function deleteTask(taskId) {
  const confirmed = confirm("Delete this task?");
  if (!confirmed) return;

  try {
    const res = await fetch(`${API_BASE}/tasks/${taskId}`, {
      method: "DELETE",
    });

    if (!res.ok) {
      throw new Error("Failed to delete task");
    }

    await fetchTasks();
  } catch (err) {
    console.error(err);
  }
}

// ---------- Init ----------
loadFromCache(); // show cached data immediately
fetchTasks(); // then fetch fresh data from backend