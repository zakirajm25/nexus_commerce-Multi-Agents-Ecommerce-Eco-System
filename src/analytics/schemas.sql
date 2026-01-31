-- Nexus-Commerce Analytics Schema
-- The Sensory Loop: Real-time behavioral analytics

-- Database setup
CREATE DATABASE IF NOT EXISTS nexus;
USE nexus;

-- ============================================================================
-- RAW EVENT INGESTION (Kafka Engine)
-- ============================================================================
-- This table subscribes to the Redpanda topic and acts as the entry point

CREATE TABLE IF NOT EXISTS raw_events_queue (
    event_time DateTime64(3),
    session_id String,
    user_id String,
    event_type String,
    product_id String,
    page_url String,
    scroll_depth Float32,
    time_on_element Float32,
    metadata String  -- JSON string for flexible attributes
) ENGINE = Kafka
SETTINGS 
    kafka_broker_list = 'redpanda:29092',
    kafka_topic_list = 'user_telemetry',
    kafka_group_name = 'nexus_analytics',
    kafka_format = 'JSONEachRow',
    kafka_num_consumers = 1;

-- ============================================================================
-- PERMANENT STORAGE (MergeTree)
-- ============================================================================
-- Stores all events permanently with efficient partitioning

CREATE TABLE IF NOT EXISTS user_events (
    event_time DateTime64(3),
    session_id String,
    user_id String,
    event_type String,
    product_id String,
    page_url String,
    scroll_depth Float32,
    time_on_element Float32,
    metadata String,
    date Date DEFAULT toDate(event_time)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (user_id, session_id, event_time)
TTL date + INTERVAL 90 DAY;

-- ============================================================================
-- MATERIALIZED VIEW: Auto-populate permanent storage
-- ============================================================================

CREATE MATERIALIZED VIEW IF NOT EXISTS user_events_mv TO user_events AS
SELECT 
    event_time,
    session_id,
    user_id,
    event_type,
    product_id,
    page_url,
    scroll_depth,
    time_on_element,
    metadata,
    toDate(event_time) as date
FROM raw_events_queue;

-- ============================================================================
-- INTENT SCORING TABLE
-- ============================================================================
-- Stores aggregated user behavior archetypes

CREATE TABLE IF NOT EXISTS user_intent_summaries (
    session_id String,
    user_id String,
    first_seen DateTime,
    last_seen DateTime,
    session_duration_seconds UInt32,
    total_clicks UInt32,
    total_hovers UInt32,
    spec_expansions UInt32,
    product_comparisons UInt32,
    cart_additions UInt32,
    checkout_stalls UInt32,
    avg_scroll_velocity Float32,
    intent_score Float32,
    archetype String,  -- 'researcher', 'impulse_buyer', 'at_risk', 'browser'
    updated_at DateTime DEFAULT now()
) ENGINE = SummingMergeTree()
ORDER BY (session_id, user_id)
PRIMARY KEY session_id;

-- ============================================================================
-- MATERIALIZED VIEW: Real-time Intent Scoring
-- ============================================================================
-- Calculates behavioral archetypes as events stream in

CREATE MATERIALIZED VIEW IF NOT EXISTS user_intent_mv TO user_intent_summaries AS
SELECT
    session_id,
    any(user_id) as user_id,
    min(event_time) as first_seen,
    max(event_time) as last_seen,
    dateDiff('second', min(event_time), max(event_time)) as session_duration_seconds,
    countIf(event_type = 'click') as total_clicks,
    countIf(event_type = 'hover') as total_hovers,
    countIf(event_type = 'spec_expand') as spec_expansions,
    countIf(event_type = 'product_compare') as product_comparisons,
    countIf(event_type = 'add_to_cart') as cart_additions,
    countIf(event_type = 'checkout_stall') as checkout_stalls,
    avg(scroll_depth / (time_on_element + 0.1)) as avg_scroll_velocity,
    
    -- Intent Score Calculation (0-100)
    least(100, (
        (spec_expansions * 15) +
        (product_comparisons * 10) +
        (session_duration_seconds / 60 * 5) +
        (total_clicks * 2) +
        (cart_additions * 20)
    )) as intent_score,
    
    -- Archetype Classification
    multiIf(
        spec_expansions >= 3 AND session_duration_seconds > 180, 'researcher',
        cart_additions > 0 AND session_duration_seconds < 120, 'impulse_buyer',
        cart_additions > 0 AND checkout_stalls > 0, 'at_risk',
        'browser'
    ) as archetype,
    
    now() as updated_at
FROM raw_events_queue
GROUP BY session_id;

-- ============================================================================
-- PRODUCT CATALOG
-- ============================================================================

CREATE TABLE IF NOT EXISTS products (
    product_id String,
    name String,
    category String,
    base_price Float32,
    cost Float32,
    stock_quantity UInt32,
    supplier_id String,
    technical_specs String,  -- JSON
    created_at DateTime DEFAULT now(),
    updated_at DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
ORDER BY product_id
PRIMARY KEY product_id;

-- ============================================================================
-- SALES HISTORY (for demand forecasting)
-- ============================================================================

CREATE TABLE IF NOT EXISTS sales_history (
    sale_id String,
    product_id String,
    quantity UInt32,
    unit_price Float32,
    total_amount Float32,
    user_id String,
    sale_date DateTime,
    date Date DEFAULT toDate(sale_date)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (product_id, sale_date);

-- ============================================================================
-- NEGOTIATION LOG (for agent tracking)
-- ============================================================================

CREATE TABLE IF NOT EXISTS negotiations (
    negotiation_id String,
    session_id String,
    user_id String,
    product_id String,
    initial_price Float32,
    final_price Float32,
    discount_percent Float32,
    agent_reasoning String,
    status String,  -- 'pending', 'accepted', 'rejected'
    created_at DateTime DEFAULT now(),
    updated_at DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (negotiation_id, created_at);

-- ============================================================================
-- HELPER VIEWS FOR ANALYTICS
-- ============================================================================

-- Real-time conversion funnel
CREATE VIEW IF NOT EXISTS conversion_funnel AS
SELECT
    toDate(event_time) as date,
    countDistinct(session_id) as total_sessions,
    countDistinctIf(session_id, event_type = 'product_view') as product_views,
    countDistinctIf(session_id, event_type = 'add_to_cart') as cart_additions,
    countDistinctIf(session_id, event_type = 'checkout_start') as checkout_starts,
    countDistinctIf(session_id, event_type = 'purchase') as purchases
FROM user_events
GROUP BY date
ORDER BY date DESC;

-- Product engagement metrics
CREATE VIEW IF NOT EXISTS product_engagement AS
SELECT
    product_id,
    count() as total_interactions,
    countIf(event_type = 'click') as clicks,
    countIf(event_type = 'spec_expand') as spec_views,
    countIf(event_type = 'add_to_cart') as cart_adds,
    avg(time_on_element) as avg_time_spent
FROM user_events
WHERE product_id != ''
GROUP BY product_id
ORDER BY total_interactions DESC;
