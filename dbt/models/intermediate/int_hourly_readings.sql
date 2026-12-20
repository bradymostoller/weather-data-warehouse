with weather as (
    select * from {{ ref('stg_open_meteo__weather') }}
),

air as (
    select * from {{ ref('stg_open_meteo__air_quality') }}
),

joined as (
    select
        w.temperature_c,
        w.relative_humidity_pct,
        w.apparent_temperature_c,
        w.precipitation_mm,
        w.wind_speed_kmh,
        w.weather_code,
        a.pm2_5_ugm3,
        a.pm10_ugm3,
        a.ozone_ugm3,
        a.us_aqi,
        coalesce(w.city_name, a.city_name) as city_name,
        coalesce(w.observed_at_utc, a.observed_at_utc) as observed_at_utc
    from weather as w
    full outer join air as a
        on
            w.city_name = a.city_name
            and w.observed_at_utc = a.observed_at_utc
)

select
    *,
    -- convert UTC to Arizona local time
    (observed_at_utc at time zone 'UTC') at time zone 'America/Phoenix' as observed_at_local
from joined
