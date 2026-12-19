-- Returns a row if silver and gold disagree on how many city-hours exist. Zero rows = pass.

with silver_hours as (
    select city_name, observed_at_utc from {{ ref('stg_open_meteo__weather') }}
    union
    select city_name, observed_at_utc from {{ ref('stg_open_meteo__air_quality') }}
),

counts as (
    select
        (select count(*) from silver_hours)                    as silver_city_hours,
        (select count(*) from {{ ref('fct_hourly_readings') }}) as gold_rows
)

select * from counts
where silver_city_hours <> gold_rows