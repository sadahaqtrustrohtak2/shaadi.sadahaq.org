
CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    gender TEXT NOT NULL,
    age INTEGER NOT NULL,
    height_cm INTEGER DEFAULT 168,
    religion TEXT NOT NULL,
    caste TEXT,
    sub_caste TEXT,
    mother_tongue TEXT DEFAULT 'Hindi / Haryanvi',
    city TEXT NOT NULL,
    state TEXT DEFAULT 'Haryana',
    education TEXT NOT NULL,
    occupation TEXT NOT NULL,
    employer TEXT,
    annual_income_lakhs REAL DEFAULT 0,
    manglik_status TEXT DEFAULT 'Non-Manglik',
    mobile_number TEXT,
    bio TEXT,
    verified BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS connect_interests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    to_profile_id INTEGER NOT NULL,
    sender_name TEXT NOT NULL,
    message TEXT,
    status TEXT DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (to_profile_id) REFERENCES profiles(id)
);
