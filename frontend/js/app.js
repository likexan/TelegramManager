const pages = [
    "dashboard", "accounts", "checker",
    "actions", "tasks", "monitoring", "settings"
];

const pageTitles = {
    dashboard: "Dashboard",
    accounts: "Accounts",
    checker: "Account Checker",
    actions: "Actions",
    tasks: "Task Queue",
    monitoring: "Monitoring",
    settings: "Settings"
};

const elements = {
    sidebar: document.getElementById("sidebar"),
    overlay: document.getElementById("sidebarOverlay"),
    status: document.getElementById("connectionLabel"),
    refresh: document.getElementById("refreshButton"),
    dashboardRefresh: document.getElementById("dashboardRefresh"),
    output: document.getElementById("dashboardOutput")
};

let apiReady = false;
let isLoading = false;

function showPage(pageName) {
    if (!pages.includes(pageName)) return;

    document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
    document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));

    const page = document.getElementById(`page-${pageName}`);
    const nav = document.querySelector(`.nav-item[data-page="${pageName}"]`);

    if (page) page.classList.add("active");
    if (nav) nav.classList.add("active");

    document.getElementById("breadcrumbCurrent").textContent = pageTitles[pageName];
    closeSidebar();

    if (pageName === "dashboard" && apiReady) loadDashboard();
    if (pageName === "accounts" && window.AccountsPage) AccountsPage.load();
}

function openSidebar() {
    elements.sidebar.classList.add("open");
    elements.overlay.classList.add("visible");
}

function closeSidebar() {
    elements.sidebar.classList.remove("open");
    elements.overlay.classList.remove("visible");
}

function setConnectionStatus(connected) {
    elements.status.textContent = connected ? "Python API" : "Нет подключения";
    elements.status.style.color = connected ? "#22c55e" : "#ef4444";
}

function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value ?? 0;
}

async function loadDashboard() {
    if (!apiReady || isLoading) return;
    isLoading = true;

    if (elements.refresh) elements.refresh.disabled = true;
    if (elements.dashboardRefresh) elements.dashboardRefresh.disabled = true;

    try {
        const data = await window.pywebview.api.get_dashboard();
        const accounts = data.accounts || {};
        const tasks = data.tasks || {};
        const connected = data.connected_accounts || [];

        setText("totalAccounts", accounts.total);
        setText("authorizedAccounts", accounts.authorized);
        setText("connectedAccounts", connected.length);
        setText("errorAccounts", accounts.errors);
        setText("sidebarAccountCount", accounts.total);

        setText("pendingTasks", tasks.pending);
        setText("runningTasks", tasks.running);
        setText("completedTasks", tasks.completed);
        setText("failedTasks", tasks.failed);
        setText("applicationName", data.application || "Telegram Manager");

        const badge = document.getElementById("systemBadge");
        if (badge) badge.textContent = "Operational";

        setText("lastUpdated", new Date(data.timestamp).toLocaleTimeString("ru-RU"));
        elements.output.textContent = JSON.stringify(data, null, 4);
        setConnectionStatus(true);
    } catch (error) {
        console.error(error);
        elements.output.textContent = "Не удалось получить данные:\n" + error.message;
        setConnectionStatus(false);
        const badge = document.getElementById("systemBadge");
        if (badge) badge.textContent = "Connection error";
    } finally {
        isLoading = false;
        if (elements.refresh) elements.refresh.disabled = false;
        if (elements.dashboardRefresh) elements.dashboardRefresh.disabled = false;
    }
}

// Navigation
document.querySelectorAll(".nav-item").forEach(btn => {
    btn.addEventListener("click", () => showPage(btn.dataset.page));
});

document.querySelectorAll("[data-navigate]").forEach(btn => {
    btn.addEventListener("click", () => showPage(btn.dataset.navigate));
});

elements.refresh?.addEventListener("click", loadDashboard);
elements.dashboardRefresh?.addEventListener("click", loadDashboard);

document.getElementById("mobileMenu")?.addEventListener("click", openSidebar);
document.getElementById("sidebarClose")?.addEventListener("click", closeSidebar);
elements.overlay?.addEventListener("click", closeSidebar);

window.addEventListener("pywebviewready", () => {
    apiReady = true;
    setConnectionStatus(true);
    loadDashboard();
});

window.addEventListener("DOMContentLoaded", () => {
    console.log("Telegram Manager UI loaded");
});