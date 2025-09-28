-- Transport Accounting Database Schema

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Vehicles table
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_no TEXT UNIQUE NOT NULL,
    model TEXT,
    fc_due_date DATE,
    insurance_due_date DATE,
    last_service_date DATE,
    status TEXT DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Trips table
CREATE TABLE IF NOT EXISTS trips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER,
    from_location TEXT NOT NULL,
    to_location TEXT NOT NULL,
    trip_date DATE NOT NULL,
    total_booking DECIMAL(10,2) DEFAULT 0,
    total_paid DECIMAL(10,2) DEFAULT 0,
    total_to_pay DECIMAL(10,2) DEFAULT 0,
    total_collected DECIMAL(10,2) DEFAULT 0,
    total_waiver DECIMAL(10,2) DEFAULT 0,
    total_expenses DECIMAL(10,2) DEFAULT 0,
    km_start INTEGER,
    km_end INTEGER,
    diesel_liters DECIMAL(8,2),
    profit_loss DECIMAL(10,2) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

-- Trip stops table
CREATE TABLE IF NOT EXISTS trip_stops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_id INTEGER,
    stop_name TEXT NOT NULL,
    booking_amount DECIMAL(10,2) DEFAULT 0,
    paid_amount DECIMAL(10,2) DEFAULT 0,
    to_pay_amount DECIMAL(10,2) DEFAULT 0,
    collected_amount DECIMAL(10,2) DEFAULT 0,
    waiver_amount DECIMAL(10,2) DEFAULT 0,
    FOREIGN KEY (trip_id) REFERENCES trips(id)
);

-- Collections table
CREATE TABLE IF NOT EXISTS collections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_id INTEGER,
    collection_mode TEXT NOT NULL, -- Cash, Cheque, UPI, etc.
    amount DECIMAL(10,2),
    reference_no TEXT,
    collection_date DATE,
    FOREIGN KEY (trip_id) REFERENCES trips(id)
);

-- Expenses table
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_id INTEGER,
    expense_type TEXT NOT NULL,
    amount DECIMAL(10,2),
    description TEXT,
    expense_date DATE,
    FOREIGN KEY (trip_id) REFERENCES trips(id)
);

-- Maintenance table
CREATE TABLE IF NOT EXISTS maintenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER,
    service_type TEXT NOT NULL,
    km_reading INTEGER,
    service_date DATE,
    amount DECIMAL(10,2),
    next_service_km INTEGER,
    description TEXT,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

-- Default admin user will be created programmatically
