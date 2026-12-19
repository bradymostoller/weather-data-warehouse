{{ config(
    materialized = 'incremental',
    unique_key = 'reading_key',
    incremental_strategy = 'delete+insert'
) }}

with readings as (
    select * from {{ ref('int_hourly_readings') }}
    {% if is_incremental() %}
    -- reprocess a 2-day lookback window to catch late or re-pulled data
    where observed_at_utc >= (select max(observed_at_utc) from {{ this }}) - interval 2 day
    {% endif %}
),

cities as (
    select city_key, city_name from {{ ref('dim_city') }}
)

select
    {{ dbt_utils.generate_surrogate_key(['r.city_name', 'r.observed_at_utc']) }} as reading_key,
    coalesce(c.city_key, {{ dbt_utils.generate_surrogate_key(["'unknown'"]) }}) as city_key,
    cast(strftime(r.observed_at_local, '%Y%m%d') as integer)                     as date_key,
    r.observed_at_utc,
    r.observed_at_local,
    hour(r.observed_at_local)                                                     as local_hour,
    r.temperature_c,
    r.relative_humidity_pct,
    r.apparent_temperature_c,
    r.precipitation_mm,
    r.wind_speed_kmh,
    r.weather_code,
    r.pm2_5_ugm3,
    r.pm10_ugm3,
    r.ozone_ugm3,
    r.us_aqi,
    case
        when r.us_aqi is null then 'Unknown'
        when r.us_aqi <= 50  then 'Good'
        when r.us_aqi <= 100 then 'Moderate'
        when r.us_aqi <= 150 then 'Unhealthy for Sensitive Groups'
        when r.us_aqi <= 200 then 'Unhealthy'
        when r.us_aqi <= 300 then 'Very Unhealthy'
        else 'Hazardous'
    end                                                                           as aqi_category
from readings r
left join cities c on r.city_name = c.city_name