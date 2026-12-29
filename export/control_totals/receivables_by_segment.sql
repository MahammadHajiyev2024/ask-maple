-- Money customers still owe, for each customer segment and in total.
-- The rules are the same as in receivables_by_year.sql.

with last_sale as (
    select max(date_key) as date_key
    from gold.fact_sales
)

select
    c.segment,
    sum(f.outstanding_amount_gbp) as accounts_receivable_gbp,
    sum(
        case
            when f.outstanding_amount_gbp > 0 and f.due_date_key < l.date_key
                then f.outstanding_amount_gbp
            else 0
        end
    )
    / nullif(sum(greatest(f.outstanding_amount_gbp, 0)), 0) as overdue_share
from gold.fact_receivables as f
cross join last_sale as l
left join gold.dim_customer as c
    on f.customer_key = c.customer_key
group by rollup (c.segment)
