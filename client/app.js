
// ===== שמות בעברית =====
const STATUSES = { open: "פתוחה", in_progress: "בעבודה", done: "מחכה לאישור", closed: "סגורה" };
const PRIORITIES = { high: "גבוהה", medium: "בינונית", low: "נמוכה" };
const ROLES = { admin: "מנהלת", developer: "מפתחת", viewer: "צופה" };
const ERRORS = {
    "Wrong username or password": "שם המשתמש או הסיסמה שגויים",
    "You do not have permission": "אין לך הרשאה לפעולה הזו",
    "Project name already exists": "כבר יש פרויקט בשם הזה",
    "Username already exists": "שם המשתמש כבר תפוס",
    "Task is not open": "מישהי כבר לקחה את המשימה",
    "This is not your task": "המשימה הזו לא שלך",
    "You cannot delete yourself": "אי אפשר למחוק את עצמך",
};

// ===== המידע שהאתר מחזיק =====
let currentUser = null;
let users = [];
let projects = [];
let onlyMine = false;

const find = (selector) => document.querySelector(selector);

// ===== תקשורת עם השרת =====
// כל בקשה לשרת עוברת כאן, והטוקן מצורף אליה
async function api(path, method = "GET", body = null) {
    const response = await fetch(path, {
        method,
        headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${sessionStorage.getItem("token")}`,
        },
        body: body ? JSON.stringify(body) : null,
    }).catch(() => {
        throw new Error("אין תשובה מהשרת");
    });

    if (response.status === 401) {
        logout("ההתחברות הסתיימה, צריך להתחבר שוב");
        throw new Error("ההתחברות הסתיימה");
    }
    if (!response.ok) throw new Error(await readError(response));
    return response.status === 204 ? null : response.json();
}

async function readError(response) {
    if (response.status === 422) return "אחד הפרטים לא תקין";
    const data = await response.json().catch(() => ({}));
    return ERRORS[data.detail] || "משהו השתבש, נסי שוב";
}

// ===== התחברות והתנתקות =====
async function login(event) {
    event.preventDefault();
    find("#login-error").textContent = "";
    try {
        const response = await fetch("/auth/login", { method: "POST", body: new URLSearchParams(new FormData(event.target)) });
        if (!response.ok) {
            find("#login-error").textContent = await readError(response);
            return;
        }
        const data = await response.json();
        sessionStorage.setItem("token", data.access_token);
        event.target.reset();
        await start();
    } catch {
        find("#login-error").textContent = "אין תשובה מהשרת";
    }
}

function logout(text = "") {
    sessionStorage.removeItem("token");
    currentUser = null;
    onlyMine = false;
    find("#filters").reset();
    find("#dialog").close();
    find("#main-page").hidden = true;
    find("#login-page").hidden = false;
    find("#login-error").textContent = text;
}

// קוראת מהטוקן מי מחוברת. השרת הוא זה שבודק את החתימה
function readUser(token) {
    const content = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    const { sub, role } = JSON.parse(atob(content));
    return { username: sub, role };
}

// ===== עליית האתר =====
async function start() {
    const token = sessionStorage.getItem("token");
    if (!token) return logout();

    currentUser = readUser(token);
    find("#login-page").hidden = true;
    find("#main-page").hidden = false;
    find("#user-name").textContent = `${currentUser.username} · ${ROLES[currentUser.role]}`;
    showActions();
    await run(refresh);
}

async function refresh() {
    [users, projects] = await Promise.all([api("/users"), api("/projects")]);
    fillFilters();
    await Promise.all([showReport(), showTasks()]);
}

// מריצה פעולה ומציגה הודעה אם נכשלה
async function run(action) {
    try {
        await action();
    } catch (error) {
        showMessage(error.message);
    }
}

let messageTimer;
function showMessage(text) {
    find("#message").textContent = text;
    clearTimeout(messageTimer);
    messageTimer = setTimeout(() => (find("#message").textContent = ""), 4000);
}

// ===== בניית אלמנטים =====
// משתמשת ב-textContent, כדי שטקסט של משתמשת לא יוכל לרוץ כקוד
function create(tag, options = {}, ...children) {
    const element = document.createElement(tag);
    const { text, onClick, ...rest } = options;
    if (text !== undefined) element.textContent = text;
    if (onClick) element.addEventListener("click", onClick);
    Object.assign(element, rest);
    element.append(...children);
    return element;
}

const button = (text, onClick, className = "") => create("button", { type: "button", text, onClick, className });
const nameOf = (list, id, field, missing) => list.find((item) => item.id === id)?.[field] || missing;

// ===== דוח =====
async function showReport() {
    const report = await api("/reports");
    const average = report.average_close_hours;
    const items = [
        [report.total, "משימות"],
        [report.open_tasks, "פתוחות"],
        [report.by_status.done || 0, "מחכות לאישור"],
        [average === null ? "–" : Math.round(average * 10) / 10, "שעות לסגירה בממוצע"],
    ];
    find("#report").replaceChildren(
        ...items.map(([number, text]) => create("div", {}, create("strong", { text: number }), create("span", { text }))),
    );
}

// ===== חיפוש וסינון =====
function fillFilters() {
    const form = find("#filters");
    fillSelect(form.project, projects.map((project) => [project.id, project.name]));
    fillSelect(form.status, Object.entries(STATUSES));
    fillSelect(form.priority, Object.entries(PRIORITIES));
    fillSelect(form.assignee_id, users.filter((user) => user.role === "developer").map((user) => [user.id, user.username]));
}

function fillSelect(select, options) {
    const selected = select.value;
    select.replaceChildren(
        create("option", { value: "", text: "הכול" }),
        ...options.map(([value, text]) => create("option", { value, text })),
    );
    select.value = selected;
    if (select.selectedIndex === -1) select.value = "";
}

async function loadTasks() {
    if (onlyMine) return api("/tasks/my");

    const values = Object.fromEntries(new FormData(find("#filters")));
    const project = Number(values.project);
    delete values.project;
    const filled = Object.entries(values).filter(([, value]) => value);
    const tasks = await api(`/tasks?${new URLSearchParams(filled)}`);
    return project ? tasks.filter((task) => task.project_id === project) : tasks;
}

// ===== הלוח =====
let lastRequest = 0;
async function showTasks() {
    const request = ++lastRequest;
    const tasks = await loadTasks();
    if (request !== lastRequest) return; // הגיעה כבר בקשה חדשה יותר

    find("#board").replaceChildren(
        ...Object.entries(STATUSES).map(([status, title]) => {
            const list = tasks.filter((task) => task.status === status);
            const column = create(
                "div",
                { className: "column" },
                create("h2", {}, create("span", { text: title }), create("span", { text: list.length })),
                ...(list.length ? list.map(taskCard) : [create("p", { className: "empty", text: "אין משימות" })]),
            );
            column.style.setProperty("--color", `var(--${status.replace("_", "-")})`);
            return column;
        }),
    );
}

function taskCard(task) {
    const details = [
        ["פרויקט", nameOf(projects, task.project_id, "name", "–")],
        ["אחראית", nameOf(users, task.assignee_id, "username", "אין עדיין")],
        ["עדיפות", PRIORITIES[task.priority], task.priority],
        ["תאריך יעד", task.due_date ? new Date(task.due_date).toLocaleDateString("he-IL") : "–"],
    ];
    return create(
        "article",
        { className: "task" },
        create("h3", { text: task.title }),
        create("p", { text: task.description, hidden: !task.description }),
        create("dl", {}, ...details.flatMap(([name, value, className = ""]) => [create("dt", { text: name }), create("dd", { text: value, className })])),
        create("div", { className: "buttons" }, ...taskButtons(task)),
    );
}

// אילו כפתורים להציג, לפי התפקיד ומצב המשימה
function taskButtons(task) {
    const { role, username } = currentUser;
    const isMine = nameOf(users, task.assignee_id, "username") === username;
    const buttons = [];
    if (role === "developer" && task.status === "open") buttons.push(button("לקחת לעבודה", () => changeTask(task, "take"), "primary"));
    if (role === "developer" && task.status === "in_progress" && isMine) buttons.push(button("סיימתי", () => changeTask(task, "finish"), "primary"));
    if (role === "admin" && task.status === "done") buttons.push(button("לאשר ולסגור", () => changeTask(task, "approve"), "primary"));
    if (role === "admin") buttons.push(button("עריכה", () => editTask(task)));
    buttons.push(button("הערות", () => run(() => showComments(task))));
    return buttons;
}

const changeTask = (task, action) =>
    run(async () => {
        await api(`/tasks/${task.id}/${action}`, "POST");
        await refresh();
    });

// ===== כפתורים למעלה =====
function showActions() {
    const actions = find("#actions");
    actions.replaceChildren();
    if (currentUser.role === "admin") {
        actions.append(
            button("משימה חדשה", createTask, "primary"),
            button("פרויקט חדש", createProject),
            button("משתמשות", () => run(showUsers)),
        );
    }
    if (currentUser.role === "developer") {
        const toggle = button("המשימות שלי", () => {
            onlyMine = !onlyMine;
            toggle.textContent = onlyMine ? "כל המשימות" : "המשימות שלי";
            find("#filters").hidden = onlyMine;
            run(showTasks);
        });
        actions.append(toggle);
    }
    find("#filters").hidden = false;
}

// ===== טפסים =====
// בונה טופס בחלון קופץ. onSave מקבלת את מה שמולא
function openForm(title, fields, onSave) {
    const error = create("p", { className: "error" });
    const form = create(
        "form",
        {},
        create("h2", { text: title }),
        ...fields.map(({ label, options, type = "text", value = "", ...rest }) => {
            const tag = options ? "select" : type === "textarea" ? "textarea" : "input";
            const input = create(tag, tag === "input" ? { type, ...rest } : rest);
            if (options) input.append(...options.map(([id, text]) => create("option", { value: id, text })));
            if (value !== "" || !options) input.value = value;
            return create("label", { text: label }, input);
        }),
        error,
        create("div", { className: "buttons" }, create("button", { className: "primary", text: "שמירה" }), button("ביטול", closeDialog)),
    );
    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        try {
            await onSave(Object.fromEntries(new FormData(form)));
            closeDialog();
            await refresh();
        } catch (problem) {
            error.textContent = problem.message;
        }
    });
    openDialog(form);
}

function openDialog(content) {
    find("#dialog").replaceChildren(content);
    if (!find("#dialog").open) find("#dialog").showModal();
}
const closeDialog = () => find("#dialog").close();

const taskFields = (task = {}) => [
    { name: "title", label: "כותרת", required: true, maxLength: 150, value: task.title },
    { name: "description", label: "תיאור", type: "textarea", maxLength: 1000, value: task.description },
    { name: "priority", label: "עדיפות", options: Object.entries(PRIORITIES), value: task.priority || "medium" },
    { name: "due_date", label: "תאריך יעד", type: "date", value: task.due_date || "" },
];

function createTask() {
    if (!projects.length) return showMessage("קודם צריך ליצור פרויקט");
    const projectField = { name: "project_id", label: "פרויקט", options: projects.map((project) => [project.id, project.name]) };
    openForm("משימה חדשה", [projectField, ...taskFields()], (data) =>
        api("/tasks", "POST", { ...data, project_id: Number(data.project_id), due_date: data.due_date || null }),
    );
}

function editTask(task) {
    openForm("עריכת משימה", taskFields(task), (data) =>
        api(`/tasks/${task.id}`, "PUT", { ...data, due_date: data.due_date || null }),
    );
}

function createProject() {
    const fields = [
        { name: "name", label: "שם הפרויקט", required: true, maxLength: 100 },
        { name: "description", label: "תיאור", type: "textarea", maxLength: 500 },
    ];
    openForm("פרויקט חדש", fields, (data) => api("/projects", "POST", data));
}

// ===== הערות =====
async function showComments(task) {
    const comments = await api(`/tasks/${task.id}/comments`);
    const list = create(
        "ul",
        { className: "list" },
        ...comments.map((comment) =>
            create(
                "li",
                {},
                create("div", { text: comment.content }),
                create("small", { text: `${nameOf(users, comment.author_id, "username", "משתמשת שנמחקה")} · ${new Date(comment.created_at).toLocaleString("he-IL", { dateStyle: "short", timeStyle: "short" })}` }),
            ),
        ),
    );
    const panel = create("div", { className: "panel" }, create("h2", { text: `הערות: ${task.title}` }));
    panel.append(comments.length ? list : create("p", { text: "אין עדיין הערות" }));

    if (currentUser.role === "developer") {
        const text = create("textarea", { required: true, maxLength: 1000 });
        const form = create("form", {}, create("label", { text: "הערה חדשה" }, text), create("button", { className: "primary", text: "הוספת הערה" }));
        form.addEventListener("submit", (event) => {
            event.preventDefault();
            run(async () => {
                await api(`/tasks/${task.id}/comments`, "POST", { content: text.value });
                await showComments(task);
            });
        });
        panel.append(form);
    }
    panel.append(create("div", { className: "buttons" }, button("סגירה", closeDialog)));
    openDialog(panel);
}

// ===== ניהול משתמשות =====
async function showUsers() {
    users = await api("/users");
    const rows = users.map((user) => {
        const isMe = user.username === currentUser.username;
        const select = create("select", { ariaLabel: `תפקיד של ${user.username}`, disabled: isMe }, ...Object.entries(ROLES).map(([value, text]) => create("option", { value, text })));
        select.value = user.role;
        select.addEventListener("change", () =>
            run(async () => {
                await api(`/users/${user.id}`, "PUT", { role: select.value });
                await refresh();
                showMessage("התפקיד עודכן, וייכנס לתוקף בהתחברות הבאה שלה");
            }),
        );
        const row = create("li", { className: "row" }, create("span", { text: user.username }), select);
        if (!isMe) row.append(button("מחיקה", () => confirmDelete(user), "danger"));
        return row;
    });
    openDialog(
        create(
            "div",
            { className: "panel" },
            create("h2", { text: "משתמשות" }),
            create("ul", { className: "list" }, ...rows),
            create("div", { className: "buttons" }, button("משתמשת חדשה", createUser, "primary"), button("סגירה", closeDialog)),
        ),
    );
}

function createUser() {
    const fields = [
        { name: "username", label: "שם משתמש (אותיות באנגלית, ספרות או _)", required: true, pattern: "[A-Za-z0-9_]{3,50}", dir: "ltr" },
        { name: "password", label: "סיסמה (8 תווים לפחות, באנגלית)", type: "password", required: true, pattern: "[A-Za-z0-9!@#$%]{8,64}", dir: "ltr", autocomplete: "new-password" },
        { name: "role", label: "תפקיד", options: Object.entries(ROLES), value: "developer" },
    ];
    openForm("משתמשת חדשה", fields, (data) => api("/users", "POST", data));
}

function confirmDelete(user) {
    if (!confirm(`למחוק את ${user.username}? המשימות שלה יישארו בלי אחראית.`)) return;
    run(async () => {
        await api(`/users/${user.id}`, "DELETE");
        await refresh();
        await showUsers();
    });
}

// ===== חיבור הכפתורים =====
find("#login-form").addEventListener("submit", login);
find("#logout").addEventListener("click", () => logout());
find("#filters").addEventListener("input", () => run(showTasks));
find("#filters").addEventListener("submit", (event) => event.preventDefault());

start();
