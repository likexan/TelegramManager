
TABLES = {

    "accounts": """
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            telegram_id INTEGER UNIQUE,
            phone TEXT UNIQUE,
            username TEXT,
            first_name TEXT,
            last_name TEXT,

            session_path TEXT,

            status TEXT NOT NULL DEFAULT 'unknown',

            is_authorized INTEGER NOT NULL DEFAULT 0,

            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            last_check_at TEXT
        )
    """,

    "account_groups": """
        CREATE TABLE IF NOT EXISTS account_groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL UNIQUE,
            description TEXT,

            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """,

    "account_group_members": """
        CREATE TABLE IF NOT EXISTS account_group_members (
            account_id INTEGER NOT NULL,
            group_id INTEGER NOT NULL,

            PRIMARY KEY (account_id, group_id),

            FOREIGN KEY (account_id)
                REFERENCES accounts(id)
                ON DELETE CASCADE,

            FOREIGN KEY (group_id)
                REFERENCES account_groups(id)
                ON DELETE CASCADE
        )
    """,

    "account_checks": """
        CREATE TABLE IF NOT EXISTS account_checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            account_id INTEGER NOT NULL,

            status TEXT NOT NULL,
            message TEXT,

            checked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (account_id)
                REFERENCES accounts(id)
                ON DELETE CASCADE
        )
    """,

    "operation_logs": """
        CREATE TABLE IF NOT EXISTS operation_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            account_id INTEGER,

            operation TEXT NOT NULL,
            status TEXT NOT NULL,

            message TEXT,

            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (account_id)
                REFERENCES accounts(id)
                ON DELETE SET NULL
        )
    """
}


INDEXES = [

    """
    CREATE INDEX IF NOT EXISTS idx_accounts_status
    ON accounts(status)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_accounts_telegram_id
    ON accounts(telegram_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_accounts_phone
    ON accounts(phone)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_checks_account
    ON account_checks(account_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_logs_account
    ON operation_logs(account_id)
    """
]
