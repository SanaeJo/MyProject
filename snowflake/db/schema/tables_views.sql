-- ---------------------------------------------------
-- Snowflake: Create customers table
-- ---------------------------------------------------
CREATE TABLE analytics.sales.customers (
    customer_id        NUMBER(38,0)  NOT NULL,
    customer_name      STRING,
    email              STRING,
    created_at         TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (customer_id)
);

-- ---------------------------------------------------
-- Snowflake: Create orders table
-- ---------------------------------------------------
CREATE TABLE analytics.sales.orders (
    order_id     NUMBER(38,0) NOT NULL,
    customer_id  NUMBER(38,0),
    order_date   DATE,
    total_amount NUMBER(10,2),

    FOREIGN KEY (customer_id)
        REFERENCES analytics.sales.customers(customer_id),

    PRIMARY KEY (order_id)
);

-- ---------------------------------------------------
-- Snowflake: Create products table
-- ---------------------------------------------------
CREATE TABLE analytics.inventory.products (
    product_id       NUMBER(38,0) NOT NULL,
    product_name     STRING,
    price            NUMBER(10,2),
    stock_quantity   NUMBER(10,0),
    PRIMARY KEY (product_id)
);

-- ---------------------------------------------------
-- Snowflake: Create order_items table
-- ---------------------------------------------------
CREATE TABLE analytics.sales.order_items (
    order_item_id  NUMBER(38,0) NOT NULL,
    order_id       NUMBER(38,0),
    product_id     NUMBER(38,0),
    quantity       NUMBER(10,0),
    price          NUMBER(10,2),

    FOREIGN KEY (order_id)
        REFERENCES analytics.sales.orders(order_id),

    FOREIGN KEY (product_id)
        REFERENCES analytics.inventory.products(product_id),

    PRIMARY KEY (order_item_id)
);

-- ---------------------------------------------------
-- Snowflake: Create a view using JOIN + CTE
-- ---------------------------------------------------
CREATE OR REPLACE VIEW analytics.sales.vw_order_details AS
WITH enriched_orders AS (
    SELECT
        o.order_id,
        o.order_date,
        o.total_amount,
        c.customer_name,
        c.email
    FROM analytics.sales.orders o
    JOIN analytics.sales.customers c 
        ON o.customer_id = c.customer_id
)
SELECT
    eo.order_id,
    eo.order_date,
    eo.customer_name,
    eo.email,
    oi.product_id,
    p.product_name,
    oi.quantity,
    oi.price
FROM enriched_orders eo
LEFT JOIN analytics.sales.order_items oi 
    ON eo.order_id = oi.order_id
LEFT JOIN analytics.inventory.products p
    ON oi.product_id = p.product_id;
