-- Полная стоимость заказа с учётом материалов

SELECT 
    o.id AS order_id,
    p.name AS product_name,
    oi.quantity AS quantity,
    m.name AS material_name,
    s.quantity AS material_rate_per_unit,
    m.price AS material_price,
    (s.quantity * m.price) AS material_cost_per_pizza,
    (s.quantity * m.price * oi.quantity) AS total_material_cost_for_order
FROM orders o
JOIN order_items oi ON o.id = oi.order_id
JOIN products p ON oi.product_id = p.id
JOIN specifications s ON p.id = s.product_id
JOIN materials m ON s.material_id = m.id
WHERE o.id = 1;

-- Итоговая стоимость заказа
SELECT 
    o.id AS order_id,
    SUM(s.quantity * m.price * oi.quantity) AS total_materials_cost,
    SUM(oi.price_at_time * oi.quantity) AS total_order_price
FROM orders o
JOIN order_items oi ON o.id = oi.order_id
JOIN products p ON oi.product_id = p.id
JOIN specifications s ON p.id = s.product_id
JOIN materials m ON s.material_id = m.id
WHERE o.id = 1
GROUP BY o.id;
