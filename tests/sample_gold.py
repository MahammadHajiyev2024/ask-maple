"""A tiny copy of the gold tables, small enough to check the answers by hand."""

# Three sales invoices (100, 200 and 300) and one return (-60).
# INV-1 has two lines, one per category. Customer C1 has two versions (keys 11 and 12)
# because they moved from Retail to Wholesale. A pound is worth $2 in 2024 and $1.25 in 2025.
# The last sale is on 2025-06-20, so an invoice due that day is not overdue yet. The -10 is a
# refund the customer has not been paid back.
SAMPLE_GOLD = """
create schema gold;

create table gold.dim_date (date_key integer, year integer);
insert into gold.dim_date values (20240315, 2024), (20250110, 2025), (20250620, 2025);

create table gold.dim_customer (customer_key bigint, customer_id varchar, segment varchar);
insert into gold.dim_customer values
    (11, 'C1', 'Retail'), (12, 'C1', 'Wholesale'), (21, 'C2', 'Retail');

create table gold.dim_product (product_key bigint, category varchar);
insert into gold.dim_product values (1, 'Candles'), (2, 'Mugs');

create table gold.fact_sales (
    date_key integer,
    customer_key bigint,
    product_key bigint,
    invoice_id varchar,
    is_return boolean,
    quantity decimal(18, 4),
    net_amount_gbp decimal(18, 2),
    net_amount_usd decimal(18, 2),
    cost_amount_gbp decimal(18, 2),
    cost_amount_usd decimal(18, 2)
);
insert into gold.fact_sales values
    (20240315, 11, 1, 'INV-1', false, 6, 60, 120, 30, 60),
    (20240315, 11, 2, 'INV-1', false, 4, 40, 80, 18, 36),
    (20250110, 12, 1, 'INV-2', false, 20, 200, 250, 150, 187.50),
    (20250110, 21, 2, 'INV-3', false, 30, 300, 375, 225, 281.25),
    (20250620, 21, 2, 'RET-1', true, -6, -60, -75, -45, -56.25);

create table gold.fact_receivables (
    due_date_key integer,
    customer_key bigint,
    outstanding_amount_gbp decimal(18, 2),
    outstanding_amount_usd decimal(18, 2)
);
insert into gold.fact_receivables values
    (20240315, 11, 30, 60),
    (20250110, 12, 90, 112.50),
    (20250620, 21, 30, 37.50),
    (20250620, 21, -10, -12.50);

create table gold.fact_stock_movements (
    date_key integer,
    product_key bigint,
    quantity_change decimal(18, 4),
    value_change_gbp decimal(18, 2),
    value_change_usd decimal(18, 2)
);
insert into gold.fact_stock_movements values
    (20240315, 1, 100, 500, 1000),
    (20240315, 2, 50, 100, 200),
    (20250110, 1, -20, -100, -125),
    (20250620, 2, 10, 20, 25);
"""
