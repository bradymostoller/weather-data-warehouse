with source as (
    select * from {{ source('bronze', 'air_quality') }}
),

unnested as (
    select
        _city                              as city_name,
        _data_date::date                   as data_date,
        _ingested_at::timestamptz          as ingested_at,
        unnest(response.hourly.time)       as observed_at_raw,
        unnest(response.hourly.pm2_5)      as pm2_5_ugm3,
        unnest(response.hourly.pm10)       as pm10_ugm3,
        unnest(response.hourly.ozone)      as ozone_ugm3,
        unnest(response.hourly.us_aqi)     as us_aqi
    from source
),

typed as (
    select
        city_name,
        data_date,
        observed_at_raw::timestamp         as observed_at_utc,
        pm2_5_ugm3::double                 as pm2_5_ugm3,
        pm10_ugm3::double                  as pm10_ugm3,
        ozone_ugm3::double                 as ozone_ugm3,
        us_aqi::integer                    as us_aqi,
        timezone('UTC', ingested_at)       as ingested_at_utc
    from unnested
)

select *
from typed
where observed_at_utc < ingested_at_utc
qualify row_number() over (
    partition by city_name, observed_at_utc
    order by ingested_at_utc desc
) = 1