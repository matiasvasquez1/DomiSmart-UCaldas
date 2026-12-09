"""Genera los datos de prueba de DomiSmart (datos/semilla.sql y archivos auxiliares).

Todos los datos son FICTICIOS, creados por el grupo para el prototipo académico:
restaurantes, precios, personas y promociones son inventados.

Los documentos de texto (menús, descripciones, promociones, cobertura) se generan
a partir de las mismas estructuras que llenan las tablas, para que el texto que
recupera el RAG y los datos relacionales nunca se contradigan.

Uso:  python datos/generar_semilla.py      (escribe en la carpeta datos/)
"""
import csv
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
FECHA_DOCS = "2026-11-15"
FUENTE = "Creado por el grupo (datos ficticios)"
LICENCIA = "Propia del grupo · uso académico"

ALERGENOS = {"queso cheddar", "queso mozzarella", "queso parmesano", "queso azul", "queso campesino",
             "quesito antioqueño", "queso oaxaca", "queso crema", "leche", "crema de leche", "crema chantilly",
             "helado de vainilla", "mascarpone", "yogur", "pan brioche", "pan integral", "harina de trigo",
             "pasta", "tortilla de harina", "fideos", "crutones", "galleta", "huevo", "maní", "camarón",
             "salsa de soya", "ajonjolí", "tofu", "edamame", "bizcocho"}

CIUDADES = {
    "Manizales": ("Caldas", ["Cable", "Palermo", "Chipre", "La Enea", "Milán", "Centro",
                             "La Francia", "Versalles", "San Jorge", "Laureles"]),
    "Pereira": ("Risaralda", ["Cuba", "Centro", "Pinares"]),
}

CATEGORIAS = ["Hamburguesas", "Pizzas", "Pastas", "Comida típica", "Sopas", "Comida asiática",
              "Ensaladas y bowls", "Comida mexicana", "Pollo", "Entradas", "Postres", "Bebidas"]

# Cada sede: (nombre, ciudad, dirección, apertura, cierre, [(zona, costo_envío, minutos)])
# Cada plato: (nombre, categoría, descripción, vegetariano, [ingredientes; "*" = opcional], {sede: precio})
R = [
 dict(nombre="Burger Volcán", cocina="hamburguesas",
  resumen="Hamburguesas artesanales a la parrilla con salsas picantes de la casa.",
  historia=("Burger Volcán nació en 2019 como un carrito de comida en el barrio Cable y hoy tiene dos sedes en Manizales. "
            "Sus hamburguesas se preparan con carne de res molida el mismo día y se asan a la parrilla de carbón. "
            "La salsa picante de la casa, hecha con ají y panela, es su sello. "
            "Para clientes vegetarianos ofrece una hamburguesa de lentejas y unas papas con queso."),
  sedes=[("Sede Cable", "Manizales", "Cra. 23 #65-10", "11:00", "23:00",
          [("Cable", 4000, 25), ("Palermo", 4500, 30), ("Laureles", 5000, 35), ("Chipre", 6500, 45)]),
         ("Sede Centro", "Manizales", "Cl. 22 #21-35", "11:30", "22:00",
          [("Centro", 3500, 20), ("San Jorge", 5000, 35), ("Versalles", 4500, 30)])],
  platos=[
   ("Hamburguesa Volcán Doble", "Hamburguesas", "Dos carnes de res de 150 g a la parrilla, doble queso cheddar fundido, tocineta crocante y salsa picante de la casa en pan brioche.", False,
    ["carne de res", "queso cheddar", "tocineta", "salsa picante", "pan brioche", "*cebolla caramelizada"], {"Sede Cable": 28900, "Sede Centro": 27900}),
   ("Hamburguesa Clásica", "Hamburguesas", "Carne de res de 150 g, queso cheddar, lechuga, tomate, cebolla y salsa de la casa en pan brioche.", False,
    ["carne de res", "queso cheddar", "lechuga", "tomate", "*cebolla", "pan brioche"], {"Sede Cable": 22900, "Sede Centro": 21900}),
   ("Hamburguesa de Lentejas", "Hamburguesas", "Medallón de lentejas y avena, queso mozzarella, aguacate, lechuga y tomate en pan integral.", True,
    ["lentejas", "avena", "queso mozzarella", "aguacate", "lechuga", "tomate", "pan integral"], {"Sede Cable": 23900, "Sede Centro": 23900}),
   ("Burger de Pollo Crispy", "Hamburguesas", "Pechuga de pollo apanada y crocante, queso cheddar, ensalada de repollo y mayonesa de ajo.", False,
    ["pechuga de pollo", "harina de trigo", "queso cheddar", "repollo", "mayonesa de ajo", "pan brioche"], {"Sede Cable": 24900, "Sede Centro": 23900}),
   ("Papas Volcán", "Entradas", "Papas a la francesa con queso cheddar fundido y jalapeños.", True,
    ["papa", "queso cheddar", "*jalapeños"], {"Sede Cable": 12900, "Sede Centro": 12900}),
   ("Malteada de Arequipe", "Bebidas", "Malteada de helado de vainilla con arequipe y crema chantilly.", True,
    ["helado de vainilla", "arequipe", "leche", "crema chantilly"], {"Sede Cable": 11900, "Sede Centro": 11900}),
  ],
  agotados=[("Sede Centro", "Malteada de Arequipe")],
  promos=[
   ("2×1 en hamburguesas los martes", "Válido solo en la Sede Cable y solo los martes, en la Hamburguesa Clásica y la Hamburguesa Volcán Doble. Se aplica como 50 % de descuento en cada unidad. No es acumulable con otras promociones.",
    "porcentaje", 50, "2026-11-01", "2026-12-31", 2, ["Hamburguesa Clásica", "Hamburguesa Volcán Doble"], ["Sede Cable"]),
   ("Papas Volcán a mitad de precio en diciembre", "Durante todo diciembre, las Papas Volcán tienen 50 % de descuento en las dos sedes, cualquier día de la semana.",
    "porcentaje", 50, "2026-12-01", "2026-12-31", None, ["Papas Volcán"], ["Sede Cable", "Sede Centro"]),
  ]),
 dict(nombre="Pizzería Nonna Lucía", cocina="italiana",
  resumen="Pizzas al horno de leña y pastas caseras con recetas italianas.",
  historia=("La Pizzería Nonna Lucía cocina pizzas en horno de leña con masa de fermentación lenta de 48 horas. "
            "Las pastas se hacen a mano cada mañana. La carbonara sigue la receta romana: se prepara sin crema de leche, solo con huevo, parmesano y tocineta. "
            "Las pizzas son de tamaño mediano, de ocho porciones."),
  sedes=[("Sede Palermo", "Manizales", "Av. Paralela #60-15", "12:00", "22:30",
          [("Palermo", 3500, 25), ("Cable", 4500, 30), ("Laureles", 4500, 30), ("La Francia", 5500, 40)]),
         ("Sede Milán", "Manizales", "Cra. 27A #66-30", "12:00", "23:00",
          [("Milán", 3000, 20), ("La Enea", 5000, 35), ("Palermo", 4500, 30)])],
  platos=[
   ("Pizza Margarita", "Pizzas", "Salsa de tomate italiana, mozzarella fresca y albahaca, horneada en horno de leña.", True,
    ["salsa de tomate", "queso mozzarella", "albahaca", "harina de trigo"], {"Sede Palermo": 32000, "Sede Milán": 33000}),
   ("Pizza Pepperoni", "Pizzas", "Salsa de tomate, mozzarella y abundante pepperoni.", False,
    ["salsa de tomate", "queso mozzarella", "pepperoni", "harina de trigo"], {"Sede Palermo": 36000, "Sede Milán": 37000}),
   ("Pizza Cuatro Quesos", "Pizzas", "Mozzarella, parmesano, queso azul y queso campesino sobre base blanca.", True,
    ["queso mozzarella", "queso parmesano", "queso azul", "queso campesino", "harina de trigo"], {"Sede Palermo": 39000, "Sede Milán": 40000}),
   ("Lasaña Boloñesa", "Pastas", "Capas de pasta con carne de res en salsa boloñesa, bechamel y gratinado de parmesano.", False,
    ["pasta", "carne de res", "salsa de tomate", "leche", "queso parmesano"], {"Sede Palermo": 29000, "Sede Milán": 29000}),
   ("Espagueti Carbonara", "Pastas", "Espagueti con tocineta, yema de huevo, parmesano y pimienta negra; sin crema de leche, como la receta romana.", False,
    ["pasta", "tocineta", "huevo", "queso parmesano", "pimienta negra"], {"Sede Palermo": 27000, "Sede Milán": 28000}),
   ("Tiramisú", "Postres", "Bizcocho de soletilla empapado en café, crema de mascarpone y cacao.", True,
    ["bizcocho", "café", "mascarpone", "huevo", "cacao"], {"Sede Palermo": 14000, "Sede Milán": 14000}),
  ],
  agotados=[],
  promos=[
   ("Jueves de pasta", "Todos los jueves, 20 % de descuento en la Lasaña Boloñesa y el Espagueti Carbonara, en las dos sedes.",
    "porcentaje", 20, "2026-11-01", "2027-01-31", 4, ["Lasaña Boloñesa", "Espagueti Carbonara"], ["Sede Palermo", "Sede Milán"]),
  ]),
 dict(nombre="Sabor Paisa Express", cocina="comida colombiana",
  resumen="Comida típica antioqueña y caldense servida rápido y en porciones generosas.",
  historia=("Sabor Paisa Express sirve comida típica de la región: bandeja paisa, frijolada, sancocho y ajiaco. "
            "Las porciones son grandes y los platos fuertes incluyen arroz y aguacate. "
            "Las arepas de choclo se asan al momento y la mazamorra se sirve fría con bocadillo de guayaba."),
  sedes=[("Sede Centro", "Manizales", "Cl. 21 #23-40", "07:00", "17:00",
          [("Centro", 3000, 20), ("San Jorge", 4500, 30), ("Versalles", 4000, 30), ("Chipre", 4500, 30)]),
         ("Sede Chipre", "Manizales", "Av. 12 de Octubre #9-20", "08:00", "20:00",
          [("Chipre", 3000, 20), ("Centro", 4000, 25), ("La Francia", 5000, 35)])],
  platos=[
   ("Bandeja Paisa", "Comida típica", "Frijoles, arroz, carne molida, chicharrón, huevo frito, chorizo, plátano maduro, arepa y aguacate.", False,
    ["frijoles", "arroz", "carne de res", "chicharrón", "huevo", "chorizo", "plátano maduro", "arepa", "aguacate"], {"Sede Centro": 32000, "Sede Chipre": 33000}),
   ("Frijolada con Chicharrón", "Comida típica", "Frijoles rojos con garra, chicharrón crocante, arroz blanco y tajadas de maduro.", False,
    ["frijoles", "chicharrón", "arroz", "plátano maduro"], {"Sede Centro": 24000, "Sede Chipre": 24000}),
   ("Sancocho Trifásico", "Sopas", "Sopa de res, cerdo y pollo con papa, yuca, mazorca y plátano verde; se sirve con arroz y aguacate.", False,
    ["carne de res", "carne de cerdo", "pechuga de pollo", "papa", "yuca", "mazorca", "arroz", "aguacate"], {"Sede Centro": 26000, "Sede Chipre": 27000}),
   ("Ajiaco Santafereño", "Sopas", "Sopa de pollo con tres tipos de papa, mazorca y guascas; se acompaña con crema de leche y alcaparras.", False,
    ["pechuga de pollo", "papa", "mazorca", "guascas", "*crema de leche", "*alcaparras"], {"Sede Centro": 25000, "Sede Chipre": 25000}),
   ("Arepa de Choclo con Quesito", "Entradas", "Arepa dulce de maíz tierno asada con quesito antioqueño.", True,
    ["maíz tierno", "quesito antioqueño"], {"Sede Centro": 9000, "Sede Chipre": 9000}),
   ("Mazamorra con Bocadillo", "Postres", "Maíz blanco cocido servido frío con leche y bocadillo de guayaba.", True,
    ["maíz blanco", "leche", "bocadillo de guayaba"], {"Sede Centro": 7000, "Sede Chipre": 7000}),
  ],
  agotados=[],
  promos=[
   ("Lunes de bandeja", "Los lunes, la Bandeja Paisa tiene 15 % de descuento, válido solo en la Sede Chipre.",
    "porcentaje", 15, "2026-11-01", "2027-01-31", 1, ["Bandeja Paisa"], ["Sede Chipre"]),
  ]),
 dict(nombre="Wok Bambú", cocina="asiática",
  resumen="Cocina asiática al wok: arroces, fideos, ramen y curris.",
  historia=("Wok Bambú prepara cocina china, tailandesa y japonesa salteada al wok a fuego alto. "
            "Atención para personas alérgicas: el Pad Thai lleva maní triturado y el Arroz Frito Wok lleva camarón y salsa de soya. "
            "El Curry Verde de Vegetales tiene picante medio y es apto para vegetarianos."),
  sedes=[("Sede Cable", "Manizales", "Cl. 65 #23B-12", "12:00", "22:00",
          [("Cable", 3500, 25), ("Palermo", 4000, 30), ("Milán", 4500, 30), ("Laureles", 4500, 30), ("La Francia", 5500, 40)])],
  platos=[
   ("Arroz Frito Wok", "Comida asiática", "Arroz salteado en wok con cerdo, pollo, camarón, huevo, raíces chinas y salsa de soya.", False,
    ["arroz", "carne de cerdo", "pechuga de pollo", "camarón", "huevo", "raíces chinas", "salsa de soya"], {"Sede Cable": 26000}),
   ("Pad Thai de Pollo", "Comida asiática", "Fideos de arroz salteados con pollo, huevo, germinado, maní triturado y salsa de tamarindo.", False,
    ["fideos", "pechuga de pollo", "huevo", "germinado", "maní", "tamarindo"], {"Sede Cable": 29000}),
   ("Ramen de Cerdo", "Comida asiática", "Caldo de cerdo cocido durante 12 horas, fideos, chashu, huevo marinado y cebollín.", False,
    ["carne de cerdo", "fideos", "huevo", "cebollín"], {"Sede Cable": 31000}),
   ("Rollitos Primavera", "Entradas", "Cuatro rollitos crocantes rellenos de verduras, con salsa agridulce.", True,
    ["repollo", "zanahoria", "harina de trigo", "salsa agridulce"], {"Sede Cable": 14000}),
   ("Curry Verde de Vegetales", "Comida asiática", "Vegetales salteados en curry verde tailandés con leche de coco, picante medio, servidos con arroz jazmín.", True,
    ["brócoli", "zanahoria", "pimentón", "leche de coco", "pasta de curry verde", "arroz"], {"Sede Cable": 27000}),
   ("Gyozas de Cerdo", "Entradas", "Seis empanadillas japonesas a la plancha rellenas de cerdo, con salsa ponzu.", False,
    ["carne de cerdo", "harina de trigo", "salsa de soya", "cebollín"], {"Sede Cable": 16000}),
  ],
  agotados=[],
  promos=[
   ("Viernes de wok", "Los viernes, 20 % de descuento en el Arroz Frito Wok y el Pad Thai de Pollo.",
    "porcentaje", 20, "2026-11-01", "2027-01-31", 5, ["Arroz Frito Wok", "Pad Thai de Pollo"], ["Sede Cable"]),
  ]),
 dict(nombre="Verde Vivo", cocina="saludable",
  resumen="Bowls, ensaladas y wraps saludables, con muchas opciones vegetarianas y veganas.",
  historia=("Verde Vivo es una cocina saludable con opciones vegetarianas y veganas. "
            "El Bowl Vegano de Tofu y el Brownie Vegano no tienen ningún ingrediente de origen animal. "
            "Los jugos se preparan sin azúcar añadida. La Ensalada César es el único plato con pollo."),
  sedes=[("Sede Milán", "Manizales", "Cl. 67 #25-44", "08:00", "20:00",
          [("Milán", 3000, 20), ("Palermo", 4000, 25), ("Cable", 4000, 25), ("La Enea", 5000, 35)])],
  platos=[
   ("Bowl de Quinoa y Falafel", "Ensaladas y bowls", "Quinoa, falafel de garbanzo, hummus, pepino, tomate cherry y salsa de yogur.", True,
    ["quinoa", "garbanzo", "hummus", "pepino", "tomate", "yogur"], {"Sede Milán": 26000}),
   ("Ensalada César con Pollo", "Ensaladas y bowls", "Lechuga romana, pollo a la plancha, crutones, parmesano y aderezo César.", False,
    ["lechuga", "pechuga de pollo", "crutones", "queso parmesano", "aderezo césar"], {"Sede Milán": 24000}),
   ("Wrap de Hummus", "Ensaladas y bowls", "Tortilla integral con hummus, vegetales asados y espinaca.", True,
    ["tortilla de harina", "hummus", "berenjena", "pimentón", "espinaca"], {"Sede Milán": 19000}),
   ("Bowl Vegano de Tofu", "Ensaladas y bowls", "Tofu marinado al ajonjolí, arroz integral, edamame, aguacate y zanahoria. Totalmente vegano.", True,
    ["tofu", "ajonjolí", "arroz integral", "edamame", "aguacate", "zanahoria"], {"Sede Milán": 27000}),
   ("Jugo Verde", "Bebidas", "Espinaca, piña, pepino, apio y jengibre, sin azúcar añadida.", True,
    ["espinaca", "piña", "pepino", "apio", "jengibre"], {"Sede Milán": 10000}),
   ("Brownie Vegano", "Postres", "Brownie de cacao sin huevo ni lácteos, endulzado con panela.", True,
    ["cacao", "harina de trigo", "panela", "aceite de coco"], {"Sede Milán": 9000}),
  ],
  agotados=[],
  promos=[
   ("Miércoles verde", "Los miércoles, 15 % de descuento en el Bowl de Quinoa y Falafel y el Bowl Vegano de Tofu.",
    "porcentaje", 15, "2026-11-01", "2027-01-31", 3, ["Bowl de Quinoa y Falafel", "Bowl Vegano de Tofu"], ["Sede Milán"]),
  ]),
 dict(nombre="Taquería El Nopal", cocina="mexicana",
  resumen="Tacos, burritos y antojitos mexicanos con salsas hechas en casa.",
  historia=("La Taquería El Nopal prepara tortillas de maíz frescas todos los días. "
            "Sus salsas van de suaves a muy picantes: los Tacos de Coliflor llevan salsa de chile chipotle de picante alto. "
            "Tiene dos opciones vegetarianas de plato fuerte: la quesadilla de champiñones y los tacos de coliflor."),
  sedes=[("Sede La Enea", "Manizales", "Cra. 36 #100-15", "12:00", "23:00",
          [("La Enea", 3000, 20), ("Milán", 4500, 30), ("La Francia", 5000, 35)])],
  platos=[
   ("Tacos al Pastor", "Comida mexicana", "Tres tacos de cerdo marinado al pastor con piña, cebolla y cilantro en tortilla de maíz.", False,
    ["carne de cerdo", "piña", "*cebolla", "cilantro", "tortilla de maíz"], {"Sede La Enea": 22000}),
   ("Burrito de Res", "Comida mexicana", "Tortilla de harina con carne de res, frijoles, arroz, queso y pico de gallo.", False,
    ["tortilla de harina", "carne de res", "frijoles", "arroz", "queso cheddar", "pico de gallo"], {"Sede La Enea": 25000}),
   ("Quesadilla de Champiñones", "Comida mexicana", "Tortilla de harina con queso Oaxaca y champiñones salteados.", True,
    ["tortilla de harina", "queso oaxaca", "champiñones"], {"Sede La Enea": 18000}),
   ("Nachos Supremos", "Entradas", "Totopos con frijoles, queso fundido, guacamole, crema agria, jalapeños y carne molida.", False,
    ["totopos", "frijoles", "queso cheddar", "guacamole", "crema de leche", "*jalapeños", "carne de res"], {"Sede La Enea": 23000}),
   ("Tacos de Coliflor", "Comida mexicana", "Tres tacos de coliflor asada con salsa de chile chipotle, de picante alto.", True,
    ["coliflor", "chile chipotle", "tortilla de maíz", "cilantro"], {"Sede La Enea": 20000}),
   ("Churros con Chocolate", "Postres", "Seis churros con azúcar y canela, acompañados de salsa de chocolate.", True,
    ["harina de trigo", "azúcar", "canela", "chocolate"], {"Sede La Enea": 11000}),
  ],
  agotados=[],
  promos=[
   ("Jueves de tacos", "Los jueves, $5.000 de descuento en cada orden de Tacos al Pastor o de Tacos de Coliflor.",
    "valor_fijo", 5000, "2026-11-01", "2027-01-31", 4, ["Tacos al Pastor", "Tacos de Coliflor"], ["Sede La Enea"]),
  ]),
 dict(nombre="Dulce Nevado", cocina="postres y café",
  resumen="Postres, helados artesanales y café de origen Caldas.",
  historia=("Dulce Nevado es una pastelería y cafetería que trabaja con café de origen de fincas de Caldas. "
            "Sus helados son artesanales y el cheesecake se hornea con maracuyá fresco. "
            "Es el lugar indicado para pedir un postre o un café a domicilio en la tarde."),
  sedes=[("Sede Cable", "Manizales", "Cra. 23 #63-21", "09:00", "21:00",
          [("Cable", 3000, 20), ("Palermo", 3500, 25), ("Laureles", 4000, 25)]),
         ("Sede Chipre", "Manizales", "Cl. 9 #11-50", "10:00", "21:00",
          [("Chipre", 3000, 20), ("Centro", 4000, 25)])],
  platos=[
   ("Torta de Chocolate", "Postres", "Torta húmeda de chocolate al 70 % con ganache.", True,
    ["chocolate", "harina de trigo", "huevo", "crema de leche"], {"Sede Cable": 12000, "Sede Chipre": 12000}),
   ("Cheesecake de Maracuyá", "Postres", "Cheesecake horneado con base de galleta y coulis de maracuyá fresco.", True,
    ["queso crema", "galleta", "maracuyá", "huevo"], {"Sede Cable": 13000, "Sede Chipre": 13500}),
   ("Obleas con Arequipe", "Postres", "Obleas con arequipe, queso rallado y mermelada de mora.", True,
    ["obleas", "arequipe", "queso campesino", "mermelada de mora"], {"Sede Cable": 8000, "Sede Chipre": 8000}),
   ("Helado de Café", "Postres", "Tres bolas de helado artesanal de café de Caldas.", True,
    ["café", "leche", "crema de leche", "azúcar"], {"Sede Cable": 10000, "Sede Chipre": 10000}),
   ("Capuchino", "Bebidas", "Espresso de café de origen Caldas con leche espumada.", True,
    ["café", "leche"], {"Sede Cable": 7000, "Sede Chipre": 7000}),
   ("Waffle con Frutos Rojos", "Postres", "Waffle belga con fresas, moras, helado de vainilla y miel.", True,
    ["harina de trigo", "huevo", "fresas", "moras", "helado de vainilla", "miel"], {"Sede Cable": 15000, "Sede Chipre": 15000}),
  ],
  agotados=[],
  promos=[
   ("Domingo dulce", "Los domingos, 20 % de descuento en la Torta de Chocolate y el Cheesecake de Maracuyá, válido solo en la Sede Chipre.",
    "porcentaje", 20, "2026-11-01", "2027-01-31", 7, ["Torta de Chocolate", "Cheesecake de Maracuyá"], ["Sede Chipre"]),
  ]),
 dict(nombre="Pollo Crocante del Ruiz", cocina="pollo",
  resumen="Pollo asado al carbón, pollo frito y alitas, con sedes en Manizales y Pereira.",
  historia=("Pollo Crocante del Ruiz asa sus pollos al carbón y los acompaña con papas saladas y arepas. "
            "Es el único restaurante de DomiSmart con sedes en dos ciudades: Manizales y Pereira. "
            "Las Alitas Picantes llevan salsa búfalo y se sirven con salsa de queso azul."),
  sedes=[("Sede Centro", "Manizales", "Cra. 20 #24-18", "11:00", "22:00",
          [("Centro", 3500, 25), ("San Jorge", 4500, 30), ("Versalles", 4000, 30), ("Chipre", 4500, 30)]),
         ("Sede Cuba", "Pereira", "Av. de las Américas #45-30", "11:00", "22:00",
          [("Cuba", 3000, 20), ("Centro", 4500, 30), ("Pinares", 5000, 35)])],
  platos=[
   ("Pollo Asado Entero", "Pollo", "Pollo entero asado al carbón con papas saladas, arepas y ensalada.", False,
    ["pollo entero", "papa", "arepa", "lechuga", "tomate"], {"Sede Centro": 46000, "Sede Cuba": 44000}),
   ("Combo Pollo Frito", "Pollo", "Cuatro presas de pollo apanado crocante con papas a la francesa y gaseosa.", False,
    ["pollo entero", "harina de trigo", "papa", "gaseosa"], {"Sede Centro": 32000, "Sede Cuba": 31000}),
   ("Alitas BBQ", "Pollo", "Diez alitas bañadas en salsa BBQ ahumada, con bastones de apio.", False,
    ["alitas de pollo", "salsa bbq", "apio"], {"Sede Centro": 27000, "Sede Cuba": 26000}),
   ("Alitas Picantes", "Pollo", "Diez alitas con salsa picante búfalo y salsa de queso azul.", False,
    ["alitas de pollo", "salsa búfalo", "queso azul", "apio"], {"Sede Centro": 27000, "Sede Cuba": 26000}),
   ("Ensalada de la Casa", "Ensaladas y bowls", "Lechuga, tomate, zanahoria, maíz tierno y aderezo de mostaza y miel.", True,
    ["lechuga", "tomate", "zanahoria", "maíz tierno", "mostaza", "miel"], {"Sede Centro": 9000, "Sede Cuba": 9000}),
   ("Limonada de Coco", "Bebidas", "Limonada cremosa con leche de coco.", True,
    ["limón", "leche de coco", "azúcar"], {"Sede Centro": 8000, "Sede Cuba": 8000}),
  ],
  agotados=[],
  promos=[
   ("Lunes de alitas 2×1", "Los lunes, las Alitas BBQ y las Alitas Picantes van al 2×1 (50 % de descuento en cada orden), válido solo en la Sede Cuba de Pereira.",
    "porcentaje", 50, "2026-11-01", "2027-01-31", 1, ["Alitas BBQ", "Alitas Picantes"], ["Sede Cuba"]),
  ]),
]

USUARIOS = [("Ana Cardona", "ana.cardona@ejemplo.com", "cliente"),
            ("Julián Ospina", "julian.ospina@ejemplo.com", "cliente"),
            ("Valentina Ríos", "valentina.rios@ejemplo.com", "cliente"),
            ("Camilo Giraldo", "camilo.giraldo@ejemplo.com", "cliente"),
            ("Admin DomiSmart", "admin@domismart.ejemplo.com", "administrador")]

# Pedidos: (email, restaurante, sede, zona, fecha, dirección, estado, [(plato, cantidad, promoción o None)])
PEDIDOS = [
 ("ana.cardona@ejemplo.com", "Burger Volcán", "Sede Cable", "Palermo", "2026-12-01 19:30-05", "Cl. 62 #23-15 apto 301", "entregado",
  [("Hamburguesa Clásica", 2, "2×1 en hamburguesas los martes"), ("Papas Volcán", 1, "Papas Volcán a mitad de precio en diciembre")]),
 ("julian.ospina@ejemplo.com", "Burger Volcán", "Sede Centro", "Centro", "2026-12-02 13:10-05", "Cra. 22 #19-40", "entregado",
  [("Hamburguesa Volcán Doble", 1, None), ("Hamburguesa de Lentejas", 1, None)]),
 ("valentina.rios@ejemplo.com", "Pizzería Nonna Lucía", "Sede Palermo", "Laureles", "2026-12-03 20:00-05", "Cl. 59 #24A-10", "entregado",
  [("Espagueti Carbonara", 2, "Jueves de pasta"), ("Tiramisú", 2, None)]),
 ("camilo.giraldo@ejemplo.com", "Pizzería Nonna Lucía", "Sede Milán", "Milán", "2026-12-05 19:00-05", "Cra. 27 #69-12 casa 4", "entregado",
  [("Pizza Pepperoni", 1, None), ("Pizza Margarita", 1, None)]),
 ("ana.cardona@ejemplo.com", "Sabor Paisa Express", "Sede Chipre", "Chipre", "2026-11-30 12:30-05", "Cl. 10 #12-08", "entregado",
  [("Bandeja Paisa", 2, "Lunes de bandeja"), ("Mazamorra con Bocadillo", 2, None)]),
 ("julian.ospina@ejemplo.com", "Sabor Paisa Express", "Sede Centro", "San Jorge", "2026-12-04 12:45-05", "Cra. 18 #31-22", "entregado",
  [("Ajiaco Santafereño", 1, None), ("Arepa de Choclo con Quesito", 1, None)]),
 ("valentina.rios@ejemplo.com", "Wok Bambú", "Sede Cable", "La Francia", "2026-12-04 20:15-05", "Cl. 49 #25-60", "entregado",
  [("Pad Thai de Pollo", 1, "Viernes de wok"), ("Rollitos Primavera", 1, None)]),
 ("camilo.giraldo@ejemplo.com", "Wok Bambú", "Sede Cable", "Cable", "2026-12-06 19:40-05", "Cra. 24 #64-05", "en_camino",
  [("Ramen de Cerdo", 2, None), ("Gyozas de Cerdo", 1, None)]),
 ("ana.cardona@ejemplo.com", "Verde Vivo", "Sede Milán", "Milán", "2026-12-02 13:00-05", "Cl. 66 #26-15", "entregado",
  [("Bowl Vegano de Tofu", 1, "Miércoles verde"), ("Jugo Verde", 1, None)]),
 ("julian.ospina@ejemplo.com", "Taquería El Nopal", "Sede La Enea", "La Enea", "2026-12-03 21:00-05", "Cra. 35 #98-20", "entregado",
  [("Tacos al Pastor", 2, "Jueves de tacos"), ("Churros con Chocolate", 1, None)]),
 ("valentina.rios@ejemplo.com", "Dulce Nevado", "Sede Chipre", "Chipre", "2026-12-06 16:00-05", "Cl. 8 #12-30", "entregado",
  [("Torta de Chocolate", 1, "Domingo dulce"), ("Capuchino", 2, None)]),
 ("camilo.giraldo@ejemplo.com", "Dulce Nevado", "Sede Cable", "Palermo", "2026-12-07 15:30-05", "Cl. 63 #24-11", "confirmado",
  [("Waffle con Frutos Rojos", 1, None), ("Helado de Café", 1, None)]),
 ("ana.cardona@ejemplo.com", "Pollo Crocante del Ruiz", "Sede Cuba", "Cuba", "2026-12-07 19:00-05", "Av. 30 de Agosto #50-12, Pereira", "creado",
  [("Alitas Picantes", 2, "Lunes de alitas 2×1"), ("Limonada de Coco", 2, None)]),
 ("julian.ospina@ejemplo.com", "Pollo Crocante del Ruiz", "Sede Centro", "Versalles", "2026-12-05 18:20-05", "Cl. 18 #25-40", "entregado",
  [("Pollo Asado Entero", 1, None), ("Ensalada de la Casa", 1, None)]),
 ("valentina.rios@ejemplo.com", "Burger Volcán", "Sede Cable", "Cable", "2026-12-05 20:30-05", "Cra. 23 #66-02", "cancelado",
  [("Burger de Pollo Crispy", 1, None)]),
]

# Imágenes: (archivo, restaurante, plato, clase Food-101, descripción, etiquetas)
IMAGENES = [
 ("hamburguesa_volcan_doble.jpg", "Burger Volcán", "Hamburguesa Volcán Doble", "hamburger", "Hamburguesa doble con queso fundido", "hamburguesa;carne;queso"),
 ("burger_pollo_crispy.jpg", "Burger Volcán", "Burger de Pollo Crispy", "hamburger", "Hamburguesa de pollo apanado", "hamburguesa;pollo;frito"),
 ("papas_volcan.jpg", "Burger Volcán", "Papas Volcán", "french_fries", "Papas a la francesa", "papas;frito;vegetariano"),
 ("pizza_margarita.jpg", "Pizzería Nonna Lucía", "Pizza Margarita", "pizza", "Pizza con tomate, mozzarella y albahaca", "pizza;queso;vegetariano"),
 ("lasana_bolonesa.jpg", "Pizzería Nonna Lucía", "Lasaña Boloñesa", "lasagna", "Lasaña gratinada", "pasta;carne;horneado"),
 ("espagueti_carbonara.jpg", "Pizzería Nonna Lucía", "Espagueti Carbonara", "spaghetti_carbonara", "Espagueti a la carbonara", "pasta;huevo"),
 ("tiramisu.jpg", "Pizzería Nonna Lucía", "Tiramisú", "tiramisu", "Porción de tiramisú con cacao", "postre;café"),
 ("arroz_frito_wok.jpg", "Wok Bambú", "Arroz Frito Wok", "fried_rice", "Arroz frito salteado al wok", "arroz;asiático;camarón"),
 ("pad_thai.jpg", "Wok Bambú", "Pad Thai de Pollo", "pad_thai", "Fideos pad thai con maní", "fideos;asiático;maní"),
 ("ramen_cerdo.jpg", "Wok Bambú", "Ramen de Cerdo", "ramen", "Tazón de ramen con huevo", "sopa;fideos;asiático"),
 ("rollitos_primavera.jpg", "Wok Bambú", "Rollitos Primavera", "spring_rolls", "Rollitos primavera fritos", "frito;asiático;vegetariano"),
 ("gyozas_cerdo.jpg", "Wok Bambú", "Gyozas de Cerdo", "gyoza", "Gyozas a la plancha", "asiático;cerdo"),
 ("ensalada_cesar.jpg", "Verde Vivo", "Ensalada César con Pollo", "caesar_salad", "Ensalada César", "ensalada;saludable;pollo"),
 ("bowl_falafel.jpg", "Verde Vivo", "Bowl de Quinoa y Falafel", "falafel", "Falafel de garbanzo", "saludable;vegetariano"),
 ("wrap_hummus.jpg", "Verde Vivo", "Wrap de Hummus", "hummus", "Hummus de garbanzo", "saludable;vegetariano"),
 ("tacos_pastor.jpg", "Taquería El Nopal", "Tacos al Pastor", "tacos", "Tacos mexicanos", "mexicano;cerdo"),
 ("nachos_supremos.jpg", "Taquería El Nopal", "Nachos Supremos", "nachos", "Nachos con queso y guacamole", "mexicano;queso"),
 ("burrito_res.jpg", "Taquería El Nopal", "Burrito de Res", "breakfast_burrito", "Burrito relleno", "mexicano;carne"),
 ("churros.jpg", "Taquería El Nopal", "Churros con Chocolate", "churros", "Churros con azúcar", "postre;frito;vegetariano"),
 ("torta_chocolate.jpg", "Dulce Nevado", "Torta de Chocolate", "chocolate_cake", "Porción de torta de chocolate", "postre;chocolate"),
 ("cheesecake_maracuya.jpg", "Dulce Nevado", "Cheesecake de Maracuyá", "cheesecake", "Porción de cheesecake", "postre;queso"),
 ("helado_cafe.jpg", "Dulce Nevado", "Helado de Café", "ice_cream", "Helado en copa", "postre;helado;café"),
 ("waffle_frutos_rojos.jpg", "Dulce Nevado", "Waffle con Frutos Rojos", "waffles", "Waffle con frutas", "postre;frutas"),
 ("alitas_bbq.jpg", "Pollo Crocante del Ruiz", "Alitas BBQ", "chicken_wings", "Alitas de pollo en salsa", "pollo;alitas"),
 ("alitas_picantes.jpg", "Pollo Crocante del Ruiz", "Alitas Picantes", "chicken_wings", "Alitas de pollo picantes", "pollo;alitas;picante"),
]


# 20 preguntas de prueba con su respuesta correcta (ground truth). Cada respuesta
# se puede comprobar en los documentos generados arriba.
# (tipo, pregunta, respuesta esperada)
PREGUNTAS = [
 ("promocion", "¿Qué promoción tiene Burger Volcán los martes y en qué sede aplica?",
  "Burger Volcán tiene un 2×1 en hamburguesas los martes, en la Hamburguesa Clásica y la Hamburguesa Volcán Doble (50 % de descuento en cada unidad). Es válido solo en la Sede Cable y no es acumulable con otras promociones."),
 ("promocion", "¿Qué descuento hay en la Pizzería Nonna Lucía los jueves?",
  "Los jueves hay 20 % de descuento en la Lasaña Boloñesa y el Espagueti Carbonara, en las sedes Palermo y Milán."),
 ("promocion", "¿Dónde y qué día puedo pedir alitas al 2×1?",
  "En Pollo Crocante del Ruiz, los lunes, solo en la Sede Cuba de Pereira: las Alitas BBQ y las Alitas Picantes van al 2×1 (50 % de descuento en cada orden)."),
 ("promocion", "¿Qué descuento tienen los tacos en la Taquería El Nopal y qué día aplica?",
  "Los jueves hay $5.000 de descuento en cada orden de Tacos al Pastor o de Tacos de Coliflor."),
 ("promocion", "¿La promoción de la bandeja paisa aplica en todas las sedes de Sabor Paisa Express?",
  "No. El 15 % de descuento en la Bandeja Paisa de los lunes es válido solo en la Sede Chipre."),
 ("descripcion", "¿El Pad Thai de Wok Bambú es apto para alguien alérgico al maní?",
  "No. El Pad Thai de Pollo lleva maní triturado."),
 ("descripcion", "¿La carbonara de Nonna Lucía lleva crema de leche?",
  "No. El Espagueti Carbonara sigue la receta romana, sin crema de leche: lleva tocineta, yema de huevo, parmesano y pimienta negra."),
 ("descripcion", "¿Qué platos veganos ofrece Verde Vivo?",
  "El Bowl Vegano de Tofu y el Brownie Vegano, que no tienen ningún ingrediente de origen animal."),
 ("descripcion", "¿Qué tan picantes son los tacos de coliflor?",
  "Los Tacos de Coliflor llevan salsa de chile chipotle de picante alto."),
 ("descripcion", "¿Con qué se acompaña el pollo asado de Pollo Crocante del Ruiz?",
  "El Pollo Asado Entero se asa al carbón y viene con papas saladas, arepas y ensalada."),
 ("precio", "¿Cuánto cuesta la Hamburguesa Volcán Doble en cada sede?",
  "Cuesta $28.900 en la Sede Cable y $27.900 en la Sede Centro."),
 ("precio", "¿Cuánto vale la Pizza Cuatro Quesos?",
  "Vale $39.000 en la Sede Palermo y $40.000 en la Sede Milán."),
 ("precio", "¿Qué postre de Dulce Nevado cuesta menos de $10.000?",
  "Las Obleas con Arequipe, a $8.000 en las dos sedes."),
 ("precio", "¿Cuál es el plato más económico de Sabor Paisa Express?",
  "La Mazamorra con Bocadillo, a $7.000 en las dos sedes."),
 ("hibrida", "Vivo en Chipre, ¿qué restaurantes me llevan domicilio y cuál es el envío más barato?",
  "Llevan domicilio a Chipre: Burger Volcán (Sede Cable, $6.500), Sabor Paisa Express (Sede Centro, $4.500, y Sede Chipre, $3.000), Dulce Nevado (Sede Chipre, $3.000) y Pollo Crocante del Ruiz (Sede Centro, $4.500). Los envíos más baratos son de $3.000: Sabor Paisa Express Sede Chipre y Dulce Nevado Sede Chipre."),
 ("hibrida", "Quiero algo vegetariano y picante con entrega en La Enea, ¿qué me recomiendan?",
  "Los Tacos de Coliflor de la Taquería El Nopal (Sede La Enea): son vegetarianos, llevan salsa de chipotle de picante alto, cuestan $20.000 y el envío a La Enea vale $3.000, con 20 minutos estimados."),
 ("hibrida", "¿Qué plato asiático lleva maní y cuánto cuesta el envío a Laureles?",
  "El Pad Thai de Pollo de Wok Bambú ($29.000) lleva maní. Wok Bambú (Sede Cable) envía a Laureles por $4.500, en unos 30 minutos."),
 ("general", "¿Cómo se calcula el costo de envío en DomiSmart?",
  "Depende de la sede que prepara el pedido y de la zona de entrega; una misma zona puede tener costos distintos según la sede, y el costo queda fijo al hacer el pedido."),
 ("general", "¿Se pueden acumular dos promociones en el mismo plato?",
  "No. Cada plato admite como máximo una promoción, que debe estar vigente el día del pedido y valer en la sede que lo prepara."),
 ("general", "¿Qué restaurante tiene sedes en Pereira?",
  "Pollo Crocante del Ruiz, con la Sede Cuba en Pereira (además de su Sede Centro en Manizales)."),
]

DIAS = {1: "lunes", 2: "martes", 3: "miércoles", 4: "jueves", 5: "viernes", 6: "sábado", 7: "domingo"}


def q(s):
    return "NULL" if s is None else "'" + str(s).replace("'", "''") + "'"


def pesos(v):
    return "$" + f"{int(v):,}".replace(",", ".")


def rid(r):
    return f"(SELECT id_restaurante FROM restaurantes WHERE nombre = {q(r)})"


def sid(r, s):
    return f"(SELECT id_sede FROM sedes WHERE nombre = {q(s)} AND id_restaurante = {rid(r)})"


def pid(r, p):
    return f"(SELECT id_plato FROM platos WHERE nombre = {q(p)} AND id_restaurante = {rid(r)})"


def zid(ciudad, z):
    return (f"(SELECT id_zona FROM zonas_cobertura WHERE nombre = {q(z)} AND id_ciudad = "
            f"(SELECT id_ciudad FROM ciudades WHERE nombre = {q(ciudad)}))")


def cid(c):
    return f"(SELECT id_ciudad FROM ciudades WHERE nombre = {q(c)})"


def promoid(r, t):
    return f"(SELECT id_promocion FROM promociones WHERE titulo = {q(t)} AND id_restaurante = {rid(r)})"


# ------------------------------------------------------------------ documentos
def doc_menu(r):
    agot = set(r["agotados"])
    lineas = [f"{r['resumen']}", ""]
    for cat in CATEGORIAS:
        ps = [p for p in r["platos"] if p[1] == cat]
        if not ps:
            continue
        lineas.append(cat.upper())
        for nombre, _, desc, veg, _, precios in ps:
            ps_txt = " y ".join(f"{pesos(v)} en la {s}" for s, v in precios.items())
            extra = " (vegetariano)" if veg else ""
            line = f"{nombre}{extra}: {desc} Precio: {ps_txt}."
            no = [s for (s, p) in agot if p == nombre]
            if no:
                line += " Agotado temporalmente en la " + ", ".join(no) + "."
            lineas.append(line)
        lineas.append("")
    return "\n".join(lineas).strip()


def doc_descripcion(r):
    partes = [r["historia"], ""]
    for s, ciudad, dire, ap, ci, zonas in r["sedes"]:
        zs = ", ".join(z[0] for z in zonas)
        partes.append(f"La {s} queda en {dire}, en {ciudad}. Atiende de {ap} a {ci} y lleva domicilios a las zonas {zs}.")
    return "\n".join(partes).strip()


def doc_promos(r):
    partes = []
    for t, cond, tipo, val, ini, fin, dia, platos, sedes in r["promos"]:
        partes.append("")
        partes.append(f"{t}. {cond} Vigencia: del {ini} al {fin}.")
    return "\n".join(partes).strip()


def doc_cobertura():
    lineas = ["Esta guía indica qué sedes llevan domicilios a cada zona, con el costo de envío y el tiempo estimado de entrega.", ""]
    for ciudad, (_, zonas) in CIUDADES.items():
        for z in zonas:
            frases = []
            for r in R:
                for s, c, _, _, _, zs in r["sedes"]:
                    for zn, costo, mins in zs:
                        if c == ciudad and zn == z:
                            frases.append(f"A la zona {z} ({ciudad}) lleva domicilio {r['nombre']} desde la {s}: envío {pesos(costo)}, {mins} minutos.")
            if frases:
                lineas.append(" ".join(frases))
    return "\n".join(lineas)


def doc_alergenos():
    lineas = ["Esta guía lista los platos que contienen los alérgenos más comunes. Ante una alergia severa, confirme siempre con el restaurante.", ""]
    grupos = {"maní": ["maní"], "mariscos (camarón)": ["camarón"], "soya": ["salsa de soya", "tofu", "edamame"],
              "ajonjolí": ["ajonjolí"], "huevo": ["huevo"],
              "lácteos": ["queso cheddar", "queso mozzarella", "queso parmesano", "queso azul", "queso campesino",
                          "quesito antioqueño", "queso oaxaca", "queso crema", "leche", "crema de leche",
                          "crema chantilly", "helado de vainilla", "mascarpone", "yogur"],
              "gluten (trigo)": ["pan brioche", "pan integral", "harina de trigo", "pasta", "tortilla de harina",
                                 "fideos", "crutones", "galleta", "bizcocho"]}
    for g, ings in grupos.items():
        frases = []
        for r in R:
            ps = [nombre for nombre, _, _, _, ingr, _ in r["platos"] if any(i.lstrip("*") in ings for i in ingr)]
            if ps:
                frases.append(f"En {r['nombre']} contienen {g}: " + ", ".join(ps) + ".")
        lineas.append(" ".join(frases))
    return "\n".join(lineas)


FAQ = """DomiSmart es un asistente que ayuda a encontrar comida a domicilio en Manizales y Pereira. Las respuestas se basan únicamente en el catálogo registrado de restaurantes, sedes, platos y promociones.

¿Cómo se calcula el costo de envío? El costo de envío depende de la sede que prepara el pedido y de la zona de entrega. Una misma zona puede tener costos distintos según la sede. El costo queda fijo en el momento de hacer el pedido.

¿Cuánto tarda un domicilio? Cada sede informa un tiempo estimado por zona, entre 20 y 45 minutos. Es una estimación y puede variar con el clima o el tráfico.

¿Puedo pedir de una sede que no cubre mi zona? No. Un pedido solo se puede crear desde una sede que tenga cobertura en la zona de entrega.

¿Las promociones se pueden acumular? No. Cada plato admite como máximo una promoción, y la promoción debe estar vigente el día del pedido y valer en la sede que lo prepara.

¿El precio puede cambiar después de pedir? No. El precio de cada plato queda guardado en el pedido con el valor vigente en el momento de la compra, aunque el restaurante lo cambie después.

¿Cómo sé si un plato es vegetariano? Los platos vegetarianos están marcados en cada menú con la palabra vegetariano. Los platos veganos lo indican en su descripción."""


def main():
    out = ["-- Datos de prueba de DomiSmart. TODOS FICTICIOS (restaurantes, precios, personas).",
           "-- Generado por datos/generar_semilla.py. Ejecutar DESPUÉS de schema.sql.", "BEGIN;", ""]
    w = out.append

    for ciudad, (depto, zonas) in CIUDADES.items():
        w(f"INSERT INTO ciudades (nombre, departamento) VALUES ({q(ciudad)}, {q(depto)});")
        for z in zonas:
            w(f"INSERT INTO zonas_cobertura (id_ciudad, nombre) VALUES ({cid(ciudad)}, {q(z)});")
    for c in CATEGORIAS:
        w(f"INSERT INTO categorias_plato (nombre) VALUES ({q(c)});")
    for n, e, rol in USUARIOS:
        w(f"INSERT INTO usuarios (nombre, email, rol) VALUES ({q(n)}, {q(e)}, {q(rol)});")

    ingredientes = sorted({i.lstrip("*") for r in R for p in r["platos"] for i in p[4]})
    for i in ingredientes:
        w(f"INSERT INTO ingredientes (nombre, es_alergeno) VALUES ({q(i)}, {'TRUE' if i in ALERGENOS else 'FALSE'});")
    w("")

    for r in R:
        w(f"-- {r['nombre']}")
        w(f"INSERT INTO restaurantes (nombre, tipo_cocina, descripcion) VALUES ({q(r['nombre'])}, {q(r['cocina'])}, {q(r['resumen'])});")
        for s, ciudad, dire, ap, ci, zonas in r["sedes"]:
            w(f"INSERT INTO sedes (id_restaurante, id_ciudad, nombre, direccion, hora_apertura, hora_cierre) VALUES "
              f"({rid(r['nombre'])}, {cid(ciudad)}, {q(s)}, {q(dire)}, {q(ap)}, {q(ci)});")
            for z, costo, mins in zonas:
                w(f"INSERT INTO sede_zonas (id_sede, id_zona, id_ciudad, costo_envio, tiempo_estimado) VALUES "
                  f"({sid(r['nombre'], s)}, {zid(ciudad, z)}, {cid(ciudad)}, {costo}, {mins});")
        for nombre, cat, desc, veg, ingr, precios in r["platos"]:
            w(f"INSERT INTO platos (id_restaurante, id_categoria, nombre, descripcion, es_vegetariano) VALUES "
              f"({rid(r['nombre'])}, (SELECT id_categoria FROM categorias_plato WHERE nombre = {q(cat)}), {q(nombre)}, {q(desc)}, {'TRUE' if veg else 'FALSE'});")
            for i in ingr:
                w(f"INSERT INTO plato_ingredientes (id_plato, id_ingrediente, es_opcional) VALUES "
                  f"({pid(r['nombre'], nombre)}, (SELECT id_ingrediente FROM ingredientes WHERE nombre = {q(i.lstrip('*'))}), {'TRUE' if i.startswith('*') else 'FALSE'});")
            for s, precio in precios.items():
                disp = "FALSE" if (s, nombre) in r["agotados"] else "TRUE"
                w(f"INSERT INTO oferta_platos (id_sede, id_plato, id_restaurante, precio, disponible) VALUES "
                  f"({sid(r['nombre'], s)}, {pid(r['nombre'], nombre)}, {rid(r['nombre'])}, {precio}, {disp});")
        for t, cond, tipo, val, ini, fin, dia, platos, sedes in r["promos"]:
            w(f"INSERT INTO promociones (id_restaurante, titulo, condiciones, tipo_descuento, valor_descuento, fecha_inicio, fecha_fin, dia_semana) VALUES "
              f"({rid(r['nombre'])}, {q(t)}, {q(cond)}, {q(tipo)}, {val}, {q(ini)}, {q(fin)}, {'NULL' if dia is None else dia});")
            for p in platos:
                w(f"INSERT INTO promocion_platos (id_promocion, id_plato, id_restaurante) VALUES "
                  f"({promoid(r['nombre'], t)}, {pid(r['nombre'], p)}, {rid(r['nombre'])});")
            for s in sedes:
                w(f"INSERT INTO promocion_sedes (id_promocion, id_sede, id_restaurante) VALUES "
                  f"({promoid(r['nombre'], t)}, {sid(r['nombre'], s)}, {rid(r['nombre'])});")
        w("")

    # Documentos
    docs = []
    for r in R:
        docs.append((r["nombre"], f"Menú de {r['nombre']}", "menu", doc_menu(r)))
        docs.append((r["nombre"], f"{r['nombre']}: quiénes somos y sedes", "descripcion", doc_descripcion(r)))
        if r["promos"]:
            docs.append((r["nombre"], f"Promociones de {r['nombre']}", "promocion", doc_promos(r)))
    docs.append((None, "Preguntas frecuentes de DomiSmart", "faq", FAQ))
    docs.append((None, "Cobertura de domicilios por zona", "faq", doc_cobertura()))
    docs.append((None, "Guía de alérgenos de DomiSmart", "faq", doc_alergenos()))
    w("-- Documentos (generados desde los mismos datos: texto y tablas no se contradicen)")
    os.makedirs(os.path.join(AQUI, "documentos"), exist_ok=True)
    for i, (rest, titulo, tipo, texto) in enumerate(docs, 1):
        r_sql = "NULL" if rest is None else rid(rest)
        w(f"INSERT INTO documentos (id_restaurante, titulo, tipo_documento, idioma, fecha, fuente, licencia, contenido_texto) VALUES "
          f"({r_sql}, {q(titulo)}, {q(tipo)}, 'es', {q(FECHA_DOCS)}, {q(FUENTE)}, {q(LICENCIA)}, {q(texto)});")
        with open(os.path.join(AQUI, "documentos", f"{i:02d}_{tipo}.txt"), "w", encoding="utf-8") as f:
            f.write(titulo + "\n\n" + texto + "\n")
    w("")

    # Pedidos (transacciones). El precio y el descuento los pone el trigger.
    w("-- Pedidos: precio_unitario, descuento y costo de envío los copia la base (precio histórico)")
    for email, rest, sede, zona, fecha, dire, estado, items in PEDIDOS:
        ciudad = next(c for s, c, *_ in next(x for x in R if x["nombre"] == rest)["sedes"] if s == sede)
        w(f"INSERT INTO pedidos (id_usuario, id_sede, id_zona, fecha, direccion_entrega, estado) VALUES "
          f"((SELECT id_usuario FROM usuarios WHERE email = {q(email)}), {sid(rest, sede)}, {zid(ciudad, zona)}, {q(fecha)}, {q(dire)}, {q(estado)});")
        for plato, cant, promo in items:
            p_sql = "NULL" if promo is None else promoid(rest, promo)
            w(f"INSERT INTO detalle_pedido (id_pedido, id_plato, id_sede, cantidad, id_promocion) VALUES "
              f"((SELECT MAX(id_pedido) FROM pedidos), {pid(rest, plato)}, {sid(rest, sede)}, {cant}, {p_sql});")
    w("")
    w("-- Conjunto de prueba: 20 preguntas con su respuesta correcta (ground truth)")
    for tipo, texto, resp in PREGUNTAS:
        w(f"INSERT INTO preguntas (texto, respuesta_esperada, tipo, es_conjunto_prueba) VALUES ({q(texto)}, {q(resp)}, {q(tipo)}, TRUE);")
    w("")
    w("COMMIT;")

    with open(os.path.join(AQUI, "semilla.sql"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    with open(os.path.join(AQUI, "imagenes.csv"), "w", encoding="utf-8", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["archivo", "restaurante", "plato", "clase_food101", "descripcion", "etiquetas"])
        cw.writerows(IMAGENES)
    with open(os.path.join(AQUI, "preguntas.csv"), "w", encoding="utf-8", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["tipo", "pregunta", "respuesta_esperada"])
        cw.writerows(PREGUNTAS)
    print(f"semilla.sql: {len(docs)} documentos, {sum(len(r['platos']) for r in R)} platos, "
          f"{len(PEDIDOS)} pedidos · imagenes.csv: {len(IMAGENES)} imágenes")


if __name__ == "__main__":
    main()
