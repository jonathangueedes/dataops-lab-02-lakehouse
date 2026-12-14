select
    customer_id,
    name,
    email,
    created_at
from {{ source('raw', 'raw_customers') }}
