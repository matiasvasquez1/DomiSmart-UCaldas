# DomiSmart

Asistente inteligente para la consulta y recomendación de domicilios de comida.
Proyecto final de **Bases de Datos Relacionales** (Universidad de Caldas): sistema híbrido
relacional-vectorial para RAG con PostgreSQL + pgvector (Supabase) y Python (Google Colab).

Integrantes: Matías Vásquez · Samuel Saldarriaga · Manuel Estrada

## Qué hace

Responde preguntas como *"¿qué hay vegetariano y picante con entrega en La Enea?"* combinando:

- **SQL** para lo exacto: precio, zona de cobertura, disponibilidad, vigencia de promociones.
- **Búsqueda vectorial** para el significado: fragmentos de menús (MiniLM multilingüe, 384) y fotos de platos (CLIP, 512).
- **RAG**: un LLM gratuito (Groq) redacta la respuesta usando solo lo recuperado.
- **Transacciones**: pedidos con precio histórico, validados por la base.
- **Evaluación** con RAGAS y comparación de 3 estrategias de chunking.

## Estructura

```
├── schema.sql                     Esquema v2: 28 tablas, triggers, vista, índices HNSW, RLS
├── consultas.sql                  Consultas de demostración (SQL, vectoriales, híbridas, analíticas)
├── datos/
│   ├── generar_semilla.py         Genera los datos de prueba (todos ficticios)
│   ├── semilla.sql                8 restaurantes, 13 sedes, 48 platos, 27 documentos, 15 pedidos, 20 preguntas
│   ├── imagenes.csv               25 fotos de platos (plato, etiquetas, clase Food-101)
│   ├── preguntas.csv              20 preguntas con respuesta correcta (ground truth)
│   └── documentos/                Los 27 documentos en texto plano
├── pruebas/
│   └── pruebas_restricciones.sql  16 pruebas de integridad (deben salir todas ✅)
├── notebooks/
│   └── DomiSmart_Entrega2.ipynb   Pipeline completo: ingesta, consultas, pedidos, RAG, experimento, RAGAS
├── diagramas/                     ERD en 3 partes (PNG en alta resolución + fuente Mermaid .mmd)
│   ├── erd_a_catalogo             Catálogo, cobertura y promociones
│   ├── erd_b_pedidos              Transacciones
│   └── erd_c_rag                  Núcleo RAG y tablas vectoriales
└── docs/
    └── CAMBIOS_REVISION_E1.md     Respuesta punto por punto a la revisión de la Entrega 1
```

## Cómo ejecutarlo

1. Proyecto de Supabase (gratis) → **Connect** → copiar la cadena del **Session pooler** (no la *Direct connection*: usa IPv6 y Colab no la soporta).
2. Abrir el notebook en Colab:
   `https://colab.research.google.com/github/matiasvasquez1/DomiSmart-UCaldas/blob/main/notebooks/DomiSmart_Entrega2.ipynb`
3. **Secrets** de Colab: `DATABASE_URL` y `GROQ_API_KEY` (gratis en console.groq.com).
4. *Entorno de ejecución → T4 GPU* y ejecutar las celdas en orden. La sección 0 crea el esquema y carga los datos (`RECREAR = True` solo la primera vez).

Sin el notebook: pegar `schema.sql`, luego `datos/semilla.sql` y luego `pruebas/pruebas_restricciones.sql` en el **SQL Editor** de Supabase.

## Decisiones principales

| Decisión | Por qué |
| --- | --- |
| Modelos multilingües | El corpus está en español |
| Pregunta codificada dos veces (384 y 512) | Vectores de modelos distintos no se comparan |
| Distancia coseno + HNSW `vector_cosine_ops` | La misma métrica en el índice y en la consulta |
| FK compuestas con `id_restaurante` / `id_ciudad` / `estrategia_chunking` | La base impide mezclar datos de restaurantes, ciudades o estrategias distintas |
| Precio, descuento y envío copiados en el pedido | Precio histórico: el pedido no cambia si el menú cambia |
| Total del pedido en una vista | Es derivado; guardarlo rompería la 3FN |
| Temperatura 0, k = 5, 20 preguntas × 3 estrategias | Experimento reproducible y comparable |

## Datos

Todos los restaurantes, precios, personas y pedidos son **ficticios**, creados por el grupo.
Las fotos de platos vienen del dataset académico Food-101 (Bossard, Guillaumin y Van Gool, 2014)
o de fotos propias del grupo; su origen y licencia quedan registrados en la tabla `imagenes`.
