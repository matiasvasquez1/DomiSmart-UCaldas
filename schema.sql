-- =====================================================================
-- DomiSmart — Esquema relacional + vectorial (PostgreSQL + pgvector)
-- Bases de Datos Relacionales · Proyecto final: Sistema híbrido RAG
--
-- Versión 2 (Entrega 2). Atiende la revisión de la Entrega 1:
--   (1) Transaccionalidad: pedidos y detalle_pedido con precio histórico,
--       ligados a usuario, sede y zona.
--   (2) promocion_sedes: una promoción puede valer solo en ciertas sedes.
--   (3) FK compuestas nuevas: imagen y documento del mismo restaurante;
--       sede y zona de la misma ciudad.
--   (4) preguntas como tabla propia (ground truth) y resultados al nivel
--       del fragmento (chunk), no del documento completo.
--   (5) Modelos multilingües por defecto; consultas guardan LLM y temperatura.
--
-- Probado sobre una base vacía con PostgreSQL 16 + pgvector 0.8.1.
-- Ejecutar: notebook DomiSmart_Entrega2.ipynb (sección 1) o SQL Editor de Supabase.
-- ⚠️ Borra y recrea todas las tablas: no ejecutar sobre datos que se quieran conservar.
-- =====================================================================

CREATE EXTENSION IF NOT EXISTS vector;

DROP VIEW  IF EXISTS vista_pedidos CASCADE;
DROP TABLE IF EXISTS query_embeddings_clip, query_embeddings, evaluaciones, resultados, consultas,
    preguntas, embeddings_imagen, embeddings_texto, imagen_etiquetas, etiquetas, imagenes, documentos,
    detalle_pedido, pedidos, promocion_sedes, promocion_platos, promociones, oferta_platos,
    plato_ingredientes, ingredientes, platos, categorias_plato, sede_zonas, sedes, restaurantes,
    zonas_cobertura, ciudades, usuarios CASCADE;
DROP FUNCTION IF EXISTS fn_pedido_costo_envio() CASCADE;
DROP FUNCTION IF EXISTS fn_detalle_pedido() CASCADE;

-- ---------------------------------------------------------------------
-- 1. USUARIOS Y UBICACIÓN
-- ---------------------------------------------------------------------

CREATE TABLE usuarios (
    id_usuario      INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre          VARCHAR(100) NOT NULL,
    email           VARCHAR(150) NOT NULL UNIQUE,
    rol             VARCHAR(20)  NOT NULL DEFAULT 'cliente'
                    CHECK (rol IN ('cliente', 'administrador')),
    fecha_registro  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    CHECK (email LIKE '%_@_%')
);

CREATE TABLE ciudades (
    id_ciudad     INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre        VARCHAR(80) NOT NULL,
    departamento  VARCHAR(80) NOT NULL,
    UNIQUE (nombre, departamento)
);

CREATE TABLE zonas_cobertura (
    id_zona    INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_ciudad  INT NOT NULL REFERENCES ciudades (id_ciudad) ON DELETE RESTRICT,
    nombre     VARCHAR(80) NOT NULL,                 -- barrio o sector
    UNIQUE (id_ciudad, nombre),
    UNIQUE (id_zona, id_ciudad)                      -- para la FK compuesta de sede_zonas
);

-- ---------------------------------------------------------------------
-- 2. DOMINIO: RESTAURANTES, SEDES Y PLATOS
-- ---------------------------------------------------------------------

CREATE TABLE restaurantes (
    id_restaurante  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre          VARCHAR(120) NOT NULL UNIQUE,
    tipo_cocina     VARCHAR(60)  NOT NULL,
    descripcion     TEXT,
    activo          BOOLEAN      NOT NULL DEFAULT TRUE
);

CREATE TABLE sedes (
    id_sede         INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_restaurante  INT NOT NULL REFERENCES restaurantes (id_restaurante) ON DELETE CASCADE,
    id_ciudad       INT NOT NULL REFERENCES ciudades (id_ciudad) ON DELETE RESTRICT,
    nombre          VARCHAR(100) NOT NULL,
    direccion       VARCHAR(200) NOT NULL,
    telefono        VARCHAR(20),
    hora_apertura   TIME NOT NULL,
    hora_cierre     TIME NOT NULL,
    activa          BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE (id_restaurante, nombre),
    UNIQUE (id_sede, id_restaurante),                -- FK compuestas: oferta y promoción
    UNIQUE (id_sede, id_ciudad),                     -- FK compuesta: sede_zonas
    CHECK (hora_apertura <> hora_cierre)
);

-- N:M Sede–Zona. NUEVO: id_ciudad con dos FK compuestas obliga a que la sede
-- y la zona estén en la MISMA ciudad (revisión E1, punto 3).
CREATE TABLE sede_zonas (
    id_sede          INT NOT NULL,
    id_zona          INT NOT NULL,
    id_ciudad        INT NOT NULL,
    costo_envio      NUMERIC(10,2) NOT NULL CHECK (costo_envio >= 0),
    tiempo_estimado  SMALLINT NOT NULL CHECK (tiempo_estimado BETWEEN 1 AND 240),  -- minutos
    PRIMARY KEY (id_sede, id_zona),
    FOREIGN KEY (id_sede, id_ciudad) REFERENCES sedes (id_sede, id_ciudad) ON DELETE CASCADE,
    FOREIGN KEY (id_zona, id_ciudad) REFERENCES zonas_cobertura (id_zona, id_ciudad) ON DELETE CASCADE
);

CREATE TABLE categorias_plato (
    id_categoria  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre        VARCHAR(60) NOT NULL UNIQUE,
    descripcion   TEXT
);

CREATE TABLE platos (
    id_plato        INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_restaurante  INT NOT NULL REFERENCES restaurantes (id_restaurante) ON DELETE CASCADE,
    id_categoria    INT NOT NULL REFERENCES categorias_plato (id_categoria) ON DELETE RESTRICT,
    nombre          VARCHAR(120) NOT NULL,
    descripcion     TEXT NOT NULL,
    es_vegetariano  BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (id_restaurante, nombre),
    UNIQUE (id_plato, id_restaurante)
);

CREATE TABLE ingredientes (
    id_ingrediente  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre          VARCHAR(80) NOT NULL UNIQUE,
    es_alergeno     BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE plato_ingredientes (
    id_plato        INT NOT NULL REFERENCES platos (id_plato) ON DELETE CASCADE,
    id_ingrediente  INT NOT NULL REFERENCES ingredientes (id_ingrediente) ON DELETE RESTRICT,
    es_opcional     BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (id_plato, id_ingrediente)
);

-- N:M Sede–Plato: precio y disponibilidad VIGENTES por sede.
CREATE TABLE oferta_platos (
    id_sede         INT NOT NULL,
    id_plato        INT NOT NULL,
    id_restaurante  INT NOT NULL,
    precio          NUMERIC(10,2) NOT NULL CHECK (precio > 0),   -- COP
    disponible      BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (id_sede, id_plato),
    FOREIGN KEY (id_sede, id_restaurante)  REFERENCES sedes  (id_sede, id_restaurante)  ON DELETE CASCADE,
    FOREIGN KEY (id_plato, id_restaurante) REFERENCES platos (id_plato, id_restaurante) ON DELETE CASCADE
);

CREATE TABLE promociones (
    id_promocion    INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_restaurante  INT NOT NULL REFERENCES restaurantes (id_restaurante) ON DELETE CASCADE,
    titulo          VARCHAR(120) NOT NULL,
    condiciones     TEXT NOT NULL,
    tipo_descuento  VARCHAR(15) NOT NULL CHECK (tipo_descuento IN ('porcentaje', 'valor_fijo')),
    valor_descuento NUMERIC(10,2) NOT NULL CHECK (valor_descuento > 0),
    fecha_inicio    DATE NOT NULL,
    fecha_fin       DATE NOT NULL,
    dia_semana      SMALLINT CHECK (dia_semana BETWEEN 1 AND 7),  -- 1 = lunes … 7 = domingo; NULL = todos
    CHECK (fecha_fin >= fecha_inicio),
    CHECK (tipo_descuento <> 'porcentaje' OR valor_descuento <= 100),
    UNIQUE (id_promocion, id_restaurante)
);

-- N:M Promoción–Plato (platos del mismo restaurante)
CREATE TABLE promocion_platos (
    id_promocion    INT NOT NULL,
    id_plato        INT NOT NULL,
    id_restaurante  INT NOT NULL,
    PRIMARY KEY (id_promocion, id_plato),
    FOREIGN KEY (id_promocion, id_restaurante) REFERENCES promociones (id_promocion, id_restaurante) ON DELETE CASCADE,
    FOREIGN KEY (id_plato, id_restaurante)     REFERENCES platos (id_plato, id_restaurante) ON DELETE CASCADE
);

-- NUEVO: N:M Promoción–Sede (revisión E1, punto 2). Permite representar
-- "2×1 los martes, válido solo en la sede Cable". Sedes del mismo restaurante.
CREATE TABLE promocion_sedes (
    id_promocion    INT NOT NULL,
    id_sede         INT NOT NULL,
    id_restaurante  INT NOT NULL,
    PRIMARY KEY (id_promocion, id_sede),
    FOREIGN KEY (id_promocion, id_restaurante) REFERENCES promociones (id_promocion, id_restaurante) ON DELETE CASCADE,
    FOREIGN KEY (id_sede, id_restaurante)      REFERENCES sedes (id_sede, id_restaurante) ON DELETE CASCADE
);

-- ---------------------------------------------------------------------
-- 3. TRANSACCIONES: PEDIDOS (revisión E1, punto 1)
-- ---------------------------------------------------------------------

-- Un pedido sale de UNA sede hacia UNA zona. La FK compuesta a sede_zonas
-- garantiza que esa sede cubra esa zona. costo_envio es histórico: se copia
-- al crear el pedido y no cambia si la sede cambia su tarifa después.
CREATE TABLE pedidos (
    id_pedido          INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_usuario         INT NOT NULL REFERENCES usuarios (id_usuario) ON DELETE RESTRICT,
    id_sede            INT NOT NULL,
    id_zona            INT NOT NULL,
    fecha              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    direccion_entrega  VARCHAR(200) NOT NULL,
    costo_envio        NUMERIC(10,2) NOT NULL CHECK (costo_envio >= 0),   -- histórico
    estado             VARCHAR(15) NOT NULL DEFAULT 'creado'
                       CHECK (estado IN ('creado', 'confirmado', 'en_camino', 'entregado', 'cancelado')),
    FOREIGN KEY (id_sede, id_zona) REFERENCES sede_zonas (id_sede, id_zona) ON DELETE RESTRICT,
    UNIQUE (id_pedido, id_sede)                      -- para la FK compuesta de detalle_pedido
);

-- Una línea por plato del pedido. precio_unitario y descuento_unitario son
-- HISTÓRICOS: se copian de la oferta vigente al momento de pedir.
-- FK compuestas: el plato debe estar ofertado en la sede del pedido, y la
-- promoción (si hay) debe cubrir ese plato.
CREATE TABLE detalle_pedido (
    id_pedido           INT NOT NULL,
    id_plato            INT NOT NULL,
    id_sede             INT NOT NULL,
    cantidad            SMALLINT NOT NULL CHECK (cantidad BETWEEN 1 AND 50),
    precio_unitario     NUMERIC(10,2) NOT NULL CHECK (precio_unitario > 0),
    id_promocion        INT,
    descuento_unitario  NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (descuento_unitario >= 0),
    PRIMARY KEY (id_pedido, id_plato),
    FOREIGN KEY (id_pedido, id_sede)        REFERENCES pedidos (id_pedido, id_sede) ON DELETE CASCADE,
    FOREIGN KEY (id_sede, id_plato)         REFERENCES oferta_platos (id_sede, id_plato) ON DELETE RESTRICT,
    FOREIGN KEY (id_promocion, id_plato)    REFERENCES promocion_platos (id_promocion, id_plato) ON DELETE RESTRICT,
    FOREIGN KEY (id_promocion, id_sede)     REFERENCES promocion_sedes (id_promocion, id_sede) ON DELETE RESTRICT,
    CHECK (descuento_unitario <= precio_unitario),
    CHECK (id_promocion IS NOT NULL OR descuento_unitario = 0)
);

-- Trigger 1: si el pedido no trae costo de envío, lo copia de sede_zonas.
CREATE FUNCTION fn_pedido_costo_envio() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.costo_envio IS NULL THEN
        SELECT costo_envio INTO NEW.costo_envio
        FROM sede_zonas WHERE id_sede = NEW.id_sede AND id_zona = NEW.id_zona;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'La sede % no tiene cobertura en la zona %', NEW.id_sede, NEW.id_zona;
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER trg_pedido_costo_envio BEFORE INSERT ON pedidos
    FOR EACH ROW EXECUTE FUNCTION fn_pedido_costo_envio();

-- Trigger 2: reglas que una FK no puede expresar.
--   · el plato debe estar disponible en la sede;
--   · si no se da precio, se copia el precio vigente (precio histórico);
--   · la promoción debe estar vigente en la fecha del pedido (y su día, si lo tiene);
--   · el descuento se calcula a partir de la promoción.
CREATE FUNCTION fn_detalle_pedido() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    v_precio NUMERIC(10,2); v_disp BOOLEAN; v_fecha DATE;
    v_tipo VARCHAR(15); v_valor NUMERIC(10,2); v_ini DATE; v_fin DATE; v_dia SMALLINT;
BEGIN
    SELECT precio, disponible INTO v_precio, v_disp
    FROM oferta_platos WHERE id_sede = NEW.id_sede AND id_plato = NEW.id_plato;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'El plato % no se ofrece en la sede %', NEW.id_plato, NEW.id_sede;
    END IF;
    IF NOT v_disp THEN
        RAISE EXCEPTION 'El plato % no está disponible en la sede %', NEW.id_plato, NEW.id_sede;
    END IF;
    IF NEW.precio_unitario IS NULL THEN
        NEW.precio_unitario := v_precio;
    END IF;

    IF NEW.id_promocion IS NOT NULL THEN
        -- Fecha local de Colombia: Supabase trabaja en UTC y un pedido de las 8 p. m.
        -- del martes ya es miércoles en UTC.
        SELECT (p.fecha AT TIME ZONE 'America/Bogota')::date INTO v_fecha
        FROM pedidos p WHERE p.id_pedido = NEW.id_pedido;
        SELECT tipo_descuento, valor_descuento, fecha_inicio, fecha_fin, dia_semana
          INTO v_tipo, v_valor, v_ini, v_fin, v_dia
        FROM promociones WHERE id_promocion = NEW.id_promocion;
        IF v_fecha NOT BETWEEN v_ini AND v_fin
           OR (v_dia IS NOT NULL AND EXTRACT(ISODOW FROM v_fecha) <> v_dia) THEN
            RAISE EXCEPTION 'La promoción % no está vigente el %', NEW.id_promocion, v_fecha;
        END IF;
        NEW.descuento_unitario := CASE v_tipo
            WHEN 'porcentaje' THEN ROUND(NEW.precio_unitario * v_valor / 100, 2)
            ELSE LEAST(v_valor, NEW.precio_unitario) END;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER trg_detalle_pedido BEFORE INSERT OR UPDATE ON detalle_pedido
    FOR EACH ROW EXECUTE FUNCTION fn_detalle_pedido();

-- El total NO se guarda (sería un dato derivado y violaría la 3FN): se calcula.
CREATE VIEW vista_pedidos AS
SELECT p.id_pedido, p.fecha, p.estado, p.id_usuario, s.nombre AS sede, r.nombre AS restaurante,
       z.nombre AS zona, p.costo_envio,
       SUM(d.cantidad * (d.precio_unitario - d.descuento_unitario)) AS subtotal,
       SUM(d.cantidad * (d.precio_unitario - d.descuento_unitario)) + p.costo_envio AS total
FROM pedidos p
JOIN sedes s           ON s.id_sede = p.id_sede
JOIN restaurantes r    ON r.id_restaurante = s.id_restaurante
JOIN zonas_cobertura z ON z.id_zona = p.id_zona
JOIN detalle_pedido d  ON d.id_pedido = p.id_pedido
GROUP BY p.id_pedido, s.nombre, r.nombre, z.nombre;

-- ---------------------------------------------------------------------
-- 4. NÚCLEO RAG: DOCUMENTOS E IMÁGENES
-- ---------------------------------------------------------------------

CREATE TABLE documentos (
    id_doc           INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_restaurante   INT REFERENCES restaurantes (id_restaurante) ON DELETE CASCADE,  -- NULL = general
    titulo           VARCHAR(200) NOT NULL,
    tipo_documento   VARCHAR(20)  NOT NULL
                     CHECK (tipo_documento IN ('menu', 'descripcion', 'promocion', 'resena', 'faq')),
    idioma           CHAR(2)      NOT NULL DEFAULT 'es' CHECK (idioma IN ('es', 'en')),
    fecha            DATE         NOT NULL,
    fuente           VARCHAR(300) NOT NULL,
    licencia         VARCHAR(100) NOT NULL,
    contenido_texto  TEXT         NOT NULL CHECK (length(trim(contenido_texto)) > 0),
    UNIQUE (id_doc, id_restaurante)                  -- para la FK compuesta de imagenes
);

-- NUEVO (revisión E1, punto 3): id_restaurante con dos FK compuestas obliga a que
-- el plato y el documento sean del mismo restaurante. Si la imagen muestra un
-- plato, el restaurante es obligatorio (si fuera NULL, las FK compuestas no se
-- verificarían: en PostgreSQL una FK con algún NULL no se revisa).
CREATE TABLE imagenes (
    id_img          INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_doc          INT NOT NULL REFERENCES documentos (id_doc) ON DELETE CASCADE,
    id_plato        INT,
    id_restaurante  INT,
    ruta_archivo    VARCHAR(300) NOT NULL UNIQUE,
    descripcion     TEXT NOT NULL,
    autor_fuente    VARCHAR(200) NOT NULL,
    licencia        VARCHAR(100) NOT NULL,
    FOREIGN KEY (id_doc, id_restaurante)   REFERENCES documentos (id_doc, id_restaurante) ON DELETE CASCADE,
    FOREIGN KEY (id_plato, id_restaurante) REFERENCES platos (id_plato, id_restaurante) ON DELETE CASCADE,
    CHECK (id_plato IS NULL OR id_restaurante IS NOT NULL)
);

CREATE TABLE etiquetas (
    id_etiqueta  INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre       VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE imagen_etiquetas (
    id_img       INT NOT NULL REFERENCES imagenes (id_img) ON DELETE CASCADE,
    id_etiqueta  INT NOT NULL REFERENCES etiquetas (id_etiqueta) ON DELETE CASCADE,
    PRIMARY KEY (id_img, id_etiqueta)
);

-- ---------------------------------------------------------------------
-- 5. TABLAS VECTORIALES DE CONTENIDO
--    Texto: paraphrase-multilingual-MiniLM-L12-v2 → 384 dimensiones.
--    Imagen: CLIP ViT-B/32 (píxeles) → 512 dimensiones.
-- ---------------------------------------------------------------------

CREATE TABLE embeddings_texto (
    id_embedding         INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_doc               INT NOT NULL REFERENCES documentos (id_doc) ON DELETE CASCADE,
    chunk_id             INT NOT NULL CHECK (chunk_id >= 0),
    estrategia_chunking  VARCHAR(20) NOT NULL
                         CHECK (estrategia_chunking IN ('fixed-size', 'sentence-aware', 'semantic')),
    chunk_texto          TEXT NOT NULL,
    num_tokens           INT CHECK (num_tokens > 0),
    vector_embedding     VECTOR(384) NOT NULL,
    modelo               VARCHAR(100) NOT NULL,
    UNIQUE (id_doc, estrategia_chunking, chunk_id),
    UNIQUE (id_embedding, estrategia_chunking)       -- para la FK compuesta de resultados
);

CREATE TABLE embeddings_imagen (
    id_embedding      INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_img            INT NOT NULL REFERENCES imagenes (id_img) ON DELETE CASCADE,
    vector_embedding  VECTOR(512) NOT NULL,          -- desde los PÍXELES, no desde la ruta
    modelo            VARCHAR(100) NOT NULL,
    UNIQUE (id_img, modelo)
);

-- ---------------------------------------------------------------------
-- 6. NÚCLEO RAG: PREGUNTAS, CONSULTAS, RESULTADOS Y EVALUACIONES
-- ---------------------------------------------------------------------

-- NUEVO (revisión E1, punto 4): la pregunta y su respuesta correcta (ground truth)
-- dependen de la pregunta, no de cada ejecución. Antes se repetían en consultas.
CREATE TABLE preguntas (
    id_pregunta         INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    texto               TEXT NOT NULL UNIQUE CHECK (length(trim(texto)) > 0),
    respuesta_esperada  TEXT,                        -- ground truth; NULL en preguntas libres
    tipo                VARCHAR(20) NOT NULL DEFAULT 'general'
                        CHECK (tipo IN ('promocion', 'descripcion', 'precio', 'hibrida', 'general')),
    es_conjunto_prueba  BOOLEAN NOT NULL DEFAULT FALSE,
    CHECK (NOT es_conjunto_prueba OR respuesta_esperada IS NOT NULL)
);

-- La pregunta se codifica una vez por modelo: el vector depende del texto,
-- no de la ejecución (por eso cuelga de preguntas y no de consultas).
CREATE TABLE query_embeddings (
    id_qemb           INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_pregunta       INT NOT NULL REFERENCES preguntas (id_pregunta) ON DELETE CASCADE,
    vector_embedding  VECTOR(384) NOT NULL,          -- MiniLM: búsqueda texto→texto
    modelo            VARCHAR(100) NOT NULL,
    UNIQUE (id_pregunta, modelo)
);

CREATE TABLE query_embeddings_clip (
    id_qemb_clip      INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_pregunta       INT NOT NULL REFERENCES preguntas (id_pregunta) ON DELETE CASCADE,
    vector_embedding  VECTOR(512) NOT NULL,          -- CLIP texto: búsqueda texto→imagen
    modelo            VARCHAR(100) NOT NULL,
    UNIQUE (id_pregunta, modelo)
);

-- Una consulta = una ejecución de una pregunta con una configuración concreta.
-- NUEVO: LLM, temperatura y k quedan registrados (experimento reproducible).
CREATE TABLE consultas (
    id_consulta          INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_usuario           INT NOT NULL REFERENCES usuarios (id_usuario) ON DELETE RESTRICT,
    id_pregunta          INT NOT NULL REFERENCES preguntas (id_pregunta) ON DELETE RESTRICT,
    estrategia_chunking  VARCHAR(20) NOT NULL
                         CHECK (estrategia_chunking IN ('fixed-size', 'sentence-aware', 'semantic')),
    k                    SMALLINT NOT NULL DEFAULT 5 CHECK (k BETWEEN 1 AND 20),
    modelo_llm           VARCHAR(100) NOT NULL,
    temperatura          NUMERIC(3,2) NOT NULL CHECK (temperatura BETWEEN 0 AND 2),
    respuesta_generada   TEXT,
    fecha                TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (id_consulta, estrategia_chunking)        -- para la FK compuesta de resultados
);

-- NUEVO (revisión E1, punto 4): el resultado apunta al FRAGMENTO recuperado.
-- El documento se obtiene con un JOIN (guardarlo aquí sería una dependencia
-- transitiva). La FK compuesta con estrategia_chunking impide que una consulta
-- con estrategia "semantic" registre un chunk de "fixed-size".
CREATE TABLE resultados (
    id_resultado         INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_consulta          INT NOT NULL,
    estrategia_chunking  VARCHAR(20) NOT NULL,
    id_chunk             INT,
    id_img               INT REFERENCES imagenes (id_img) ON DELETE RESTRICT,
    posicion             SMALLINT NOT NULL CHECK (posicion >= 1),
    score_similitud      REAL NOT NULL CHECK (score_similitud BETWEEN -1 AND 1),
    FOREIGN KEY (id_consulta, estrategia_chunking)
        REFERENCES consultas (id_consulta, estrategia_chunking) ON DELETE CASCADE,
    FOREIGN KEY (id_chunk, estrategia_chunking)
        REFERENCES embeddings_texto (id_embedding, estrategia_chunking) ON DELETE RESTRICT,
    CHECK (num_nonnulls(id_chunk, id_img) = 1),      -- fragmento XOR imagen
    UNIQUE (id_consulta, id_chunk),
    UNIQUE (id_consulta, id_img)
);

-- 1:1 con Consulta: UNIQUE garantiza como máximo una evaluación.
CREATE TABLE evaluaciones (
    id_eval            INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_consulta        INT NOT NULL UNIQUE REFERENCES consultas (id_consulta) ON DELETE CASCADE,
    faithfulness       REAL CHECK (faithfulness      BETWEEN 0 AND 1),
    answer_relevancy   REAL CHECK (answer_relevancy  BETWEEN 0 AND 1),
    context_recall     REAL CHECK (context_recall    BETWEEN 0 AND 1),
    context_precision  REAL CHECK (context_precision BETWEEN 0 AND 1),
    modelo_eval        VARCHAR(100) NOT NULL,
    fecha              TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- ---------------------------------------------------------------------
-- 7. ÍNDICES
-- ---------------------------------------------------------------------

CREATE INDEX idx_emb_texto_hnsw  ON embeddings_texto  USING hnsw (vector_embedding vector_cosine_ops);
CREATE INDEX idx_emb_imagen_hnsw ON embeddings_imagen USING hnsw (vector_embedding vector_cosine_ops);

CREATE INDEX idx_emb_texto_estrategia ON embeddings_texto (estrategia_chunking);
CREATE INDEX idx_documentos_filtros   ON documentos (tipo_documento, idioma, fecha);
CREATE INDEX idx_documentos_rest      ON documentos (id_restaurante);
CREATE INDEX idx_imagenes_doc         ON imagenes (id_doc);
CREATE INDEX idx_imagenes_plato       ON imagenes (id_plato);
CREATE INDEX idx_platos_categoria     ON platos (id_categoria);
CREATE INDEX idx_oferta_precio        ON oferta_platos (precio) WHERE disponible;
CREATE INDEX idx_sedes_restaurante    ON sedes (id_restaurante);
CREATE INDEX idx_pedidos_usuario      ON pedidos (id_usuario);
CREATE INDEX idx_pedidos_fecha        ON pedidos (fecha);
CREATE INDEX idx_consultas_pregunta   ON consultas (id_pregunta);
CREATE INDEX idx_resultados_consulta  ON resultados (id_consulta);

-- ---------------------------------------------------------------------
-- 8. SEGURIDAD (Supabase): RLS sin políticas cierra la API pública.
--    La conexión desde Colab (usuario postgres, dueño) no se ve afectada.
-- ---------------------------------------------------------------------
DO $$
DECLARE t TEXT;
BEGIN
    FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t);
    END LOOP;
END $$;
