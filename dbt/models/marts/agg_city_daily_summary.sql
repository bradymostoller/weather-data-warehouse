with readings as (
    select * from {{ ref('fct_hourly_readings') }}
),

cities as (
    select city_key, city_name from {{ ref('dim_city') }}
),

dates as (
    select date_key, date_day, day_name, is_weekend from {{ ref('dim_date') }}
)

select
    r.city_key,
    r.date_key,
    c.city_name,
    d.date_day,
    d.day_name,
    d.is_weekend,
    count(*)                                         as hours_reported,
    max(r.temperature_c)                             as max_temperature_c,
    arg_max(r.observed_at_local, r.temperature_c)    as hottest_hour_local,
    min(r.temperature_c)                             as min_temperature_c,
    round(avg(r.temperature_c), 1)                   as avg_temperature_c,
    sum(r.precipitation_mm)                          as total_precipitation_mm,
    max(r.us_aqi)                                    as max_us_aqi,
    arg_max(r.observed_at_local, r.us_aqi)           as worst_aqi_hour_local,
    arg_max(r.aqi_category, r.us_aqi)                as worst_aqi_category,
    count(*) = 24                                    as is_complete_day
from readings r
join cities c on r.city_key = c.city_key
join dates d on r.date_key = d.date_key
group by all