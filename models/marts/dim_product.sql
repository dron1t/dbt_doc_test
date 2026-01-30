{{
    config(
        materialized='table'
    )
}}

/*
    Dimension: Products (SCD Type 2)
    
    This dimension tracks product attributes over time using SCD2.
    The snapshot handles versioning - this model reads from the snapshot.
    
    Grain: One row per product per version (valid_from to valid_to period)
*/

with product_snapshot as (
    select * from {{ ref('snap_products') }}
),

final as (
    select
        -- Surrogate key for SCD2
        {{ dbt_utils.generate_surrogate_key(['product_id', 'dbt_valid_from']) }} as product_sk,
        
        -- Natural key
        product_id,
        
        -- Product attributes
        product_name,
        category_id,
        category_name,
        brand,
        
        -- Pricing
        unit_price,
        cost_price,
        unit_price - cost_price as margin_amount,
        case 
            when cost_price > 0 then round((unit_price - cost_price) / cost_price * 100, 2)
            else 0 
        end as margin_percent,
        
        -- SCD2 metadata
        dbt_valid_from as valid_from,
        dbt_valid_to as valid_to,
        case when dbt_valid_to is null then true else false end as is_current,
        
        -- Audit
        created_at,
        updated_at
    from product_snapshot
)

select * from final
