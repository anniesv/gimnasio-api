-- 1. Miembros con el nombre de su plan (JOIN)
SELECT m.id_miembro, m.nombre, m.apellido, p.nombre AS plan, p.precio
FROM miembros m
JOIN planes p ON p.id_plan = m.id_plan
ORDER BY m.id_miembro;

-- 2. Ingresos totales por mes (GROUP BY + SUM)
SELECT to_char(fecha_pago, 'YYYY-MM') AS mes, SUM(monto) AS ingresos
FROM pagos
GROUP BY mes
ORDER BY mes;

-- 3. Ingresos por plan (JOIN + GROUP BY)
SELECT pl.nombre AS plan, COUNT(*) AS num_pagos, SUM(pg.monto) AS total
FROM pagos pg
JOIN planes pl ON pl.id_plan = pg.id_plan
GROUP BY pl.nombre
ORDER BY total DESC;

-- 4. Clases con inscritos y cupos disponibles (LEFT JOIN)
SELECT c.nombre, c.cupo_maximo,
       COUNT(i.id_inscripcion) AS inscritos,
       c.cupo_maximo - COUNT(i.id_inscripcion) AS cupos_disponibles
FROM clases c
LEFT JOIN inscripciones i ON i.id_clase = c.id_clase
GROUP BY c.id_clase, c.nombre, c.cupo_maximo
ORDER BY c.nombre;

-- 5. Miembros sin ninguna inscripción a clases (LEFT JOIN + IS NULL)
SELECT m.id_miembro, m.nombre, m.apellido
FROM miembros m
LEFT JOIN inscripciones i ON i.id_miembro = m.id_miembro
WHERE i.id_inscripcion IS NULL;

-- 6. Clase más popular (ORDER BY + LIMIT)
SELECT c.nombre, COUNT(*) AS inscritos
FROM clases c
JOIN inscripciones i ON i.id_clase = c.id_clase
GROUP BY c.nombre
ORDER BY inscritos DESC
LIMIT 1;

-- 7. Miembros que han pagado más que el promedio (subconsulta + HAVING)
SELECT m.nombre, m.apellido, SUM(pg.monto) AS total_pagado
FROM miembros m
JOIN pagos pg ON pg.id_miembro = m.id_miembro
GROUP BY m.id_miembro, m.nombre, m.apellido
HAVING SUM(pg.monto) > (
    SELECT AVG(total) FROM (
        SELECT SUM(monto) AS total FROM pagos GROUP BY id_miembro
    ) t
);

-- 8. Miembros con membresía vencida (último pago + duración del plan < hoy)
SELECT m.nombre, m.apellido,
       MAX(pg.fecha_pago + pl.duracion_dias) AS fecha_vencimiento
FROM miembros m
JOIN pagos pg ON pg.id_miembro = m.id_miembro
JOIN planes pl ON pl.id_plan = pg.id_plan
GROUP BY m.id_miembro, m.nombre, m.apellido
HAVING MAX(pg.fecha_pago + pl.duracion_dias) < CURRENT_DATE;

-- 9. Clases llenas (HAVING compara contra el cupo)
SELECT c.nombre, c.cupo_maximo, COUNT(i.id_inscripcion) AS inscritos
FROM clases c
JOIN inscripciones i ON i.id_clase = c.id_clase
GROUP BY c.id_clase, c.nombre, c.cupo_maximo
HAVING COUNT(i.id_inscripcion) >= c.cupo_maximo;

-- 10. Horario de un miembro específico (3 tablas con JOIN)
SELECT m.nombre, c.nombre AS clase, c.dia_semana, c.hora_inicio, c.instructor
FROM miembros m
JOIN inscripciones i ON i.id_miembro = m.id_miembro
JOIN clases c ON c.id_clase = i.id_clase
WHERE m.id_miembro = 1
ORDER BY c.dia_semana, c.hora_inicio;
