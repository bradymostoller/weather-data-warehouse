with cities as (
    select * from {{ ref('cities') }}
)

select
    {{ dbt_utils.generate_surrogate_key(['city_name']) }} as city_key,
    city_name,
    state,
    latitude,
    longitude,
    local_timezone
from cities

union all

select
    {{ dbt_utils.generate_surrogate_key(["'unknown'"]) }},
    'Unknown',
    null,
    null,
    null,
    'UTC'
