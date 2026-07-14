CREATE TABLE IF NOT EXISTS orders (
    id VARCHAR(50) PRIMARY KEY,
    product VARCHAR(100) NOT NULL,
    brand VARCHAR(100),
    status VARCHAR(50) NOT NULL
);

INSERT INTO orders (id, product, brand, status)
VALUES
    ('1', 'Car', 'Toyota', 'Shipped'),
    ('2', 'Television', 'LG', 'Processing')
ON CONFLICT (id) DO NOTHING;