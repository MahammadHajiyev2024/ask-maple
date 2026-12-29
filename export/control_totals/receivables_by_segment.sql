-- Money customers still owe, for each customer segment and in total.
-- The rules are the same as in receivables_by_year.sql.

select
    c.segment,
    sum(f.outstanding_amount_gbp) as accounts_receivable_gbp,
    sum(case when f.is_overdue then f.outstanding_amount_gbp else 0 end)
    / nullif(sum(f.outstanding_amount_gbp), 0) as overdue_share
from gold.fact_receivables as f
left join gold.dim_customer as c
    on f.customer_key = c.customer_key
group by rollup (c.segment)
