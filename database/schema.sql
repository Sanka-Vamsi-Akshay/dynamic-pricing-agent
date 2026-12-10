CREATE TABLE IF NOT EXISTS pricing_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    current_price REAL NOT NULL,
    recommended_price REAL NOT NULL,
    floor_price REAL NOT NULL,
    target_margin REAL NOT NULL,
    minimum_safe_price REAL NOT NULL,
    strategy TEXT NOT NULL,
    reason TEXT NOT NULL,
    old_margin REAL NOT NULL,
    new_margin REAL NOT NULL,
    margin_variance REAL NOT NULL,
    profit_variance REAL NOT NULL,
    decision_json TEXT NOT NULL
);


CREATE TABLE IF NOT EXISTS competitor_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    audit_id INTEGER NOT NULL,
    platform TEXT NOT NULL,
    price REAL NOT NULL,
    shipping_fee REAL NOT NULL DEFAULT 0,
    in_stock INTEGER NOT NULL CHECK (in_stock IN (0, 1)),

    FOREIGN KEY (audit_id)
        REFERENCES pricing_history(id)
);


CREATE INDEX IF NOT EXISTS idx_pricing_history_sku
ON pricing_history(sku, id);


CREATE INDEX IF NOT EXISTS idx_competitor_audit
ON competitor_snapshots(audit_id);