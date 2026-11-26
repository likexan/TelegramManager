const AccountsPage = {
    accounts: [],
    connectedIds: new Set(),

    initialized: false,

    elements: {},

    init() {
        if (this.initialized) return;

        this.elements = {
            table: document.getElementById("accounts-table-body"),
            search: document.getElementById("accounts-search"),
            filter: document.getElementById("accounts-filter"),

            total: document.getElementById("accounts-total"),
            authorized: document.getElementById("accounts-authorized"),
            connected: document.getElementById("accounts-connected"),
            errors: document.getElementById("accounts-errors"),

            count: document.getElementById("accounts-count-label"),

            modal: document.getElementById("add-account-modal"),
            form: document.getElementById("add-account-form"),
            phone: document.getElementById("new-account-phone")
        };

        this.bindEvents();
        this.initialized = true;
    },

    bindEvents() {
        document.getElementById("refresh-accounts")
            ?.addEventListener("click", () => this.load());

        document.getElementById("add-account-button")
            ?.addEventListener("click", () => this.openModal());

        document.getElementById("close-add-modal")
            ?.addEventListener("click", () => this.closeModal());

        document.getElementById("cancel-add-account")
            ?.addEventListener("click", () => this.closeModal());

        this.elements.modal?.addEventListener("click", (event) => {
            if (event.target === this.elements.modal) {
                this.closeModal();
            }
        });

        this.elements.search?.addEventListener("input", () => {
            this.render();
        });

        this.elements.filter?.addEventListener("change", () => {
            this.render();
        });

        this.elements.form?.addEventListener("submit", (event) => {
            event.preventDefault();
            this.addAccount();
        });

        this.elements.table?.addEventListener("click", (event) => {
            const button = event.target.closest("[data-action]");
            if (!button) return;

            const accountId = Number(button.dataset.id);
            const action = button.dataset.action;

            if (action === "connect") {
                this.connectAccount(accountId);
            }

            if (action === "disconnect") {
                this.disconnectAccount(accountId);
            }

            if (action === "delete") {
                this.deleteAccount(accountId);
            }
        });
    },

    async getApi() {
        if (!window.pywebview?.api) {
            throw new Error("Python API пока недоступен");
        }

        return window.pywebview.api;
    },

    unwrap(result, possibleKeys = []) {
        if (Array.isArray(result)) return result;

        if (!result || typeof result !== "object") {
            return [];
        }

        for (const key of possibleKeys) {
            if (Array.isArray(result[key])) {
                return result[key];
            }
        }

        return [];
    },

    async load() {
        this.init();

        this.elements.table.innerHTML = `
            <tr>
                <td colspan="6" class="table-empty">
                    Загрузка аккаунтов...
                </td>
            </tr>
        `;

        try {
            const api = await this.getApi();

            const [accountsResult, connectedResult] = await Promise.all([
                api.get_accounts(),
                api.get_connected_accounts()
            ]);

            this.accounts = this.unwrap(
                accountsResult,
                ["accounts", "data", "items"]
            );

            const connectedAccounts = this.unwrap(
                connectedResult,
                ["accounts", "connected", "data", "items"]
            );

            this.connectedIds = new Set(
                connectedAccounts.map(item => {
                    return Number(
                        typeof item === "object" ? item.account_id ?? item.id : item
                    );
                })
            );

            this.updateSummary();
            this.render();

        } catch (error) {
            console.error("Ошибка загрузки аккаунтов:", error);

            this.elements.table.innerHTML = `
                <tr>
                    <td colspan="6" class="table-empty error-text">
                        Не удалось загрузить аккаунты: ${this.escape(error.message)}
                    </td>
                </tr>
            `;

            this.showToast("Ошибка загрузки аккаунтов", "error");
        }
    },

    updateSummary() {
        const total = this.accounts.length;

        const authorized = this.accounts.filter(account => {
            return Boolean(account.is_authorized);
        }).length;

        const errors = this.accounts.filter(account => {
            return account.status === "error";
        }).length;

        this.elements.total.textContent = total;
        this.elements.authorized.textContent = authorized;
        this.elements.connected.textContent = this.connectedIds.size;
        this.elements.errors.textContent = errors;
    },

    getFilteredAccounts() {
        const query = this.elements.search.value
            .trim()
            .toLowerCase();

        const filter = this.elements.filter.value;

        return this.accounts.filter(account => {
            const searchable = [
                account.phone,
                account.username,
                account.first_name,
                account.last_name,
                account.telegram_id
            ].join(" ").toLowerCase();

            if (query && !searchable.includes(query)) {
                return false;
            }

            const isConnected = this.connectedIds.has(Number(account.id));

            if (filter === "authorized" && !account.is_authorized) {
                return false;
            }

            if (filter === "connected" && !isConnected) {
                return false;
            }

            if (filter === "offline" && isConnected) {
                return false;
            }

            if (filter === "error" && account.status !== "error") {
                return false;
            }

            if (filter === "unknown" && account.status !== "unknown") {
                return false;
            }

            return true;
        });
    },

    render() {
        const accounts = this.getFilteredAccounts();

        this.elements.count.textContent =
            `Показано ${accounts.length} из ${this.accounts.length} аккаунтов`;

        if (!accounts.length) {
            this.elements.table.innerHTML = `
                <tr>
                    <td colspan="6" class="table-empty">
                        Аккаунты не найдены
                    </td>
                </tr>
            `;
            return;
        }

        this.elements.table.innerHTML = accounts.map(account => {
            const connected = this.connectedIds.has(Number(account.id));

            const fullName = [
                account.first_name,
                account.last_name
            ].filter(Boolean).join(" ");

            const title = fullName || account.phone || "Без имени";

            const username = account.username
                ? `@${this.escape(account.username)}`
                : "Нет username";

            const status = this.getStatus(account, connected);

            return `
                <tr>
                    <td>
                        <div class="account-cell">
                            <div class="account-avatar">
                                ${this.escape(title.charAt(0).toUpperCase())}
                            </div>
                            <div class="account-info">
                                <strong>${this.escape(title)}</strong>
                                <span>${this.escape(username)}</span>
                                <small>${this.escape(account.phone || "Номер не указан")}</small>
                            </div>
                        </div>
                    </td>

                    <td class="muted-cell">
                        ${this.escape(account.telegram_id || "—")}
                    </td>

                    <td>
                        <span class="status-badge ${status.className}">
                            <span class="status-dot"></span>
                            ${status.label}
                        </span>
                    </td>

                    <td>
                        <span class="${account.session_path ? "session-present" : "session-missing"}">
                            ${account.session_path ? "Есть" : "Отсутствует"}
                        </span>
                    </td>

                    <td class="muted-cell">
                        ${this.escape(account.last_check_at || "—")}
                    </td>

                    <td>
                        <div class="account-actions">
                            ${
                                connected
                                ? `<button class="icon-button" data-action="disconnect" data-id="${account.id}" title="Отключить">⏻</button>`
                                : `<button class="icon-button" data-action="connect" data-id="${account.id}" title="Подключить">↗</button>`
                            }

                            <button
                                class="icon-button danger-button"
                                data-action="delete"
                                data-id="${account.id}"
                                title="Удалить"
                            >⌫</button>
                        </div>
                    </td>
                </tr>
            `;
        }).join("");
    },

    getStatus(account, connected) {
        if (connected) {
            return {
                label: "Подключён",
                className: "status-connected"
            };
        }

        if (account.status === "error") {
            return {
                label: "Ошибка",
                className: "status-error"
            };
        }

        if (account.is_authorized) {
            return {
                label: "Авторизован",
                className: "status-authorized"
            };
        }

        if (account.status === "unknown") {
            return {
                label: "Не проверен",
                className: "status-unknown"
            };
        }

        return {
            label: "Не подключён",
            className: "status-offline"
        };
    },

    openModal() {
        this.elements.modal.classList.add("visible");
        this.elements.phone.focus();
    },

    closeModal() {
        this.elements.modal.classList.remove("visible");
        this.elements.form.reset();
    },

    async addAccount() {
        const phone = this.elements.phone.value.trim();

        if (!phone) {
            this.showToast("Введи номер телефона", "error");
            return;
        }

        const button = document.getElementById("submit-add-account");
        button.disabled = true;
        button.textContent = "Добавление...";

        try {
            const api = await this.getApi();
            const result = await api.add_account(phone);

            if (result && result.success === false) {
                throw new Error(result.message || "Не удалось добавить аккаунт");
            }

            this.closeModal();
            await this.load();

            this.showToast("Аккаунт добавлен", "success");

        } catch (error) {
            console.error(error);
            this.showToast(error.message || "Ошибка добавления", "error");
        } finally {
            button.disabled = false;
            button.textContent = "Добавить";
        }
    },

    async connectAccount(accountId) {
        try {
            const api = await this.getApi();
            const result = await api.connect_account(accountId);

            if (result && result.success === false) {
                throw new Error(result.message || "Не удалось подключить аккаунт");
            }

            this.showToast(
                result?.message || "Запрос на подключение выполнен",
                "success"
            );

            await this.load();

        } catch (error) {
            console.error(error);
            this.showToast(error.message || "Ошибка подключения", "error");
        }
    },

    async disconnectAccount(accountId) {
        try {
            const api = await this.getApi();
            const result = await api.disconnect_account(accountId);

            if (result && result.success === false) {
                throw new Error(result.message || "Не удалось отключить аккаунт");
            }

            this.showToast("Аккаунт отключён", "success");
            await this.load();

        } catch (error) {
            console.error(error);
            this.showToast(error.message || "Ошибка отключения", "error");
        }
    },

    async deleteAccount(accountId) {
        const confirmed = confirm(
            "Удалить аккаунт из менеджера? Это действие нельзя отменить."
        );

        if (!confirmed) return;

        try {
            const api = await this.getApi();
            const result = await api.delete_account(accountId);

            if (result && result.success === false) {
                throw new Error(result.message || "Не удалось удалить аккаунт");
            }

            this.showToast("Аккаунт удалён", "success");
            await this.load();

        } catch (error) {
            console.error(error);
            this.showToast(error.message || "Ошибка удаления", "error");
        }
    },

    showToast(message, type = "success") {
        const container = document.getElementById("toast-container");
        const toast = document.createElement("div");

        toast.className = `toast toast-${type}`;
        toast.textContent = message;

        container.appendChild(toast);

        setTimeout(() => {
            toast.remove();
        }, 3500);
    },

    escape(value) {
        return String(value ?? "").replace(/[&<>"']/g, character => {
            const symbols = {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#039;"
            };

            return symbols[character];
        });
    }
};

document.addEventListener("DOMContentLoaded", () => {
    AccountsPage.init();

    document.querySelectorAll('[data-page="accounts"]').forEach(button => {
        button.addEventListener("click", () => {
            AccountsPage.load();
        });
    });
});