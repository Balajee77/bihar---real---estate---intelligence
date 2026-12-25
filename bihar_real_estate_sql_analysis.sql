USE bihar_real_estate;

SELECT
    d.district_name,
    COUNT(p.property_id) AS total_properties,
    ROUND(AVG(p.price), 2) AS average_price
FROM districts d
LEFT JOIN properties p
ON d.district_id = p.district_id
GROUP BY d.district_name
ORDER BY average_price DESC;

-- 1. Property type wise count
SELECT
    property_type,
    COUNT(*) AS total_properties
FROM properties
GROUP BY property_type
ORDER BY total_properties DESC;


-- 2. Property price per square foot
SELECT
    property_id,
    property_type,
    location,
    price,
    area_sqft,
    ROUND(price / NULLIF(area_sqft, 0), 2) AS price_per_sqft
FROM properties
ORDER BY price_per_sqft DESC;


-- 3. Top 5 expensive properties
SELECT
    property_id,
    property_type,
    location,
    price,
    area_sqft
FROM properties
ORDER BY price DESC
LIMIT 5;