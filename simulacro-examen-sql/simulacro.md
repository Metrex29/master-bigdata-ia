# Apuntes Examen SQL - Grupo Cierzo (Completos)

---

## Bloque 0: Consultas Básicas y Subconsultas

### Pregunta 1: Consultas básicas con múltiples JOIN
**Objetivo:** Mostrar facturas emitidas en el T3 de 2026 a clientes de fuera de España cuyo importe sea de al menos 80.000 €.

```sql
SELECT 
    f.factura_id, 
    f.fecha_emision, 
    c.razon_social, 
    c.pais, 
    u.nombre AS unidad, 
    cta.nombre AS cuenta, 
    f.importe
FROM facturas f
INNER JOIN clientes c ON f.cliente_id = c.cliente_id
INNER JOIN unidades u ON f.unidad_id = u.unidad_id
INNER JOIN cuentas cta ON f.cuenta_id = cta.cuenta_id
WHERE f.fecha_emision BETWEEN '2026-07-01' AND '2026-09-30'
  AND c.pais <> 'ES' 
  AND f.importe >= 80000
ORDER BY f.importe DESC;
```

### Pregunta 2: Subconsulta Escalar
**Objetivo:** Lista las facturas cuyo importe supera el doble del importe medio de todas las facturas.

```sql
SELECT f.factura_id, c.razon_social, f.fecha_emision, f.importe
FROM facturas f
INNER JOIN clientes c ON f.cliente_id = c.cliente_id
WHERE f.importe > (
    -- Subconsulta escalar: calcula el doble de la media global
    SELECT AVG(importe) * 2 FROM facturas
)
ORDER BY f.importe DESC;
```

### Pregunta 3: Subconsultas Anidadas (Sin JOIN)
**Objetivo:** Obtener cobros por método de cobro en facturas de clientes cuyo gestor tiene el puesto 'Comercial', sin usar JOIN.

```sql
SELECT metodo, COUNT(cobro_id) AS cobros, SUM(importe) AS importe_cobrado
FROM cobros
WHERE factura_id IN (
    SELECT factura_id FROM facturas WHERE cliente_id IN (
        SELECT cliente_id FROM clientes WHERE gestor_id IN (
            SELECT empleado_id FROM empleados WHERE puesto = 'Comercial'
        )
    )
)
GROUP BY metodo
ORDER BY importe_cobrado DESC;
```

---

## Bloque 1: CTEs (Common Table Expressions)

### Pregunta 4: CTE Simple (Facturas con cobro parcial)
```sql
WITH importe_cobrado AS (
    SELECT factura_id, SUM(importe) AS cobrado
    FROM cobros
    GROUP BY factura_id
)
SELECT f.factura_id, c.razon_social, f.importe, cte.cobrado, (f.importe - cte.cobrado) AS pendiente
FROM facturas f
INNER JOIN clientes c ON f.cliente_id = c.cliente_id
INNER JOIN importe_cobrado cte ON f.factura_id = cte.factura_id
WHERE (f.importe - cte.cobrado) > 0
ORDER BY pendiente DESC, f.factura_id;
```

### Pregunta 5: CTEs Encadenadas (Facturación T3)
```sql
WITH facturas_t3 AS (
    SELECT factura_id, cliente_id, importe
    FROM facturas
    WHERE fecha_emision BETWEEN '2026-07-01' AND '2026-09-30'
),
enriquecidas AS (
    SELECT f.factura_id, c.pais, c.segmento, f.importe
    FROM facturas_t3 f
    INNER JOIN clientes c ON c.cliente_id = f.cliente_id
),
por_segmento AS (
    SELECT pais, segmento, COUNT(factura_id) AS facturas, SUM(importe) AS importe
    FROM enriquecidas
    GROUP BY pais, segmento
)
SELECT s.pais, s.segmento, s.facturas, s.importe
FROM por_segmento s 
WHERE s.importe >= 200000 
ORDER BY s.importe DESC;
```

### Pregunta 6: CTE Recursiva (Jerarquías)
```sql
WITH Jerarquia AS (
    SELECT unidad_id, nombre, tipo, 0 as nivel, CAST(nombre AS NVARCHAR(MAX)) AS ruta
    FROM unidades
    WHERE unidad_padre_id IS NULL
    UNION ALL
    SELECT u.unidad_id, u.nombre, u.tipo, j.nivel + 1, CAST(j.ruta + ' > ' + u.nombre AS NVARCHAR(MAX))
    FROM unidades u
    INNER JOIN Jerarquia j ON u.unidad_padre_id = j.unidad_id
)
SELECT unidad_id, nombre, tipo, nivel, ruta 
FROM Jerarquia
ORDER BY ruta;
```

---

## Bloque 2: Vistas

### Pregunta 7: Vista con UNION ALL (Cuenta de resultados)
```sql
CREATE OR ALTER VIEW dbo.vw_cuenta_resultados AS
    SELECT p.ejercicio, p.trimestre, c.tipo, c.nombre AS cuenta, f.importe
    FROM facturas f
    INNER JOIN cuentas c ON c.cuenta_id = f.cuenta_id
    INNER JOIN periodos p ON f.fecha_emision BETWEEN p.fecha_inicio AND p.fecha_fin
    UNION ALL
    SELECT p.ejercicio, p.trimestre, c.tipo, c.nombre AS cuenta, g.importe
    FROM gastos g
    INNER JOIN cuentas c ON c.cuenta_id = g.cuenta_id
    INNER JOIN periodos p ON g.fecha BETWEEN p.fecha_inicio AND p.fecha_fin;
```

### Pregunta 9: Vista Compleja (CTEs + LEFT JOIN)
```sql
CREATE OR ALTER VIEW dbo.vw_riesgo_cliente AS
WITH importe_cobrado AS (
    SELECT factura_id, SUM(importe) AS cobrado FROM cobros GROUP BY factura_id
),
saldo_pendiente AS (
    SELECT f.cliente_id, f.factura_id, f.fecha_vencimiento, (f.importe - COALESCE(ic.cobrado, 0)) AS pendiente
    FROM facturas f
    LEFT JOIN importe_cobrado ic ON f.factura_id = ic.factura_id
)
SELECT     
    c.cliente_id, c.razon_social, c.rating, c.limite_credito,
    COALESCE(SUM(s.pendiente), 0) AS exposicion,
    COALESCE(SUM(CASE WHEN s.fecha_vencimiento < '2026-09-30' THEN s.pendiente ELSE 0 END), 0) AS saldo_vencido
FROM clientes c
LEFT JOIN saldo_pendiente s ON c.cliente_id = s.cliente_id
GROUP BY c.cliente_id, c.razon_social, c.rating, c.limite_credito;
```

---

## Bloque 3: SELECT INTO y Tablas Temporales

### Preguntas 10: SELECT INTO (Copias físicas)
```sql
DROP TABLE IF EXISTS dbo.facturas_2026_t3;
SELECT factura_id, cliente_id, fecha_emision, fecha_vencimiento, importe
INTO dbo.facturas_2026_t3
FROM facturas
WHERE fecha_emision BETWEEN '2026-07-01' AND '2026-09-30';
```

### Pregunta 12: Tablas Temporales
```sql
DROP TABLE IF EXISTS #cobros_t3;
SELECT c.cobro_id, cli.razon_social, c.fecha_cobro, c.importe, c.metodo
INTO #cobros_t3
FROM cobros c
INNER JOIN facturas f ON c.factura_id = f.factura_id
INNER JOIN clientes cli ON f.cliente_id = cli.cliente_id
WHERE c.fecha_cobro BETWEEN '2026-07-01' AND '2026-09-30';

SELECT TOP 3 razon_social, SUM(importe) AS importe_cobrado
FROM #cobros_t3
GROUP BY razon_social
ORDER BY importe_cobrado DESC;
```

---

## Bloque 4: Teoría
**P14 (Jerarquías):** Se elige **CTE Recursiva** porque itera automáticamente sin importar la profundidad. Subconsultas requieren un código fijo por cada nivel añadido.
**P15 (Foto estática persistente):** Se elige **`SELECT ... INTO`** porque crea tabla permanente y estática. La vista cambia en tiempo real, la temporal (`#`) desaparece al cerrar la sesión.
