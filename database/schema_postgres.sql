-- =========================
-- USERS
-- =========================

CREATE TABLE IF NOT EXISTS users (

    id SERIAL PRIMARY KEY,

    name VARCHAR(100) NOT NULL,

    email VARCHAR(255) UNIQUE NOT NULL,

    password TEXT NOT NULL,

    profile_image TEXT,

    created_at DATE,

    daily_budget_email BOOLEAN DEFAULT TRUE,

    evening_budget_email BOOLEAN DEFAULT TRUE,

    monthly_report_email BOOLEAN DEFAULT TRUE

);

-- =========================
-- INCOME
-- =========================

CREATE TABLE IF NOT EXISTS income (

    id SERIAL PRIMARY KEY,

    user_id INTEGER NOT NULL,

    amount NUMERIC(12,2) NOT NULL,

    source VARCHAR(100) NOT NULL,

    description TEXT,

    date DATE NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE

);

-- =========================
-- EXPENSE
-- =========================

CREATE TABLE IF NOT EXISTS expense (

    id SERIAL PRIMARY KEY,

    user_id INTEGER NOT NULL,

    amount NUMERIC(12,2) NOT NULL,

    category VARCHAR(100) NOT NULL,

    description TEXT,

    date DATE NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE

);

-- =========================
-- BUDGET
-- =========================

CREATE TABLE IF NOT EXISTS budget (

    id SERIAL PRIMARY KEY,

    user_id INTEGER NOT NULL,

    category VARCHAR(100) NOT NULL,

    budget_amount NUMERIC(12,2) NOT NULL,

    budget_month INTEGER NOT NULL,

    budget_year INTEGER NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    UNIQUE(user_id, category, budget_month, budget_year)

);

-- =========================
-- BUDGET NOTIFICATIONS
-- =========================

CREATE TABLE IF NOT EXISTS budget_notifications (

    id SERIAL PRIMARY KEY,

    user_id INTEGER NOT NULL,

    category VARCHAR(100) NOT NULL,

    status VARCHAR(50) NOT NULL,

    usage_percent NUMERIC(5,2) NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    sent BOOLEAN DEFAULT FALSE,

    UNIQUE(user_id, category),

    FOREIGN KEY(user_id)
        REFERENCES users(id)
        ON DELETE CASCADE

);