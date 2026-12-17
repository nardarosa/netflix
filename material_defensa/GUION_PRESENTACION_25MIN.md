# Guion de presentación (25 minutos, 3 integrantes)

Pregunta que respondemos: **¿Dónde debería invertir Netflix en producción internacional y cómo asegurar que esos
títulos se descubran?**

Todos los números salen de `output/reports/` y coinciden con `HALLAZGOS_Y_DECISION.md`. Si alguien pregunta "¿de
dónde sale?", la respuesta es siempre un archivo concreto de esa carpeta.

---

## 1. Resumen de tiempos y reparto

| # | Inicio – Fin | Duración | Tema | Quién habla |
| :---: | :---: | :---: | :--- | :--- |
| 1 | 00:00 – 02:30 | 2 min 30 s | Apertura, pregunta y respuesta corta | Participante 1 |
| 2 | 02:30 – 05:30 | 3 min 00 s | Datos y cómo los preparamos | Participante 1 |
| 3 | 05:30 – 09:30 | 4 min 00 s | Tres tendencias del mercado | Participante 2 |
| 4 | 09:30 – 12:30 | 3 min 00 s | Dónde invertir: hubs y ranking de países | Participante 2 |
| 5 | 12:30 – 15:30 | 3 min 00 s | Modelos de machine learning | Participante 3 |
| 6 | 15:30 – 17:30 | 2 min 00 s | Propuesta de contenido | Participante 3 |
| 7 | 17:30 – 20:20 | 2 min 50 s | Recomendador: cómo asegurar el descubrimiento | Participante 1 |
| 8 | 20:20 – 23:40 | 3 min 20 s | Demo en vivo de la app | Participante 3 (con P1 en el teclado) |
| 9 | 23:40 – 25:00 | 1 min 20 s | Limitaciones y cierre | Participante 2 |
| | | **25 min 00 s** | | |

**Carga por persona:** Participante 1 = 2:30 + 3:00 + 2:50 = **8 min 20 s**. Participante 2 = 4:00 + 3:00 + 1:20 =
**8 min 20 s**. Participante 3 = 3:00 + 2:00 + 3:20 = **8 min 20 s**.

---

## 2. Guion bloque por bloque

### Bloque 1 · 00:00 – 02:30 | 2 min 30 s
**Quién habla:** Participante 1
**Apoyo visual:** Diapositiva 1 (portada con la pregunta central). Al minuto, diapositiva 2 con la respuesta corta en
tres renglones: *Dónde · Qué · Cómo se descubre*.

**Guion:**
> Buenas. Netflix produce cada vez más contenido fuera de Estados Unidos, y producir afuera es caro y arriesgado.
> Nosotros nos hicimos una pregunta concreta: ¿dónde conviene invertir en producción internacional y cómo hacemos
> para que esos títulos después se descubran?
>
> Les adelantamos la respuesta y en los próximos minutos les mostramos de dónde sale cada número.
>
> **Dónde:** Corea del Sur como hub principal. Es primera tanto en nuestro análisis descriptivo como en el modelo
> de machine learning, y en los datos de prueba es el país donde más títulos fueron a la vez exitosos e
> internacionales: 35,4 %. Como segunda línea, Japón, India, Turquía y España. Y para co-producciones de bajo
> costo: Brasil, México y Colombia.
>
> **Qué:** series de crimen y drama, con equipos que ya exportaron obras antes, y localizadas en al menos cuatro
> idiomas desde el estreno.
>
> **Cómo se descubren:** con un recomendador híbrido que, en una comparación justa con usuarios reales, acierta
> 2,25 veces más que recomendar "lo más popular".
>
> Todo el análisis excluye a Estados Unidos: la pregunta es sobre producción internacional.

**Transición:** "Para llegar a esto primero tuvimos que ordenar muchos datos. Les cuento cómo."

---

### Bloque 2 · 02:30 – 05:30 | 3 min 00 s
**Quién habla:** Participante 1
**Apoyo visual:** Diapositiva 3 con las fuentes (IMDb, Top 10 de Netflix, TMDB, Wikidata, MovieLens; lista de
`DATOS.md`). Diapositiva 4 con la cascada de filtros. Diapositiva 5 con la tabla de memoria de
`mem_profile_report.json`.

**Guion:**
> Cruzamos cinco fuentes principales. IMDb nos da títulos, ratings, crew y las regiones e idiomas donde se registró
> cada obra. El Top 10 oficial de Netflix nos da horas vistas reales entre julio de 2021 y octubre de 2023. TMDB y
> Wikidata nos dan el país de producción verificado y presupuestos reales. Y MovieLens nos da calificaciones de
> usuarios reales, que usamos para el recomendador.
>
> Partimos de 1.130.064 títulos. Nos quedamos con 132.887 que tienen al menos 100 votos, después con 83.836
> internacionales, 39.608 que usa la app y 35.967 para los modelos, del período 2015 a 2023. En cada paso
> mostramos cuántas filas perdimos, para que no haya filtros escondidos.
>
> Trabajar con esto en una notebook exige cuidar la memoria. Pasamos todo a Parquet, un formato por columnas, y lo
> consultamos con DuckDB. Y medimos: leer la tabla de títulos completa, con los tipos por defecto, ocupa 282 MB.
> Leyendo solo las cuatro columnas que necesitamos, con tipos chicos, ocupa 3,1 MB. Con los ratings, filtrar al
> leer baja de 122 a 27 MB.
>
> Dos cuidados más. Verificamos que los cruces no duplicaran filas: la tabla maestra tiene 132.887 filas y 132.887
> identificadores distintos. Y usamos un rating bayesiano, para que una obra con 50 votos de 9,5 no le gane a otra
> con 50.000 votos de 8,4.

**Transición:** "Con los datos limpios, Participante 2 les cuenta qué está pasando en el mercado."

---

### Bloque 3 · 05:30 – 09:30 | 4 min 00 s
**Quién habla:** Participante 2
**Apoyo visual:** Diapositiva 6 con la tabla de eras (Tendencia 1, de `historical_trends_report.md`). Diapositiva 7
con la asociación de localización (Tendencia 2). Diapositiva 8 con la tabla de costo por hora (Tendencia 3).

**Guion:**
> Encontramos tres tendencias, y cada una viene con una recomendación.
>
> **Tendencia uno: el contenido no anglosajón ganó alcance en la era del streaming.** En la era de suscripción
> global, de 2017 a 2024, un título no anglosajón llega a una mediana de 11 regiones, y el 82,67 % llega a cinco
> regiones o más. La brecha con el contenido anglo bajó de 25,1 puntos en la época del VHS a 12,9 hoy. Y en el Top
> 10 de Netflix el contenido no anglo ya ocupa más lugares: 1.547 títulos contra 1.121, aunque todavía con menos
> horas, 27.017 millones contra 38.983 millones.
> Recomendación: seguir moviendo producción hacia originales no anglosajones.
>
> **Tendencia dos: la localización en varios idiomas va de la mano de mucho más alcance.** Comparamos títulos
> parecidos en todo lo que se sabe antes del estreno: mismo país, género, lustro, formato, duración y reputación del
> director. Los que tienen cuatro idiomas o más aparecen en 12,25 regiones más, con un intervalo de 11,74 a 12,76.
> Son 8.257 títulos localizados contra 28.940 controles.
> Esto es una asociación, no un efecto causal: idiomas y regiones salen de la misma fuente, y puede haber factores
> que no medimos, como el marketing.
> Recomendación: presupuestar doblaje y subtítulos en al menos cuatro idiomas desde el estreno.
>
> **Tendencia tres: el costo por hora vista varía muchísimo entre países.** Con presupuestos reales en dólares de
> 2024, Colombia rinde 51,9 millones de horas del Top 10 por cada millón invertido; España, 10,6; Brasil, 10,3;
> Corea, 4,9. Ojo: Colombia tiene solo 12 películas con presupuesto conocido.
> Recomendación: combinar un hub premium con co-producciones de bajo costo en América Latina.

**Transición:** "Ahora, ¿qué países concretamente?"

---

### Bloque 4 · 09:30 – 12:30 | 3 min 00 s
**Quién habla:** Participante 2
**Apoyo visual:** Diapositiva 9 con la matriz de hubs (Corea destacada). Diapositiva 10 con la tabla del ranking ML
de países (top 8) y la **Figura 8** (`output/figures/8_contraste_inversion_paises_test_vs_realidad.png`).

**Guion:**
> Lo miramos con dos lentes independientes.
>
> La primera es descriptiva. Corea del Sur tiene 955 títulos, un rating bayesiano 0,37 puntos arriba del promedio,
> casi seis regiones más de alcance, 213 títulos en el Top 10 y 9.662 millones de horas. Es el único país grande que
> supera el promedio en calidad **y** en alcance al mismo tiempo. Y si miramos solo 2021-2024, el período con Top 10
> oficial, el ranking casi no cambia: la correlación es 0,934 y el top 3 sigue siendo Corea, España y Francia.
>
> La segunda lente es un modelo que **no sabe** de qué país es cada título: le sacamos esa información para que no
> memorice países. Aun así, pone a Corea primera, con 76,4 sobre 100, seguida por Japón, India, Reino Unido y
> Turquía. Y lo más importante: este ranking se parece a lo que realmente pasó en datos que el modelo nunca vio. La
> correlación entre ranking predicho y real es 0,693.
>
> Un detalle que preguntan siempre: España queda decimosexta en el modelo, pero es segunda en horas vistas. No es
> una contradicción: el modelo mide probabilidad de éxito por título, y España gana por volumen de audiencia. Por
> eso la mantenemos en la segunda línea por horas, no por el modelo.

**Transición:** "Participante 3 les explica cómo funciona ese modelo y cuánto podemos confiar en él."

---

### Bloque 5 · 12:30 – 15:30 | 3 min 00 s
**Quién habla:** Participante 3
**Apoyo visual:** Diapositiva 11 con la tabla de 5 modelos en validación cruzada. Diapositiva 12 con la tabla
"Baseline vs. campeón en test" y la **Figura 7** (calibración). Diapositiva 13 con los factores SHAP principales.

**Guion:**
> Entrenamos dos modelos con información que un productor tiene **antes** de aprobar un proyecto: género, formato,
> duración, presupuesto y, sobre todo, el historial previo del director, el guionista y el elenco. El primero predice
> si el título va a ser exitoso; el segundo, si se va a internacionalizar.
>
> Separamos los datos en 70 % para entrenar, 15 % para validar y 15 % para el examen final. Comparamos cinco
> algoritmos con validación cruzada de cinco partes y ganó LightGBM en los dos modelos.
>
> Queremos ser honestos con esto: la ventaja sobre la regresión logística, que es el modelo más simple, es chica.
> En el examen final, en el modelo de éxito, las dos empatan en PR-AUC: 0,441 la logística, 0,439 LightGBM.
> LightGBM gana en todo lo demás: ordena un poco mejor y sus probabilidades están mejor calibradas, con un Brier de
> 0,110 contra 0,112. Lo elegimos porque capta combinaciones entre variables sin que tengamos que armarlas a mano, y
> porque fue el mejor en las cinco particiones.
>
> ¿Sirve? El modelo de éxito encuentra los éxitos 2,8 veces mejor que el azar, y se mantiene estable año a año,
> entre 0,44 y 0,50. Y lo que más pesa, según el análisis SHAP, es el historial del equipo: si el director, el
> guionista y el elenco ya exportaron antes.
>
> Una aclaración importante: sacamos una variable que mejoraba las métricas, porque era información del futuro.
> Indicaba si el título tenía otro nombre en otro idioma, algo que solo pasa después de distribuirlo.

**Transición:** "Usamos ese mismo modelo para armar nuestra propuesta concreta."

---

### Bloque 6 · 15:30 – 17:30 | 2 min 00 s
**Quién habla:** Participante 3
**Apoyo visual:** Diapositiva 14 con la tabla de los tres escenarios (A, B, C) de `HALLAZGOS_Y_DECISION.md` §4.

**Guion:**
> Proponemos una serie original coreana de crimen y drama: episodios de 50 minutos, seis millones de dólares por
> temporada y elenco de varios mercados. Elegimos crimen y drama porque son los géneros insignia de los hubs.
>
> Pasamos el mismo proyecto por el simulador con tres equipos distintos.
> Con un equipo que ya exportó obras, la probabilidad de que sea exitosa **e** internacional es 68 %.
> Con un autor reconocido y elenco local, 49,7 %.
> Con un equipo debutante, cae a 20,2 %.
>
> La conclusión de negocio es clara: invertir fuerte cuando el equipo tiene historial. Si el equipo es nuevo,
> conviene co-producir en un mercado de bajo costo en lugar de financiar todo. Estas probabilidades sirven para
> comparar escenarios entre sí, no como promesa de éxito.

**Transición:** "Pero producir un buen título no alcanza: la gente tiene que encontrarlo. Participante 1."

---

### Bloque 7 · 17:30 – 20:20 | 2 min 50 s
**Quién habla:** Participante 1
**Apoyo visual:** Diapositiva 15 con un esquema simple del recomendador (contenido + usuarios parecidos + grafo de
actores → re-ranking → lista diversa). Diapositiva 16 con la tabla del escenario de nicho y el intervalo. La
**Figura 9** (`output/figures/9_curva_pr_auc_recomendador_usuarios.png`) queda de respaldo, por si preguntan por MAP.

**Guion:**
> El recomendador combina cuatro señales: qué tan parecido es el contenido, qué les gustó a usuarios parecidos, con
> qué actores trabajó y qué viste más recientemente. Después, un modelo aprendido ordena la lista final y la
> diversifica para que no sean diez títulos iguales.
>
> Lo evaluamos con usuarios reales de MovieLens: 250 sesiones de 160 usuarios distintos. A cada usuario le
> ocultamos una película que calificó bien y vemos si aparece en el top 10. El modelo que ordena se entrenó con
> otros 98 usuarios: ninguno se repite.
>
> Lo más importante es comparar de forma justa. Las películas ocultas tienen menos de 350.000 votos, así que hacemos
> que todos los modelos elijan entre esos mismos 1.750 títulos. Ahí el híbrido acierta 14,4 % de las veces y la
> popularidad 6,4 %: 2,25 veces más. La mejora es de 8 puntos, con un intervalo de confianza de 2,8 a 13,2 puntos:
> no incluye el cero, así que no es casualidad.
>
> En el catálogo completo el híbrido da 13,6 %, pero ahí la popularidad cae a 0,8 % porque recomienda títulos que
> nunca son el objetivo. Esa comparación no es justa y no la usamos para vender el resultado.
>
> Además, el híbrido muestra el 35 % del catálogo; la popularidad, menos del 1 %. Eso es lo que necesita un título
> internacional nuevo para tener exposición.

**Transición:** "Ahora lo ven funcionando. Participante 3 guía la demo."

---

### Bloque 8 · 20:20 – 23:40 | 3 min 20 s
**Quién habla:** Participante 3 narra; Participante 1 maneja el teclado.
**Apoyo visual:** la app en el navegador (`http://127.0.0.1:8000`), ya abierta antes de empezar. Diapositiva 17
con capturas de pantalla como plan B.

**Flujo exacto de pantallas:**

1. **Inicio → buscador** (≈ 30 s). Escribir `money hest` (con el error de tipeo). La app sugiere la corrección
   ("¿Quisiste decir…?") y muestra coincidencias.
   > "La búsqueda tolera errores de tipeo y muestra solo catálogo internacional."
2. **Ficha de un título coreano → "Más títulos similares"** (≈ 40 s). Abrir un título coreano del resultado o del
   carrusel, darle "me gusta" y volver a Inicio.
   > "Con cada clic o 'me gusta', el perfil aprende y las recomendaciones cambian en el momento."
3. **Grafo de actores** (≈ 20 s). Apretar **Ctrl + D** para abrir el panel de depuración (perfil aprendido, grafo
   de actores y bandit) y tocar **Ampliar** en el grafo para ver el mapa de colaboración de talentos.
   > "Este es el grafo que conecta co-protagonistas: es una de las cuatro señales del recomendador."
4. **Menú "Inversión Global" → ranking de mercados** (≈ 40 s). Mostrar Corea primera en "Ranking de Mercados
   Internacionales" y el mapa.
   > "Este es el ranking que les mostró Participante 2, calculado por el modelo."
5. **Simulador de proyectos** (≈ 70 s). Cargar: Serie de TV · Crimen / Policial · Drama · 50 min · Director
   Consolidado · Guionista Consolidado · Protagonistas con Exportación Previa · presupuesto USD 6.0M · casilla de
   elenco multi-mercado marcada · pitch "serie de crimen y drama sobre una red de corrupción entre dos países".
   Tocar **Predecir con Modelos ML**. Después cambiar director, guionista y elenco a Debutante / Elenco Nuevo y
   predecir de nuevo.
   > "Con el equipo con historial, la probabilidad conjunta da alrededor de 68 %. Con debutantes cae a alrededor de
   > 20 %. Y abajo se ve qué factores la empujan para arriba o para abajo."

**Transición:** "Para cerrar, Participante 2 les cuenta qué no puede decir este análisis."

---

### Bloque 9 · 23:40 – 25:00 | 1 min 20 s
**Quién habla:** Participante 2
**Apoyo visual:** Diapositiva 18 con limitaciones (4 viñetas). Diapositiva 19 con la respuesta final en tres
renglones.

**Guion:**
> Cuatro límites que queremos dejar claros. Uno: "regiones" mide distribución, no audiencia; las horas del Top 10
> sí son audiencia, pero solo cubren 2021 a 2023. Dos: la localización es una asociación, no un efecto causal.
> Tres: los modelos tienen poder predictivo moderado; sirven para ordenar opciones, no para garantizar éxitos.
> Cuatro: MovieLens no son usuarios de Netflix; con datos reales de visualización validaríamos mejor el recomendador.
>
> Con esos límites, nuestra respuesta es: Corea como hub, equipos con historial, localización en cuatro idiomas
> desde el estreno y el recomendador híbrido para que esos títulos lleguen a quien los va a ver. Muchas gracias,
> quedamos a disposición para preguntas.

---

## 3. Checklist de la demo y hoja de datos clave

### Antes de exponer (hacerlo 15 minutos antes)

1. Abrir una terminal en la carpeta del proyecto y verificar que todo pasa:
   ```powershell
   python -m unittest discover -s tests
   ```
   Tiene que decir `Ran 11 tests` y `OK`.
2. Levantar la app:
   ```powershell
   python run_app.py
   ```
   Esperar a que abra el navegador en `http://127.0.0.1:8000`. La primera carga puede tardar unos segundos.
3. Ensayar una vez el flujo de la demo completo, en especial los valores del simulador, y anotar los porcentajes
   que da en esa máquina. Los valores de referencia (68,0 % y 20,2 %) salen del mismo modelo, pero cualquier
   cambio en el pitch o en la duración los mueve un poco.
4. Dejar abiertas las pestañas en el orden de la demo y la diapositiva 17 con capturas, por si falla algo.
5. No cerrar la terminal de `run_app.py` durante la presentación.

### Los 12 números que los tres tienen que saber de memoria

| # | Dato | Valor |
| :---: | :--- | :--- |
| 1 | Recomendador, nicho (comparación justa) | **14,4 % vs. 6,4 % de popularidad (2,25 veces)** |
| 2 | Mejora del híbrido e IC 95 % | **+8,0 p.p., IC [+2,8; +13,2]** |
| 3 | Recomendador, catálogo completo | **13,6 %** (popularidad 0,8 %, comparación injusta) |
| 4 | Evaluación | **250 sesiones de 160 usuarios**; LambdaMART con otros 98 usuarios, 0 compartidos |
| 5 | MAP del híbrido (Figura 9) | **0,0687** (popularidad 0,0104) |
| 6 | Corea en el ranking ML | **#1, 76,4 / 100**; 35,4 % éxito + internacional real en test |
| 7 | Ranking predicho vs. real | **Spearman 0,693** |
| 8 | Corea descriptivo | 955 títulos, 213 en Top 10, **9.662 M de horas** |
| 9 | Localización >= 4 idiomas | **+12,25 regiones**, IC [11,74; 12,76], 2,08x (asociación, no causa) |
| 10 | Tendencia no anglo (2017-2024) | Mediana **11 regiones**, **82,67 %** con >= 5 regiones; 1.547 vs. 1.121 títulos en Top 10 |
| 11 | LR vs. LightGBM, modelo de éxito (test) | PR-AUC 0,441 vs. 0,439 (empate); Brier 0,112 vs. **0,110** |
| 12 | Propuesta (serie coreana crimen/drama) | Equipo con historial **68,0 %** · autor + elenco local 49,7 % · debutante **20,2 %** |

Datos de apoyo, por si preguntan: 1.130.064 títulos iniciales → 35.967 en el corpus ML · `title_basics` 282 MB →
3,1 MB con tipos chicos · Colombia 51,9 M de horas por USD 1 M (solo 12 películas) · tests 11/11 OK.
