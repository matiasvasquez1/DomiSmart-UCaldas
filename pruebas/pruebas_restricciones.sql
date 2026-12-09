-- =====================================================================
-- DomiSmart — Pruebas de integridad (ejecutar DESPUÉS de schema.sql y semilla.sql)
-- Cada prueba intenta un dato inválido; la base debe RECHAZARLO.
-- Nada queda guardado: cada intento se deshace.
-- Resultado esperado: todas las filas con "✅ rechazada".
-- =====================================================================

CREATE OR REPLACE FUNCTION pg_temp.prueba(nombre TEXT, sentencia TEXT)
RETURNS TABLE (prueba TEXT, resultado TEXT) LANGUAGE plpgsql AS $$
BEGIN
    prueba := nombre;
    BEGIN
        EXECUTE sentencia;
        RAISE EXCEPTION 'NO_RECHAZADA';
    EXCEPTION WHEN others THEN
        IF SQLERRM = 'NO_RECHAZADA' THEN
            resultado := '❌ NO fue rechazada';
        ELSE
            resultado := '✅ rechazada: ' || left(SQLERRM, 90);
        END IF;
    END;
    RETURN NEXT;
END $$;

-- Atajos para escribir las pruebas
CREATE OR REPLACE FUNCTION pg_temp.sede(r TEXT, s TEXT) RETURNS INT LANGUAGE sql AS
$$ SELECT id_sede FROM sedes JOIN restaurantes USING (id_restaurante) WHERE restaurantes.nombre = r AND sedes.nombre = s $$;
CREATE OR REPLACE FUNCTION pg_temp.plato(p TEXT) RETURNS INT LANGUAGE sql AS
$$ SELECT id_plato FROM platos WHERE nombre = p $$;
CREATE OR REPLACE FUNCTION pg_temp.zona(c TEXT, z TEXT) RETURNS INT LANGUAGE sql AS
$$ SELECT id_zona FROM zonas_cobertura JOIN ciudades USING (id_ciudad) WHERE ciudades.nombre = c AND zonas_cobertura.nombre = z $$;
CREATE OR REPLACE FUNCTION pg_temp.promo(t TEXT) RETURNS INT LANGUAGE sql AS
$$ SELECT id_promocion FROM promociones WHERE titulo = t $$;

SELECT * FROM pg_temp.prueba('1. Sede de Manizales cubriendo una zona de Pereira',
  $q$ INSERT INTO sede_zonas VALUES (pg_temp.sede('Pollo Crocante del Ruiz','Sede Centro'),
      pg_temp.zona('Pereira','Cuba'), (SELECT id_ciudad FROM ciudades WHERE nombre='Manizales'), 5000, 30) $q$)
UNION ALL SELECT * FROM pg_temp.prueba('2. Pedido a una zona que la sede no cubre',
  $q$ INSERT INTO pedidos (id_usuario, id_sede, id_zona, direccion_entrega)
      VALUES (1, pg_temp.sede('Wok Bambú','Sede Cable'), pg_temp.zona('Manizales','Chipre'), 'Cl. 1') $q$)
UNION ALL SELECT * FROM pg_temp.prueba('3. Pedir en Burger Volcán una pizza de otro restaurante',
  $q$ INSERT INTO detalle_pedido (id_pedido, id_plato, id_sede, cantidad)
      VALUES (1, pg_temp.plato('Pizza Margarita'), pg_temp.sede('Burger Volcán','Sede Cable'), 1) $q$)
UNION ALL SELECT * FROM pg_temp.prueba('4. Pedir un plato agotado en la sede',
  $q$ WITH p AS (INSERT INTO pedidos (id_usuario, id_sede, id_zona, direccion_entrega)
        VALUES (1, pg_temp.sede('Burger Volcán','Sede Centro'), pg_temp.zona('Manizales','Centro'), 'Cl. 2') RETURNING id_pedido, id_sede)
      INSERT INTO detalle_pedido (id_pedido, id_plato, id_sede, cantidad)
      SELECT id_pedido, pg_temp.plato('Malteada de Arequipe'), id_sede, 1 FROM p $q$)
UNION ALL SELECT * FROM pg_temp.prueba('5. Usar el 2×1 de los martes un miércoles',
  $q$ WITH p AS (INSERT INTO pedidos (id_usuario, id_sede, id_zona, fecha, direccion_entrega)
        VALUES (1, pg_temp.sede('Burger Volcán','Sede Cable'), pg_temp.zona('Manizales','Cable'), '2026-12-02 19:00-05', 'Cl. 3') RETURNING id_pedido, id_sede)
      INSERT INTO detalle_pedido (id_pedido, id_plato, id_sede, cantidad, id_promocion)
      SELECT id_pedido, pg_temp.plato('Hamburguesa Clásica'), id_sede, 1, pg_temp.promo('2×1 en hamburguesas los martes') FROM p $q$)
UNION ALL SELECT * FROM pg_temp.prueba('6. Usar el 2×1 (solo Sede Cable) en la Sede Centro',
  $q$ WITH p AS (INSERT INTO pedidos (id_usuario, id_sede, id_zona, fecha, direccion_entrega)
        VALUES (1, pg_temp.sede('Burger Volcán','Sede Centro'), pg_temp.zona('Manizales','Centro'), '2026-12-01 19:00-05', 'Cl. 4') RETURNING id_pedido, id_sede)
      INSERT INTO detalle_pedido (id_pedido, id_plato, id_sede, cantidad, id_promocion)
      SELECT id_pedido, pg_temp.plato('Hamburguesa Clásica'), id_sede, 1, pg_temp.promo('2×1 en hamburguesas los martes') FROM p $q$)
UNION ALL SELECT * FROM pg_temp.prueba('7. Aplicar el 2×1 de hamburguesas a las papas',
  $q$ WITH p AS (INSERT INTO pedidos (id_usuario, id_sede, id_zona, fecha, direccion_entrega)
        VALUES (1, pg_temp.sede('Burger Volcán','Sede Cable'), pg_temp.zona('Manizales','Cable'), '2026-12-08 19:00-05', 'Cl. 5') RETURNING id_pedido, id_sede)
      INSERT INTO detalle_pedido (id_pedido, id_plato, id_sede, cantidad, id_promocion)
      SELECT id_pedido, pg_temp.plato('Papas Volcán'), id_sede, 1, pg_temp.promo('2×1 en hamburguesas los martes') FROM p $q$)
UNION ALL SELECT * FROM pg_temp.prueba('8. Foto de un plato de Burger Volcán en el menú de Wok Bambú',
  $q$ INSERT INTO imagenes (id_doc, id_plato, id_restaurante, ruta_archivo, descripcion, autor_fuente, licencia)
      VALUES ((SELECT id_doc FROM documentos WHERE titulo = 'Menú de Wok Bambú'),
              pg_temp.plato('Hamburguesa Clásica'), (SELECT id_restaurante FROM restaurantes WHERE nombre='Burger Volcán'),
              'x.jpg', 'x', 'x', 'x') $q$)
UNION ALL SELECT * FROM pg_temp.prueba('9. Foto con plato pero sin restaurante (esquivar la FK)',
  $q$ INSERT INTO imagenes (id_doc, id_plato, ruta_archivo, descripcion, autor_fuente, licencia)
      VALUES (1, pg_temp.plato('Hamburguesa Clásica'), 'y.jpg', 'y', 'y', 'y') $q$)
UNION ALL SELECT * FROM pg_temp.prueba('10. Pregunta del conjunto de prueba sin respuesta esperada',
  $q$ INSERT INTO preguntas (texto, es_conjunto_prueba) VALUES ('¿Pregunta sin ground truth?', TRUE) $q$)
UNION ALL SELECT * FROM pg_temp.prueba('11. Consulta "semantic" que registra un chunk de "fixed-size"',
  $q$ WITH e AS (INSERT INTO embeddings_texto (id_doc, chunk_id, estrategia_chunking, chunk_texto, vector_embedding, modelo)
        VALUES (1, 999, 'fixed-size', 'x', array_fill(0.1, ARRAY[384])::vector, 'm') RETURNING id_embedding),
      c AS (INSERT INTO consultas (id_usuario, id_pregunta, estrategia_chunking, modelo_llm, temperatura)
        VALUES (1, 1, 'semantic', 'llm', 0) RETURNING id_consulta)
      INSERT INTO resultados (id_consulta, estrategia_chunking, id_chunk, posicion, score_similitud)
      SELECT c.id_consulta, 'semantic', e.id_embedding, 1, 0.9 FROM c, e $q$)
UNION ALL SELECT * FROM pg_temp.prueba('12. Resultado sin fragmento ni imagen',
  $q$ WITH c AS (INSERT INTO consultas (id_usuario, id_pregunta, estrategia_chunking, modelo_llm, temperatura)
        VALUES (1, 1, 'semantic', 'llm', 0) RETURNING id_consulta)
      INSERT INTO resultados (id_consulta, estrategia_chunking, posicion, score_similitud)
      SELECT id_consulta, 'semantic', 1, 0.9 FROM c $q$)
UNION ALL SELECT * FROM pg_temp.prueba('13. Temperatura del LLM fuera de rango (3.5)',
  $q$ INSERT INTO consultas (id_usuario, id_pregunta, estrategia_chunking, modelo_llm, temperatura)
      VALUES (1, 1, 'semantic', 'llm', 3.5) $q$)
UNION ALL SELECT * FROM pg_temp.prueba('14. Vector de 512 dimensiones en una columna de 384',
  $q$ INSERT INTO embeddings_texto (id_doc, chunk_id, estrategia_chunking, chunk_texto, vector_embedding, modelo)
      VALUES (1, 998, 'semantic', 'x', array_fill(0.1, ARRAY[512])::vector, 'm') $q$)
UNION ALL SELECT * FROM pg_temp.prueba('15. Métrica RAGAS mayor que 1',
  $q$ WITH c AS (INSERT INTO consultas (id_usuario, id_pregunta, estrategia_chunking, modelo_llm, temperatura)
        VALUES (1, 1, 'semantic', 'llm', 0) RETURNING id_consulta)
      INSERT INTO evaluaciones (id_consulta, faithfulness, modelo_eval) SELECT id_consulta, 1.4, 'x' FROM c $q$);

-- Prueba positiva: el precio del pedido es HISTÓRICO.
-- Se sube el precio de la Hamburguesa Clásica y el pedido 1 conserva el precio de cuando se pidió.
BEGIN;
UPDATE oferta_platos SET precio = 30000
WHERE id_plato = pg_temp.plato('Hamburguesa Clásica') AND id_sede = pg_temp.sede('Burger Volcán', 'Sede Cable');
SELECT '16. Precio histórico' AS prueba,
       CASE WHEN d.precio_unitario = 22900 AND o.precio = 30000
            THEN '✅ el pedido conserva $22.900 aunque la oferta ahora cuesta $30.000'
            ELSE '❌ el precio del pedido cambió' END AS resultado
FROM detalle_pedido d
JOIN oferta_platos o ON o.id_sede = d.id_sede AND o.id_plato = d.id_plato
WHERE d.id_pedido = 1 AND d.id_plato = pg_temp.plato('Hamburguesa Clásica');
ROLLBACK;
