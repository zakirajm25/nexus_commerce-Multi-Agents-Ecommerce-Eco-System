-- Simplified seed data for Nexus-Commerce demo
-- Using individual INSERT statements for compatibility

-- ============================================================================
-- SAMPLE PRODUCTS
-- ============================================================================

INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-001', 'Industrial Servo Motor X500', 'Motors', 1299.99, 780.00, 45, 'SUP-TECH-01', '{"voltage": "220V", "power": "5kW", "rpm": "3000", "torque": "16Nm"}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-002', 'Precision Ball Bearing Set', 'Components', 89.99, 35.00, 230, 'SUP-PARTS-02', '{"material": "stainless_steel", "size": "6mm-20mm", "count": 50}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-003', 'CNC Router Bit Kit Pro', 'Tools', 249.99, 120.00, 67, 'SUP-TOOLS-01', '{"material": "carbide", "shank": "1/4inch", "pieces": 24}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-004', 'Hydraulic Pump HP-2000', 'Hydraulics', 2499.99, 1500.00, 12, 'SUP-HYDRO-01', '{"pressure": "2000psi", "flow_rate": "15L/min", "power": "3HP"}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-005', 'Smart PLC Controller', 'Electronics', 899.99, 450.00, 34, 'SUP-TECH-01', '{"inputs": 16, "outputs": 12, "protocol": "Modbus", "memory": "128KB"}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-006', 'Pneumatic Cylinder 100mm', 'Pneumatics', 179.99, 85.00, 156, 'SUP-PNEUM-01', '{"bore": "100mm", "stroke": "200mm", "pressure": "10bar"}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-007', 'Variable Frequency Drive', 'Electronics', 1599.99, 950.00, 28, 'SUP-TECH-01', '{"power": "7.5kW", "voltage": "380V", "control": "vector"}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-008', 'Linear Guide Rail 1m', 'Components', 329.99, 180.00, 89, 'SUP-PARTS-02', '{"length": "1000mm", "width": "15mm", "load": "500kg"}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-009', 'Rotary Encoder Absolute', 'Sensors', 449.99, 220.00, 52, 'SUP-TECH-01', '{"resolution": "4096ppr", "interface": "SSI", "shaft": "10mm"}');
INSERT INTO products (product_id, name, category, base_price, cost, stock_quantity, supplier_id, technical_specs) VALUES ('PROD-010', 'Emergency Stop Button Kit', 'Safety', 45.99, 18.00, 340, 'SUP-SAFETY-01', '{"type": "mushroom", "contacts": "NC+NO", "color": "red"}');

-- ============================================================================
-- HISTORICAL SALES DATA (for ML training)
-- ============================================================================

INSERT INTO sales_history (sale_id, product_id, quantity, unit_price, total_amount, user_id, sale_date)
SELECT
    concat('SALE-', toString(number)) as sale_id,
    ['PROD-001', 'PROD-002', 'PROD-003', 'PROD-004', 'PROD-005', 'PROD-006', 'PROD-007', 'PROD-008', 'PROD-009', 'PROD-010'][1 + (number % 10)] as product_id,
    1 + (number % 5) as quantity,
    [1299.99, 89.99, 249.99, 2499.99, 899.99, 179.99, 1599.99, 329.99, 449.99, 45.99][1 + (number % 10)] as unit_price,
    (1 + (number % 5)) * [1299.99, 89.99, 249.99, 2499.99, 899.99, 179.99, 1599.99, 329.99, 449.99, 45.99][1 + (number % 10)] as total_amount,
    concat('USER-', toString(1 + (number % 50))) as user_id,
    now() - INTERVAL (number % 90) DAY - INTERVAL (number % 24) HOUR as sale_date
FROM numbers(500);

-- ============================================================================
-- SAMPLE USER EVENTS (for testing intent scoring)
-- ============================================================================

INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 5 MINUTE, 'SESS-RESEARCH-01', 'USER-101', 'product_view', 'PROD-001', '/product/PROD-001', 0.0, 0.0, '{}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 4 MINUTE, 'SESS-RESEARCH-01', 'USER-101', 'spec_expand', 'PROD-001', '/product/PROD-001', 45.2, 32.5, '{"section": "technical"}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 3 MINUTE, 'SESS-RESEARCH-01', 'USER-101', 'spec_expand', 'PROD-001', '/product/PROD-001', 68.7, 45.8, '{"section": "compatibility"}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 2 MINUTE, 'SESS-RESEARCH-01', 'USER-101', 'product_compare', 'PROD-001', '/compare', 30.0, 28.3, '{"comparing_with": "PROD-007"}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 1 MINUTE, 'SESS-RESEARCH-01', 'USER-101', 'spec_expand', 'PROD-001', '/product/PROD-001', 85.3, 52.1, '{"section": "reviews"}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 2 MINUTE, 'SESS-IMPULSE-01', 'USER-102', 'product_view', 'PROD-002', '/product/PROD-002', 0.0, 0.0, '{}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 90 SECOND, 'SESS-IMPULSE-01', 'USER-102', 'click', 'PROD-002', '/product/PROD-002', 25.0, 8.5, '{"element": "price"}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 60 SECOND, 'SESS-IMPULSE-01', 'USER-102', 'add_to_cart', 'PROD-002', '/product/PROD-002', 30.0, 12.0, '{"quantity": 1}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 30 SECOND, 'SESS-IMPULSE-01', 'USER-102', 'checkout_start', '', '/checkout', 0.0, 0.0, '{}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 10 MINUTE, 'SESS-ATRISK-01', 'USER-103', 'product_view', 'PROD-004', '/product/PROD-004', 0.0, 0.0, '{}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 8 MINUTE, 'SESS-ATRISK-01', 'USER-103', 'add_to_cart', 'PROD-004', '/product/PROD-004', 40.0, 25.0, '{"quantity": 1}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 6 MINUTE, 'SESS-ATRISK-01', 'USER-103', 'checkout_start', '', '/checkout', 0.0, 0.0, '{}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 3 MINUTE, 'SESS-ATRISK-01', 'USER-103', 'checkout_stall', '', '/checkout', 15.0, 180.0, '{"stage": "payment"}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 3 MINUTE, 'SESS-BROWSER-01', 'USER-104', 'product_view', 'PROD-005', '/product/PROD-005', 0.0, 0.0, '{}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 2 MINUTE, 'SESS-BROWSER-01', 'USER-104', 'click', 'PROD-005', '/product/PROD-005', 20.0, 8.0, '{"element": "image"}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 1 MINUTE, 'SESS-BROWSER-01', 'USER-104', 'product_view', 'PROD-006', '/product/PROD-006', 0.0, 0.0, '{}');
INSERT INTO user_events (event_time, session_id, user_id, event_type, product_id, page_url, scroll_depth, time_on_element, metadata) VALUES (now() - INTERVAL 30 SECOND, 'SESS-BROWSER-01', 'USER-104', 'hover', 'PROD-006', '/product/PROD-006', 10.0, 5.0, '{"element": "add_to_cart_button"}');

-- ============================================================================
-- SAMPLE NEGOTIATIONS (for agent history)
-- ============================================================================

INSERT INTO negotiations (negotiation_id, session_id, user_id, product_id, initial_price, final_price, discount_percent, agent_reasoning, status) VALUES ('NEG-001', 'SESS-RESEARCH-01', 'USER-101', 'PROD-001', 1299.99, 1169.99, 10.0, 'High intent score (85), researcher archetype, predicted LTV $5000+', 'accepted');
INSERT INTO negotiations (negotiation_id, session_id, user_id, product_id, initial_price, final_price, discount_percent, agent_reasoning, status) VALUES ('NEG-002', 'SESS-ATRISK-01', 'USER-103', 'PROD-004', 2499.99, 2374.99, 5.0, 'Cart abandonment risk detected, minimal discount to retain sale', 'pending');
INSERT INTO negotiations (negotiation_id, session_id, user_id, product_id, initial_price, final_price, discount_percent, agent_reasoning, status) VALUES ('NEG-003', 'SESS-IMPULSE-01', 'USER-102', 'PROD-002', 89.99, 89.99, 0.0, 'Impulse buyer, no discount needed, high conversion probability', 'accepted');
