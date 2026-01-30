with source as (
    select * from {{ source('raw_shop', 'orders') }}
),

renamed as (
    select
        order_id,
        customer_id,
        order_date,
        order_status,
        total_amount,
        discount_amount,
        shipping_cost,
        payment_method
    from source
)

select * from renamed
