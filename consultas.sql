-- =====================================================================
-- DomiSmart — Consultas de demostración para el SQL Editor de Supabase
-- Requieren schema.sql + datos/semilla.sql. Las consultas vectoriales e híbridas
-- necesitan los embeddings, que se cargan con notebooks/DomiSmart_Entrega2.ipynb.
-- =====================================================================

-- 1. SQL clásica: platos vegetarianos de menos de $25.000 con domicilio a la zona Milán
SELECT r.nombre AS restaurante, s.nombre AS sede, p.nombre AS plato, o.precio,
       sz.costo_envio, sz.tiempo_estimado AS minutos
FROM platos p
JOIN restaurantes r    ON r.id_restaurante = p.id_restaurante
JOIN oferta_platos o   ON o.id_plato = p.id_plato AND o.disponible
JOIN sedes s           ON s.id_sede = o.id_sede
JOIN sede_zonas sz     ON sz.id_sede = s.id_sede
JOIN zonas_cobertura z ON z.id_zona = sz.id_zona
WHERE p.es_vegetariano AND o.precio < 25000 AND z.nombre = 'Milán'
ORDER BY o.precio;

-- 2. SQL clásica: imágenes con la etiqueta 'postre'
SELECT i.ruta_archivo, p.nombre AS plato, r.nombre AS restaurante
FROM imagenes i
JOIN imagen_etiquetas ie USING (id_img) JOIN etiquetas e USING (id_etiqueta)
JOIN platos p ON p.id_plato = i.id_plato JOIN restaurantes r ON r.id_restaurante = i.id_restaurante
WHERE e.nombre = 'postre';

-- 3. Promociones vigentes en una fecha y sedes donde valen (tabla nueva promocion_sedes)
SELECT r.nombre AS restaurante, pr.titulo, string_agg(DISTINCT s.nombre, ', ') AS sedes
FROM promociones pr JOIN restaurantes r USING (id_restaurante)
JOIN promocion_sedes ps USING (id_promocion) JOIN sedes s ON s.id_sede = ps.id_sede
WHERE DATE '2026-12-08' BETWEEN pr.fecha_inicio AND pr.fecha_fin
  AND (pr.dia_semana IS NULL OR pr.dia_semana = EXTRACT(ISODOW FROM DATE '2026-12-08'))
GROUP BY r.nombre, pr.titulo;

-- 4. Transacciones: detalle de un pedido con precio histórico y descuento
SELECT d.id_pedido, p.nombre AS plato, d.cantidad, d.precio_unitario, d.descuento_unitario,
       pr.titulo AS promocion, d.cantidad * (d.precio_unitario - d.descuento_unitario) AS subtotal
FROM detalle_pedido d JOIN platos p USING (id_plato)
LEFT JOIN promociones pr ON pr.id_promocion = d.id_promocion
WHERE d.id_pedido = 1;

-- 5. SQL analítica: ventas y ticket promedio por restaurante (sin pedidos cancelados)
SELECT restaurante, count(*) AS pedidos, sum(total) AS ventas, round(avg(total)) AS ticket_promedio
FROM vista_pedidos WHERE estado <> 'cancelado'
GROUP BY restaurante ORDER BY ventas DESC;

-- 6. SQL analítica: platos más pedidos y descuento entregado por promociones
SELECT p.nombre AS plato, sum(d.cantidad) AS unidades, sum(d.cantidad * d.descuento_unitario) AS descuento_total
FROM detalle_pedido d JOIN platos p USING (id_plato) JOIN pedidos pe USING (id_pedido)
WHERE pe.estado <> 'cancelado'
GROUP BY p.nombre ORDER BY unidades DESC LIMIT 8;

-- 7. Vectorial texto→texto: 5 fragmentos más parecidos a una pregunta ya codificada
SELECT d.titulo, round((1 - (e.vector_embedding <=> q.vector_embedding))::numeric, 3) AS similitud,
       left(e.chunk_texto, 150) AS fragmento
FROM query_embeddings q, embeddings_texto e JOIN documentos d USING (id_doc)
WHERE q.id_pregunta = (SELECT id_pregunta FROM preguntas
                       WHERE texto = '¿El Pad Thai de Wok Bambú es apto para alguien alérgico al maní?')
  AND e.estrategia_chunking = 'sentence-aware'
ORDER BY e.vector_embedding <=> q.vector_embedding LIMIT 5;

-- 8. Híbrida (similitud + filtros SQL): fragmentos de MENÚS parecidos a una pregunta,
--    solo de restaurantes con domicilio a Cable y envío de máximo $4.000
SELECT r.nombre AS restaurante, round((1 - (e.vector_embedding <=> q.vector_embedding))::numeric, 3) AS similitud,
       left(e.chunk_texto, 150) AS fragmento
FROM query_embeddings q, embeddings_texto e
JOIN documentos d ON d.id_doc = e.id_doc
JOIN restaurantes r ON r.id_restaurante = d.id_restaurante
WHERE q.id_pregunta = (SELECT id_pregunta FROM preguntas WHERE texto = 'Quiero algo vegetariano y picante con entrega en La Enea, ¿qué me recomiendan?')
  AND e.estrategia_chunking = 'sentence-aware' AND d.tipo_documento = 'menu'
  AND EXISTS (SELECT 1 FROM sedes s JOIN sede_zonas sz USING (id_sede) JOIN zonas_cobertura z USING (id_zona)
              WHERE s.id_restaurante = r.id_restaurante AND z.nombre = 'La Enea' AND sz.costo_envio <= 4000)
ORDER BY e.vector_embedding <=> q.vector_embedding LIMIT 5;

-- 9. Resultados del experimento de chunking (después de la sección 9 del notebook)
SELECT c.estrategia_chunking AS estrategia, count(*) AS consultas,
       round(avg(e.faithfulness)::numeric, 3) AS faithfulness,
       round(avg(e.answer_relevancy)::numeric, 3) AS answer_relevancy,
       round(avg(e.context_recall)::numeric, 3) AS context_recall
FROM consultas c JOIN evaluaciones e USING (id_consulta)
GROUP BY 1 ORDER BY context_recall DESC NULLS LAST;
