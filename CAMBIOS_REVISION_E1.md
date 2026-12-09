# Respuesta a la revisión de la Entrega 1

Cada observación del profesor, el cambio que hicimos y cómo se comprueba.
Las pruebas citadas están en `pruebas/pruebas_restricciones.sql` (todas deben salir "✅ rechazada").

| # | Observación | Cambio | Dónde | Cómo se comprueba |
| --- | --- | --- | --- | --- |
| 1 | Sin transaccionalidad: no hay Pedido ni Detalle_Pedido; el "domicilio" no existe | Nuevas tablas `pedidos` y `detalle_pedido`, ligadas a usuario, sede y zona. El precio, el descuento y el costo de envío se **copian** al pedir (precio histórico). El total se calcula en la vista `vista_pedidos` (no se guarda: sería un dato derivado) | `schema.sql` §3 | Pruebas 2, 3, 4 y 16; sección 6 del notebook (pedido en una transacción y rollback) |
| 1a | El pedido debe salir de una sede que cubra la zona | FK compuesta `pedidos (id_sede, id_zona) → sede_zonas` | `schema.sql` §3 | Prueba 2 |
| 1b | El plato pedido debe ofrecerse en esa sede | FK compuesta `detalle_pedido (id_sede, id_plato) → oferta_platos` + trigger que exige `disponible` | `schema.sql` §3 | Pruebas 3 y 4 |
| 2 | Promoción no se relaciona con Sede ("2×1 los martes, válido solo en la sede Cable" no se podía representar) | Nueva tabla `promocion_sedes` y columna `dia_semana` en `promociones`. El trigger del detalle valida vigencia, día y sede | `schema.sql` §2 y §3 | Pruebas 5, 6 y 7 |
| 3a | Imagen con dos dueños: la foto de un plato de A podía quedar en un menú de B | `imagenes.id_restaurante` con dos FK compuestas (`→ documentos` y `→ platos`) + CHECK que lo exige cuando hay plato | `schema.sql` §4 | Pruebas 8 y 9 |
| 3b | Sede y Zona llegaban a Ciudad por caminos distintos | `sede_zonas.id_ciudad` con dos FK compuestas (`→ sedes` y `→ zonas_cobertura`) | `schema.sql` §1–2 | Prueba 1 |
| 4a | Consultas repetía `texto_pregunta` y `respuesta_esperada` en cada ejecución | Nueva tabla `preguntas` (texto + ground truth). `consultas` guarda solo la ejecución. Los embeddings de la pregunta también pasan a `preguntas`: dependen del texto, no de la ejecución | `schema.sql` §6 | Prueba 10 |
| 4b | Resultado apuntaba al documento completo y no al fragmento | `resultados.id_chunk → embeddings_texto`. FK compuesta con `estrategia_chunking`: una consulta no puede registrar fragmentos de otra estrategia | `schema.sql` §6 | Pruebas 11 y 12 |
| 4c | Línea Consulta–Resultado detrás de Embeddings_Texto | ERD rehecho en tres diagramas sin cruces sobre las tablas | `diagramas/` | Ver PNG |
| 5 | Modelo en inglés sobre corpus en español | Base multilingüe: `paraphrase-multilingual-MiniLM-L12-v2` (384) y `clip-ViT-B-32-multilingual-v1` (512, alineado con CLIP imagen). El esquema no cambió de dimensiones | Notebook §1 | — |
| 6 | Falta fijar LLM y temperatura | `consultas` guarda `modelo_llm`, `temperatura` y `k` (CHECK de rangos). Se usa Groq `openai/gpt-oss-20b` (reemplazo oficial de `llama-3.1-8b-instant`, retirado por Groq en agosto de 2026), temperatura 0, k = 5; juez de RAGAS `openai/gpt-oss-120b` | `schema.sql` §6, notebook §0 | Prueba 13 |
| 7 | 10 preguntas es poco | El experimento usa las **20** preguntas con ground truth (incluye las 10 que pide el enunciado) | `datos/preguntas.csv` | Notebook §8 |

## Lo que no cambió (y por qué)

- **Pagos y repartidores** siguen fuera del alcance: el pedido ya da la transaccionalidad que justifica la base, y el estado del pedido (`creado → confirmado → en_camino → entregado / cancelado`) cubre el ciclo sin modelar la logística.
- Se conservan las FK compuestas con `id_restaurante` que el profesor destacó; el mismo patrón se reutilizó en los puntos 1b, 2, 3a, 3b y 4b.
