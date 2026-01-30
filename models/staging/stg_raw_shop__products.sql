with source as (
    select * from {{ source('raw_shop', 'products') }}
),

renamed as (
    select
        product_id,
        product_name,
        category_id,
        category_name,
        brand,
        unit_price,
        cost_price,
        created_at,
        updated_at
    from source
)

select * from renamed
