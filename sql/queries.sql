-- 1. Список товаров
SELECT id, name, stand, unit_price FROM products ORDER BY name;
-- 2. Список продавцов
SELECT id, name, contact FROM sellers ORDER BY name;
-- 3. Товары на стенде (WHERE)
SELECT id, name FROM products WHERE stand = 'Стенд A-12';
-- 4. Продажи за дату (WHERE)
SELECT id, product_id, quantity FROM sales WHERE sale_date = '2026-09-13';
-- 5. Товары и продавцы (JOIN)
SELECT p.name, s.name AS seller_name FROM products p JOIN sellers s ON s.id = p.seller_id;
-- 6. Продажи и товары (JOIN)
SELECT sa.id, p.name, sa.quantity FROM sales sa JOIN products p ON p.id = sa.product_id;
-- 7. Общая выручка активных продаж (агрегация)
SELECT COALESCE(SUM(revenue), 0) AS revenue FROM sales WHERE is_cancelled = 0;
-- 8. Средняя цена товара (агрегация)
SELECT COALESCE(AVG(unit_price), 0) AS average_price FROM products;
-- 9. Продажи по товарам (GROUP BY)
SELECT p.id, p.name, COALESCE(SUM(CASE WHEN sa.is_cancelled = 0 THEN sa.quantity ELSE 0 END), 0) AS sold
FROM products p LEFT JOIN sales sa ON sa.product_id = p.id GROUP BY p.id, p.name;
-- 10. Выручка по продавцам (GROUP BY, HAVING)
SELECT s.id, s.name, COALESCE(SUM(CASE WHEN sa.is_cancelled = 0 THEN sa.revenue ELSE 0 END), 0) AS revenue
FROM sellers s LEFT JOIN products p ON p.seller_id = s.id
LEFT JOIN sales sa ON sa.product_id = p.id
GROUP BY s.id, s.name HAVING revenue >= 0;
