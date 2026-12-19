-- All assigned accounts remain in the denominator, even after a failed delivery.
-- Offsets are whole UTC days relative to assignment, including day zero.
CREATE VIEW outcomes AS
WITH first_paid AS (
  SELECT a.id, min(f.day) AS returned
  FROM assignment a LEFT JOIN fills f
    ON a.id = f.id AND f.day BETWEEN 0 AND 13 AND f.net_fee > 0
  GROUP BY a.id
)
SELECT a.id, a.band, a.arm, a.reached, p.returned,
       (p.returned IS NOT NULL) AS paid,
       max(CASE WHEN f.day = p.returned + 7 AND f.net_fee > 0 THEN 1 ELSE 0 END) AS d7,
       max(CASE WHEN f.day = p.returned + 30 AND f.net_fee > 0 THEN 1 ELSE 0 END) AS d30,
       sum(CASE WHEN f.day BETWEEN 0 AND 29 THEN f.net_fee ELSE 0 END) AS fees,
       a.send_cost AS delivery_cost,
       CASE WHEN a.arm = 'Reward' AND p.returned IS NOT NULL THEN 1 ELSE 0 END AS awards
FROM assignment a JOIN first_paid p ON a.id = p.id
LEFT JOIN fills f ON f.id = a.id
GROUP BY a.id, a.band, a.arm, a.reached, a.send_cost, p.returned;
