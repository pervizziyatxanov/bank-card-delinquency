-- Each client appears once. Keep the outcome separate from all status definitions.
CREATE TABLE clients (
    client_id INTEGER PRIMARY KEY CHECK (client_id > 0),
    credit_limit INTEGER NOT NULL CHECK (credit_limit > 0),
    sep_bill INTEGER NOT NULL,
    apr INTEGER NOT NULL CHECK (apr BETWEEN -2 AND 9),
    may INTEGER NOT NULL CHECK (may BETWEEN -2 AND 9),
    jun INTEGER NOT NULL CHECK (jun BETWEEN -2 AND 9),
    jul INTEGER NOT NULL CHECK (jul BETWEEN -2 AND 9),
    aug INTEGER NOT NULL CHECK (aug BETWEEN -2 AND 9),
    sep INTEGER NOT NULL CHECK (sep BETWEEN -2 AND 9),
    default_next INTEGER NOT NULL CHECK (default_next IN (0, 1))
);
