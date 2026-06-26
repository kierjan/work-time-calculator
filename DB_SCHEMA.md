# Chargeback Evidence Generator - Database Schema

## Users Table
- id: UUID (primary key)
- email: VARCHAR(255) unique not null
- password_hash: VARCHAR(255) not null
- full_name: VARCHAR(255)
- created_at: TIMESTAMP default now()
- updated_at: TIMESTAMP default now()

## Organizations Table
- id: UUID (primary key)
- name: VARCHAR(255) not null
- owner_id: UUID references Users(id)
- stripe_customer_id: VARCHAR(255) unique
- stripe_subscription_id: VARCHAR(255) unique
- subscription_status: VARCHAR(50) default 'inactive'
- subscription_plan: VARCHAR(50) default 'free'
- created_at: TIMESTAMP default now()
- updated_at: TIMESTAMP default now()

## Organization Members Table
- id: UUID (primary key)
- organization_id: UUID references Organizations(id) on delete cascade
- user_id: UUID references Users(id) on delete cascade
- role: VARCHAR(50) default 'member' (owner, admin, member)
- created_at: TIMESTAMP default now()

## Shopify Stores Table
- id: UUID (primary key)
- organization_id: UUID references Organizations(id) on delete cascade
- shop_domain: VARCHAR(255) unique not null
- access_token: VARCHAR(255) not null
- webhook_secret: VARCHAR(255)
- is_active: BOOLEAN default true
- last_synced_at: TIMESTAMP
- created_at: TIMESTAMP default now()
- updated_at: TIMESTAMP default now()

## Chargebacks Table
- id: UUID (primary key)
- organization_id: UUID references Organizations(id) on delete cascade
- shopify_store_id: UUID references Shopify Stores(id)
- chargeback_id: VARCHAR(255) not null
- order_id: VARCHAR(255) not null
- amount: DECIMAL(10,2) not null
- currency: VARCHAR(3) default 'USD'
- reason: VARCHAR(255)
- status: VARCHAR(50) default 'new' (new, processing, submitted, won, lost)
- due_date: TIMESTAMP
- evidence_generated: BOOLEAN default false
- evidence_pdf_url: VARCHAR(500)
- win_probability: DECIMAL(5,2)
- ai_analysis: JSONB
- created_at: TIMESTAMP default now()
- updated_at: TIMESTAMP default now()

## Evidence Packages Table
- id: UUID (primary key)
- chargeback_id: UUID references Chargebacks(id) on delete cascade
- package_type: VARCHAR(50) not null
- content: JSONB not null
- pdf_url: VARCHAR(500)
- generated_at: TIMESTAMP default now()

## API Keys Table
- id: UUID (primary key)
- organization_id: UUID references Organizations(id) on delete cascade
- name: VARCHAR(255) not null
- key_hash: VARCHAR(255) not null
- is_active: BOOLEAN default true
- last_used_at: TIMESTAMP
- created_at: TIMESTAMP default now()

## Audit Logs Table
- id: UUID (primary key)
- organization_id: UUID references Organizations(id)
- user_id: UUID references Users(id)
- action: VARCHAR(255) not null
- resource_type: VARCHAR(100)
- resource_id: UUID
- metadata: JSONB
- created_at: TIMESTAMP default now()
