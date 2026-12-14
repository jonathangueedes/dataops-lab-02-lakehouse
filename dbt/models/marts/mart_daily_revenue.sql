select
    order_date,
    count(*) as order_count,
    sum(amount) as revenue
from {{ ref('fct_orders') }}
where status = 'completed'
group by order_date
