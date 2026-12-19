with days as (
    {{ dbt_utils.date_spine(
        datepart = "day",
        start_date = "cast('2026-01-01' as date)",
        end_date = "cast('2028-01-01' as date)"
    ) }}
)

select
    cast(strftime(date_day, '%Y%m%d') as integer)  as date_key,     
    cast(date_day as date)                         as date_day,
    dayname(date_day)                              as day_name,
    isodow(date_day)                               as day_of_week,  
    isodow(date_day) in (6, 7)                     as is_weekend,
    monthname(date_day)                            as month_name,
    month(date_day)                                as month_number,
    quarter(date_day)                              as quarter,
    year(date_day)                                 as year,
    
    (date_day between make_date(year(date_day), 6, 15)
                  and make_date(year(date_day), 9, 30)) as is_monsoon_season
from days