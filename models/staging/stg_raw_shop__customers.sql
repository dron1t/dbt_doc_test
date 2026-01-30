with source as (
    select * from {{ source('raw_shop', 'customers') }}
),

renamed as (
    select
        customer_id,
        email,
        first_name,
        last_name,
        phone,
        city,
        country,
        registration_date,
        updated_at
    from source
)

select * from renamed
