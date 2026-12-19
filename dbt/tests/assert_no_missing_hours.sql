-- Every city should have a reading for every hour between the first and last loaded hour.
-- Returns one row per missing (city, hour). Zero rows = pass.

with bounds as (
    select min(observed_at_utc) as first_hour, max(observed_at_utc) as last_hour
    from {{ ref('fct_hourly_readings') }}
),

expected_hours as (
    select unnest(generate_series(first_hour, last_hour, interval 1 hour)) as observed_at_utc
    from bounds
),

expected as (
    select c.city_key, c.city_name, h.observed_at_utc
    from {{ ref('dim_city') }} c
    cross join expected_hours h
    where c.city_name <> 'Unknown'
)

select e.city_name, e.observed_at_utc
from expected e
left join {{ ref('fct_hourly_readings') }} f
    on  f.city_key = e.city_key
    and f.observed_at_utc = e.observed_at_utc
where f.reading_key is null
order by e.city_name, e.observed_at_utc