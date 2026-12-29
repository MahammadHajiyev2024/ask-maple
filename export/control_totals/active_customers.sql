-- Active customers, for each year and in total.
--
-- Rule: count the different customers who appear on an invoice. A customer who
-- bought in two years counts once in each year, and only once in the total.
--
-- Result: two columns, one row per year, plus one total row where year is null.
--   year, active_customers
--
-- Tables: gold.fact_sales, gold.dim_date (join on date_key) and
-- gold.dim_customer (join on customer_key).

select
    d.year,
    count(distinct c.customer_id) as active_customers
from gold.fact_sales as f
left join gold.dim_date as d
    on f.date_key = d.date_key
left join gold.dim_customer as c
    on f.customer_key = c.customer_key
group by rollup (d.year)
