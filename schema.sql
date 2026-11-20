-- Sunshine Auto Sales capstone schema
-- Safe to read repeatedly: business records have stable primary keys.

CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id TEXT PRIMARY KEY,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    model_year INTEGER NOT NULL,
    price REAL NOT NULL,
    availability TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id TEXT PRIMARY KEY,
    vehicle_id TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    appointment_date TEXT NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id TEXT NOT NULL,
    new_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO vehicles (vehicle_id, make, model, model_year, price, availability) VALUES
    ('V101', 'Toyota', 'Corolla', 2020, 15900.00, 'available'),
    ('V102', 'Honda', 'Civic', 2019, 14800.00, 'available'),
    ('V103', 'Nissan', 'Altima', 2021, 17400.00, 'reserved'),
    ('V104', 'Hyundai', 'Elantra', 2020, 13900.00, 'available'),
    ('V105', 'Mazda', 'Mazda3', 2018, 12900.00, 'sold');

INSERT OR IGNORE INTO appointments (appointment_id, vehicle_id, customer_name, appointment_date, status) VALUES
    ('T101', 'V101', 'Alex Rivera', '2026-12-01', 'scheduled'),
    ('T102', 'V102', 'Jordan Lee', '2026-12-02', 'scheduled'),
    ('T103', 'V103', 'Taylor Brooks', '2026-12-03', 'scheduled'),
    ('T104', 'V104', 'Morgan Diaz', '2026-12-04', 'scheduled'),
    ('T105', 'V105', 'Casey Patel', '2026-12-05', 'cancelled');

-- No INSERT for change_requests: new requests are created by the agent's change tool.
