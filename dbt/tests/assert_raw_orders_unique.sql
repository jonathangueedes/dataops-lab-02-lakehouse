select
    order_id,
    count(*) as row_count
from {{ source('raw', 'raw_orders') }}
group by order_id
having count(*) > 1
