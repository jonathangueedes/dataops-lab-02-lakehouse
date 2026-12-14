select
    customer_id,
    name,
    email,
    created_at
from {{ ref('stg_customers') }}
