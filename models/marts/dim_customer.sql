{{
    config(
        materialized='table'
    )
}}

/*
    Dimension: Customers (SCD Type 2)
    
    This dimension tracks customer attributes over time using SCD2.
    The snapshot handles versioning - this model reads from the snapshot.
    
    Grain: One row per customer per version (valid_from to valid_to period)
*/

with customer_snapshot as (
    select * from {{ ref('snap_customers') }}
),

final as (
    select
        -- Surrogate key for SCD2
        {{ dbt_utils.generate_surrogate_key(['customer_id', 'dbt_valid_from']) }} as customer_sk,
        
        -- Natural key
        customer_id,
        
        -- Customer attributes
        email,
        first_name,
        last_name,
        first_name || ' ' || last_name as full_name,
        phone,
        
        -- Location
        city,
        country,
        
        -- Dates
        registration_date,
        extract(year from registration_date) as registration_year,
        
        -- SCD2 metadata
        dbt_valid_from as valid_from,
        dbt_valid_to as valid_to,
        case when dbt_valid_to is null then true else false end as is_current,
        
        -- Audit
        updated_at
        1 as source_system_id
    from customer_snapshot
)

select * from final
