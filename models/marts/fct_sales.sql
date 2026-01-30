{{
    config(
        materialized='table'
    )
}}

/*
    Fact: Sales
    
    This fact table captures all sales transactions at the order line item grain.
    It follows the snowflake schema pattern with references to dimension tables.
    
    Grain: One row per order line item (product sold in an order)
*/

with orders as (
    select * from {{ ref('stg_raw_shop__orders') }}
),

order_items as (
    select * from {{ ref('stg_raw_shop__order_items') }}
),

dim_product as (
    select * from {{ ref('dim_product') }}
    where is_current = true
),

dim_customer as (
    select * from {{ ref('dim_customer') }}
    where is_current = true
),

sales_joined as (
    select
        -- Keys
        oi.order_item_id,
        o.order_id,
        o.customer_id,
        oi.product_id,
        
        -- Dimension surrogate keys (for snowflake joins)
        dp.product_sk,
        dc.customer_sk,
        
        -- Date dimensions
        o.order_date,
        extract(year from o.order_date) as order_year,
        extract(month from o.order_date) as order_month,
        extract(dow from o.order_date) as order_day_of_week,
        
        -- Order attributes
        o.order_status,
        o.payment_method,
        
        -- Measures
        oi.quantity,
        oi.unit_price,
        oi.discount_percent,
        oi.quantity * oi.unit_price as gross_amount,
        oi.quantity * oi.unit_price * (1 - coalesce(oi.discount_percent, 0) / 100) as net_amount,
        oi.quantity * oi.unit_price * coalesce(oi.discount_percent, 0) / 100 as discount_amount,
        
        -- Product cost at time of sale (for margin analysis)
        dp.cost_price as product_cost_price,
        oi.quantity * dp.cost_price as total_cost,
        (oi.quantity * oi.unit_price * (1 - coalesce(oi.discount_percent, 0) / 100)) - (oi.quantity * dp.cost_price) as profit_amount
        
    from order_items oi
    inner join orders o on oi.order_id = o.order_id
    left join dim_product dp on oi.product_id = dp.product_id
    left join dim_customer dc on o.customer_id = dc.customer_id
),

final as (
    select
        -- Surrogate key
        {{ dbt_utils.generate_surrogate_key(['order_item_id']) }} as sale_sk,
        
        -- All columns from join
        *
    from sales_joined
)

select * from final
