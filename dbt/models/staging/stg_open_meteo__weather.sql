with source as (
    select * from {{ source('bronze', 'weather') }}
),

unnested as (
    select
        _city                                    as city_name,
        _data_date::date                         as data_date,
        _ingested_at::timestamptz                as ingested_at,
        unnest(response.hourly.time)             as observed_at_raw,
        unnest(response.hourly.temperature_2m)       as temperature_c,
        unnest(response.hourly.relative_humidity_2m) as relative_humidity_pct,
        unnest(response.hourly.apparent_temperature) as apparent_temperature_c,
        unnest(response.hourly.precipitation)        as precipitation_mm,
        unnest(response.hourly.wind_speed_10m)       as wind_speed_kmh,
        unnest(response.hourly.weather_code)         as weather_code
    from source
),

typed as (
    select
        city_name,
        data_date,
        observed_at_raw::timestamp                 as observed_at_utc,
        temperature_c::double                      as temperature_c,
        relative_humidity_pct::double              as relative_humidity_pct,
        apparent_temperature_c::double             as apparent_temperature_c,
        precipitation_mm::double                   as precipitation_mm,
        wind_speed_kmh::double                     as wind_speed_kmh,
        weather_code::integer                      as weather_code,
        timezone('UTC', ingested_at)               as ingested_at_utc
    from unnested
)

select *
from typed
-- keep only hours that had already happened when the data was pulled (drop forecasts)
where observed_at_utc < ingested_at_utc
-- one row per city per hour; if a day was re-pulled, keep the newest pull
qualify row_number() over (
    partition by city_name, observed_at_utc
    order by ingested_at_utc desc
) = 1