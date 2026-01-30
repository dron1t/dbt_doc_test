with source as (
    select * from {{ source('raw_shop', 'order_items') }}
),

renamed as (
    select
        order_item_id,
        order_id,
        product_id,
        quantity,
        unit_price,
        discount_percent
    from source
)

select * from renamed
