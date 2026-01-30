---
description: This file contains instructions for using GitHub Copilot in the dbt_doc_gate project.
applyTo: **
---
When suggesting code completions or snippets, ensure they align with the dbt_doc_gate project's architecture and conventions, particularly regarding SCD Type 2 dimensions, naming patterns, and documentation requirements.  Adhere to the SQL style guidelines specified in the project overview, including the use of lowercase keywords and CTEs. Always prioritize suggestions that enhance code readability and maintainability, and avoid suggesting any actions related to committing or pushing code changes.  

# Copilot Instructions for dbt_doc_gate

## Project Overview
Online shop analytics warehouse using **snowflake schema** with **SCD Type 2** dimensions. PostgreSQL target. Poetry for dependency management.

## Architecture
```
fct_sales (grain: order_item) ──► dim_product (SCD2), dim_customer (SCD2)
     ▲                                    ▲
     │                              snap_products, snap_customers
stg_raw_shop__orders/items         stg_raw_shop__products/customers
     ▲                                    ▲
raw_shop source (products, customers, orders, order_items)
```

## Project Structure
```
models/staging/     # stg_<source>__<table>.sql - light transformations
models/marts/       # dim_*/fct_* - business logic, SCD2 dimensions
snapshots/          # snap_* - dbt snapshots for SCD2 tracking
```

## Key Conventions

### Naming Patterns
- **Staging**: `stg_raw_shop__<table>.sql` (double underscore separates source)
- **Dimensions**: `dim_<entity>.sql` with SCD2 via snapshots
- **Facts**: `fct_<entity>.sql` with surrogate keys
- **Snapshots**: `snap_<entity>.sql`

### SCD2 Pattern (Critical)
Dimensions read from snapshots, not staging:
```sql
-- dim_product.sql reads from snap_products, NOT stg_raw_shop__products
select * from {{ ref('snap_products') }}
```
Surrogate keys combine natural key + valid_from:
```sql
{{ dbt_utils.generate_surrogate_key(['product_id', 'dbt_valid_from']) }} as product_sk
```

### SQL Style
- Lowercase keywords, CTEs over subqueries
- `{{ ref('model') }}` for models, `{{ source('raw_shop', 'table') }}` for sources
- Always include `is_current` flag in dimensions

### Documentation Requirements
- Every model needs `description` in YAML (`_stg_models.yml`, `_marts_models.yml`)
- All mart columns must be documented
- Primary keys require `unique` + `not_null` tests

## Commands (use Poetry)
```bash
poetry run dbt deps          # Install dbt_utils
poetry run dbt snapshot      # Run SCD2 snapshots first
poetry run dbt build         # Run + test all models
poetry run dbt run -s marts  # Run only mart layer
```

## Key Files
- `models/staging/_sources.yml` - source definitions
- `models/marts/_marts_models.yml` - mart documentation
- `snapshots/snap_*.sql` - SCD2 snapshot configs

## Profiles & Environments
- Local development: `profiles.yml` in `~/.dbt/`
- CI/CD: Environment variables for `DBT_` prefixed configs

## Follow theese
- Adhere to naming conventions strictly
- Ensure all documentation is complete before merging
- Validate SCD2 logic with snapshots prior to running marts 
- Don't try to commit & push, let the user do it him/herself
- Use Poetry for all dependency and environment management
- Always run `dbt snapshot` before `dbt run` to keep dimensions up to date
- When referencing models, always use `{{ ref('model_name') }}` to ensure dependencies are tracked correctly
