# Guion de presentación (25 minutos, 3 integrantes)

Pregunta que respondemos: **¿Dónde debería invertir Netflix en producción internacional y cómo asegurar que esos
títulos se descubran?**

Todos los números salen de `output/reports/` y de `material_defensa/RESUMEN_NUMEROS_VERIFICADOS.md`, y coinciden con
`HALLAZGOS_Y_DECISION.md`. Si alguien pregunta "¿de dónde sale?", la respuesta es siempre un archivo concreto de esa
carpeta. Este guion **reemplaza por completo** al anterior: cambiaron la comparación del recomendador, la métrica de
costos, las tendencias y varias frases (ver la sección 4, "Frases que ya no se dicen").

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
**Apoyo visual:** portada con la pregunta central. Al minuto, la respuesta corta en tres renglones: *Dónde · Qué ·
Cómo se descubre*.

**Guion:**
> Buenas. Netflix produce cada vez más contenido fuera de Estados Unidos, y producir afuera es caro y arriesgado.
> Nosotros nos hicimos una pregunta concreta: ¿dónde conviene invertir en producción internacional y cómo hacemos
> para que esos títulos después se descubran?
>
> Les adelantamos la respuesta, y en los próximos minutos les mostramos de dónde sale cada número, incluso los que
> no nos favorecen.
>
> **Dónde:** Corea del Sur como hub principal. Es primera en nuestro análisis descriptivo y en el modelo de machine
> learning, y en los datos de prueba es el país donde más títulos fueron a la vez exitosos e internacionales: 35,4 %.
> Como segunda línea, Japón, India, Turquía y España.
>
> **Qué:** una serie de crimen y drama, con un equipo que ya exportó obras antes. Y sobre la localización en varios
> idiomas, ojo: es una pista, una hipótesis que habría que probar con datos reales, no una garantía.
>
> **Cómo se descubren:** con un recomendador híbrido. Lo comparamos con "lo más popular", definido como las películas
> que más usuarios de MovieLens calificaron. En el segmento de nicho empata con esa popularidad. Su ventaja clara es
> otra: recomienda el 35 % del catálogo, mientras que la popularidad repite siempre las mismas películas, menos del 1 %.
>
> Todo el análisis excluye a Estados Unidos: la pregunta es sobre producción internacional.

**Transición:** "Para llegar a esto primero tuvimos que ordenar muchos datos. Les cuento cómo."

---

### Bloque 2 · 02:30 – 05:30 | 3 min 00 s
**Quién habla:** Participante 1
**Apoyo visual:** tabla de fuentes (`DATOS.md`), cascada de filtros (`waterfall_population_report.md`) y tabla de memoria
(`mem_profile_report.json`).

**Guion:**
> Cruzamos cinco fuentes. IMDb nos da títulos, ratings, crew y las regiones e idiomas donde se registró cada obra. El
> Top 10 oficial de Netflix nos da horas vistas reales entre julio de 2021 y octubre de 2023. TMDB y Wikidata nos
> dan el país de producción verificado y presupuestos reales. Y MovieLens nos da calificaciones de usuarios reales,
> que usamos para el recomendador.
>
> Partimos de 1.130.064 títulos. Nos quedamos con 132.887 que tienen al menos 100 votos, después con 83.836
> internacionales, 39.608 que usa la app y 35.967 para los modelos, del período 2015 a 2023. En cada paso mostramos
> cuántas filas perdimos, para que no haya filtros escondidos.
>
> Trabajar con esto en una notebook exige cuidar la memoria. Pasamos todo a Parquet, un formato por columnas, y lo
> consultamos con DuckDB. Y medimos: leer la tabla de títulos completa ocupa 282 MB; leyendo solo las cuatro columnas
> que necesitamos, con tipos chicos, 3,1 MB.
>
> De MovieLens usamos todo `ml-latest-small`, pero solo el 8,11 % de sus calificaciones cae en el catálogo
> internacional. No bajamos la versión completa por su tamaño; es un punto que queda pendiente.
>
> Una advertencia sobre los datos. El Top 10 se une al catálogo por nombre, y a veces dos obras se llaman igual: por
> ejemplo, *Dahmer* de 2022 contra una película de 2002. Lo medimos: las horas mal asignadas son el 0,79 % en el
> análisis de hubs, el 2,65 % sin Estados Unidos y el 5,89 % en todo el catálogo. Y Corea sigue primera. No pudimos
> corregirlo de raíz porque faltan los archivos crudos de IMDb.

**Transición:** "Con los datos limpios, Participante 2 les cuenta qué está pasando en el mercado."

---

### Bloque 3 · 05:30 – 09:30 | 4 min 00 s
**Quién habla:** Participante 2
**Apoyo visual:** tabla de eras (`historical_trends_report.md`), tabla de lugares semanales por año, asociación de
localización (`localization_association_report.md`) y tabla de eficiencia de costos (`financial_and_bias_audit.md`).
Las cifras que no se dicen van en pantalla: mediana de 11 regiones (8 en VHS y DVD), 82,67 % con 5 regiones o más,
brecha de 25,4 p.p. en la era DVD, 1.547 vs. 1.121 títulos distintos, 34,8 % de lugares en 2022, corte el 2023-10-22,
IC [11,74; 12,76] de la localización, 13 de 57 países con muestra válida de costos, Brasil 7,07, Turquía 6,01 y
España 5,17 M de horas por USD 1 M.

**Guion:**
> Encontramos tres tendencias, y cada una viene con una recomendación.
>
> Primero, una aclaración: cuando decimos "no anglo" hablamos de todos los países menos Estados Unidos y Reino Unido.
> O sea que Canadá y Australia cuentan como no anglo.
>
> **Tendencia uno: el contenido no anglosajón ganó alcance con el streaming.** Comparamos cuatro eras, del VHS a la
> suscripción global. La brecha con el contenido anglo para llegar a varias regiones se achicó a la mitad: de 25,1
> puntos en la era del VHS a 12,9 hoy. Y en el Top 10 de Netflix el contenido no anglo gana lugares cada año: de
> 30,0 % en 2021 a 37,4 % en 2023. Pero todavía es minoría y tiene menos horas por título.
>
> **Tendencia dos: la localización en varios idiomas va de la mano de más alcance.** Comparamos títulos parecidos en
> todo lo que se sabe antes del estreno. Los que tienen cuatro idiomas o más aparecen en 12,25 regiones más. Pero
> tomen esto con cautela: idiomas y regiones salen de la misma fuente y se correlacionan en 0,887. Es una
> asociación, no una causa. La tratamos como hipótesis a probar.
>
> **Tendencia tres: el costo por hora vista.** Comparamos película contra película, y solo en los países con
> suficientes películas en el Top 10 y suficientes presupuestos. Polonia es la que más rinde: 8,02 millones de horas
> por millón invertido. Brasil y Turquía también rinden mucho, y Corea queda en 2,21: es cara.
> Recomendación: un hub premium, más co-producciones de películas de bajo costo.

*Cifras habladas en este bloque (máximo 10): 25,1 · 12,9 · 30,0 % · 37,4 % · cuatro idiomas · 12,25 · 0,887 ·
8,02 · 2,21 = 9.*

**Transición:** "Ahora, ¿qué países concretamente?"

---

### Bloque 4 · 09:30 – 12:30 | 3 min 00 s
**Quién habla:** Participante 2
**Apoyo visual:** matriz de hubs (Corea destacada), tabla del ranking de países del modelo (top 8) y la **Figura 8**
(`output/figures/8_contraste_inversion_paises_test_vs_realidad.png`).

**Guion:**
> Miramos los países con dos enfoques que se complementan. No son independientes: los dos usan datos de IMDb y del
> Top 10.
>
> El primero es descriptivo. Corea del Sur tiene 955 títulos, un rating 0,37 puntos arriba del promedio, casi seis
> regiones más de alcance, 213 títulos en el Top 10 y 9.662 millones de horas. Es el país que más supera el promedio
> en las dos cosas a la vez. No es el único que lo supera: Japón, Francia, Dinamarca, Argentina y Bélgica también,
> pero con márgenes mucho menores. Y hay que decirlo: la mayor parte de las horas de Corea son de series. Si miramos
> solo 2021-2024, el ranking casi no cambia: correlación de 0,934, y el top 3 sigue siendo Corea, España y Francia.
>
> El segundo enfoque es un modelo de machine learning que **no recibe el país** de cada título, para que no memorice
> países. Pone a Corea primera, con 76,4 sobre 100, seguida por Japón, India, Reino Unido y Turquía.
>
> Pero el puntaje final no es solo el modelo. Se arma con la probabilidad predicha, el costo de las películas, los
> usuarios de internet del país y un ajuste por el sesgo de IMDb, que sobre-representa a países con más usuarios
> conectados.
>
> Y acá hay dos números que conviene no mezclar. La probabilidad predicha se parece a la realidad de datos que el
> modelo nunca vio: correlación de 0,693. El puntaje final, con esos ajustes de negocio, correlaciona 0,614.
>
> Y un detalle que preguntan siempre: España queda decimosexta en el modelo, pero es segunda en horas vistas. El
> modelo mide probabilidad de éxito por título; España gana por volumen. La mantenemos en segunda línea por horas.

**Transición:** "Participante 3 les explica cómo funciona ese modelo y cuánto podemos confiar en él."

---

### Bloque 5 · 12:30 – 15:30 | 3 min 00 s
**Quién habla:** Participante 3
**Apoyo visual:** tabla de los 5 modelos en validación cruzada, tabla "Baseline vs. campeón en test", **Figura 7**
(calibración) y factores SHAP principales.

**Guion:**
> Entrenamos dos modelos con información que un productor tiene **antes** de aprobar un proyecto: género, formato,
> duración, presupuesto y el historial previo del director, el guionista y el elenco. El primero predice si el título
> será exitoso; el segundo, si se internacionalizará.
>
> Separamos los datos en 70 % para entrenar, 15 % para validar y 15 % para el examen final. Comparamos cinco
> algoritmos con validación cruzada de cinco partes, y LightGBM fue el mejor en promedio en los dos modelos. Decimos
> "en promedio" porque guardamos el promedio y el desvío de las cinco partes, no el resultado de cada una.
>
> Queremos ser honestos: la ventaja sobre la regresión logística, el modelo más simple, es chica. En el examen final,
> en el modelo de éxito, empatan en PR-AUC: 0,441 la logística, 0,439 LightGBM. LightGBM gana en lo demás: ordena un
> poco mejor y sus probabilidades están mejor calibradas, con un Brier de 0,110 contra 0,112. Lo elegimos porque capta
> combinaciones entre variables sin armarlas a mano.
>
> ¿Sirve? El modelo de éxito encuentra los éxitos 2,8 veces mejor que el azar y se mantiene estable año a año, entre
> 0,44 y 0,50.
>
> ¿Qué pesa más? En el modelo de éxito, la **duración**, y después el historial de éxito del elenco y del director. En
> el de internacionalización, la **exportación previa del director y del elenco**. O sea: para llegar lejos importa el
> historial de exportación del equipo.
>
> Una limpieza importante: sacamos una variable que mejoraba las métricas porque era información del futuro. Indicaba
> si el título tenía otro nombre en otro idioma, algo que solo pasa después de distribuirlo.

**Transición:** "Usamos esos modelos para armar nuestra propuesta concreta."

---

### Bloque 6 · 15:30 – 17:30 | 2 min 00 s
**Quién habla:** Participante 3
**Apoyo visual:** tabla de los tres escenarios (A, B, C) de `HALLAZGOS_Y_DECISION.md` §4.

**Guion:**
> Proponemos una serie original de crimen y drama, de episodios de 50 minutos, seis millones de dólares por
> temporada y elenco de varios mercados.
>
> Un punto clave: **Corea surge del análisis de países**, que acabamos de ver. El simulador **no recibe el país**. Solo
> compara perfiles de proyecto y de equipo sobre el mismo proyecto.
>
> Pasamos el mismo proyecto con tres equipos. Con un equipo que ya exportó obras, la probabilidad de que sea exitosa
> **e** internacional es 68,0 %. Con un autor reconocido y elenco local, 49,7 %. Con un equipo debutante, 20,2 %.
>
> La conclusión: invertir fuerte cuando el equipo tiene historial; si es nuevo, conviene co-producir en un mercado de
> bajo costo, como Brasil, Turquía o Polonia. Estas probabilidades sirven para comparar escenarios, no como promesa
> de éxito.

**Transición:** "Pero producir un buen título no alcanza: la gente tiene que encontrarlo. Participante 1."

---

### Bloque 7 · 17:30 – 20:20 | 2 min 50 s
**Quién habla:** Participante 1
**Apoyo visual:** esquema simple del recomendador (contenido + usuarios parecidos + grafo de actores → re-ranking →
lista diversa), la tabla de `recommender_evaluation.md` con los dos escenarios y una lámina con el diseño del A/B test
(`HALLAZGOS_Y_DECISION.md` §5). La **Figura 9**
(`output/figures/9_curva_pr_auc_recomendador_usuarios.png`) queda de respaldo.

**Guion:**
> El recomendador combina cuatro señales: qué tan parecido es el contenido, qué les gustó a usuarios parecidos, con qué
> actores trabajó y qué viste más recientemente. Después un modelo aprendido ordena la lista y la diversifica.
>
> Lo evaluamos con usuarios reales de MovieLens: 250 sesiones de 160 usuarios. A cada uno le ocultamos una película
> que calificó bien y vemos si aparece en su top 10. El modelo que ordena se entrenó con otros 98 usuarios: ninguno se
> repite.
>
> Lo comparamos contra "lo más popular", que significa las películas que más usuarios de MovieLens calificaron.
> En el segmento de nicho, el de menos de 350.000 votos, la popularidad acierta el 15,2 % y el híbrido el 14,4 %. Es
> un **empate**: la diferencia es de menos 0,8 puntos, con un intervalo de menos 6,8 a más 5,2, que incluye el cero.
> En el catálogo completo el híbrido da 13,6 % contra 5,2 %, pero esa comparación lo favorece: las películas ocultas
> nunca son de las más votadas. Por eso tomamos como válida la de nicho, que es un empate. Y si alargamos la lista a
> 100, la popularidad gana: 50,0 % contra 33,6 %.
>
> Entonces, ¿para qué sirve el híbrido? La ventaja que defendemos es la cobertura: recomienda el 35 % del catálogo; la
> popularidad, 0,8 %. Un título nuevo necesita eso para tener exposición. Además supera a los modelos de solo
> géneros, 3,2 %, y de contenido más grafo, 7,2 %. Con más datos de MovieLens esto podría cambiar.
>
> Y algo importante: esta evaluación mira lo que los usuarios hicieron con el sistema anterior, no lo que harían con
> el nuevo. Para eso dejamos diseñado un A/B test. Repartimos cuentas al azar, mitad con el recomendador actual y
> mitad con el híbrido. La métrica principal es la retención a 60 días; también miramos horas vistas y cuántas cuentas
> ven un título internacional recomendado, y cuidamos que no empeoren el tiempo hasta empezar a ver, los abandonos ni
> la diversidad. Como ejemplo hipotético, para detectar medio punto de mejora harían falta unas 55.000 cuentas por
> grupo. Se lanza solo si la retención mejora con un intervalo que no incluye el cero.

**Transición:** "Ahora lo ven funcionando. Participante 3 guía la demo."

---

### Bloque 8 · 20:20 – 23:40 | 3 min 20 s
**Quién habla:** Participante 3 narra; Participante 1 maneja el teclado.
**Apoyo visual:** la app en el navegador (`http://127.0.0.1:8000`), ya abierta antes de empezar. Capturas de pantalla
guardadas como plan B.

**Flujo exacto de pantallas:**

1. **Inicio → buscador** (≈ 30 s). Escribir `money hest` (con el error de tipeo). La app corrige la búsqueda
   ("Mostrando resultados corregidos automáticamente") y muestra coincidencias.
   > "La búsqueda tolera errores de tipeo y muestra solo catálogo internacional."
2. **Ficha de un título coreano → "Más títulos similares"** (≈ 40 s). Abrir un título coreano del resultado o del
   carrusel, **darle "me gusta"** y volver a Inicio.
   > "Con cada clic o 'me gusta', el perfil aprende y las recomendaciones cambian en el momento."
3. **Grafo de actores** (≈ 20 s). **Antes de apretar Ampliar, confirmar que ya se dio "me gusta" a algún título**: sin
   historial, el grafo muestra la red genérica de ejemplo. Apretar **Ctrl + D** para abrir el panel de depuración y
   tocar **Ampliar** para ver el grafo de actores a pantalla completa.
   > "Este es el grafo que conecta co-protagonistas: es una de las cuatro señales del recomendador."
4. **Menú "Inversión Global" → ranking de mercados** (≈ 40 s). Mostrar Corea primera en "Ranking de Mercados
   Internacionales" y el mapa. En el mapa, los países sin muestra suficiente muestran "n/d" en la eficiencia.
   > "Este es el ranking que les mostró Participante 2. Corea sale de acá, del análisis de países."
5. **Simulador de proyectos** (≈ 70 s). Señalar primero la **nota visible "no recibe el país"**. Cargar: Serie de
   TV · Crimen / Policial · Drama · 50 min · Director Consolidado · Guionista Consolidado · Protagonistas con
   Exportación Previa · presupuesto USD 6.0M · casilla de elenco multi-mercado marcada · pitch "serie de crimen y
   drama sobre una red de corrupción entre dos países". Tocar **Predecir con Modelos ML**. Después cambiar director,
   guionista y elenco a Debutante / Elenco Nuevo y predecir de nuevo.
   > "El simulador no recibe el país: compara equipos sobre el mismo proyecto. Con el equipo con historial, la
   > probabilidad conjunta da alrededor de 68 %; con debutantes cae a alrededor de 20 %. Abajo se ve qué factores
   > empujan la predicción."

**Transición:** "Para cerrar, Participante 2 les cuenta qué no puede decir este análisis."

---

### Bloque 9 · 23:40 – 25:00 | 1 min 20 s
**Quién habla:** Participante 2
**Apoyo visual:** limitaciones en viñetas y la respuesta final en tres renglones.

**Guion:**
> Seis límites que queremos dejar claros. Uno: "regiones" mide distribución, no audiencia; las horas del Top 10 sí son
> audiencia, pero llegan solo hasta octubre de 2023, y el cruce por nombre tiene homónimos: 0,79 % de las horas en
> los hubs. Dos: la localización es una asociación, no una causa; idiomas y regiones se correlacionan en 0,887.
> Tres: la eficiencia de costos compara solo películas, y solo en 13 países. Cuatro: el simulador no recibe el país.
> Cinco: los modelos tienen poder predictivo moderado, sirven para ordenar opciones. Seis: usamos MovieLens chico, y
> no son usuarios de Netflix; con la versión completa y datos reales de visualización validaríamos mejor el
> recomendador.
>
> Con esos límites, nuestra respuesta es: Corea como hub, equipos con historial, localización en cuatro idiomas como
> hipótesis a probar, y un recomendador híbrido que le da exposición a todo el catálogo. Muchas gracias, quedamos a
> disposición para preguntas.

---

## 3. Checklist y hoja de datos clave

### Antes de exponer (hacerlo 15 minutos antes)

1. Abrir una terminal en la carpeta del proyecto y verificar que todo pasa:
   ```powershell
   python -m unittest discover -s tests
   ```
   Tiene que decir `Ran 12 tests` y `OK`. En un clon sin las sesiones de MovieLens dice
   `OK (skipped=1)`: se saltea el test de LambdaMART (ver paso 6).
2. Levantar la app:
   ```powershell
   python run_app.py
   ```
   Esperar a que abra el navegador en `http://127.0.0.1:8000`. La primera carga puede tardar unos segundos.
3. Ensayar una vez el flujo de la demo completo, en especial los valores del simulador, y anotar los porcentajes que
   da en esa máquina. Los valores de referencia (68,0 % y 20,2 %) salen del mismo modelo, pero cualquier cambio en el
   pitch o en la duración los mueve un poco.
4. **Dar "me gusta" a algún título coreano antes de apretar "Ampliar"** en el grafo, para no mostrar la red genérica.
5. Verificar que el simulador muestre la nota "no recibe el país" y que no aparezca ninguna línea de "mejor retorno".
6. Si se clonó el repositorio de cero: bajar MovieLens `ml-latest-small` a `data/movielens/` y correr
   `python src/rebuild_directors_countries_and_cf.py --cf-only` (las sesiones por usuario no están en git).
7. Dejar abiertas las pestañas en el orden de la demo y las capturas de pantalla, por si falla algo. No cerrar la
   terminal de `run_app.py` durante la presentación.

### Números definitivos para memorizar

| # | Dato | Valor |
| :---: | :--- | :--- |
| 1 | Corea, éxito + internacional real en test | **35,4 %** (#1 en el ranking ML) |
| 2 | Corea, horas vistas en el Top 10 | **9.662 M de horas** (mayoría series) |
| 3 | Recomendador, nicho (< 350k votos), Recall@10 | híbrido **14,4 %** vs. popularidad MovieLens **15,2 %**: **empate** |
| 4 | Ventaja del híbrido | cobertura **35 %** del catálogo vs. **0,8 %** |
| 5 | Propuesta (serie crimen/drama) | equipo con historial **68 %** vs. debutante **20 %** |
| 6 | Lugares semanales no anglo en el Top 10 | de **30,0 %** (2021) a **37,4 %** (2023) |

### Datos de consulta

| # | Dato | Valor |
| :---: | :--- | :--- |
| 1 | Recomendador, nicho: diferencia | −0,8 p.p., IC [−6,8; +5,2] (incluye el cero) |
| 2 | Recomendador, catálogo completo, Recall@10 | popularidad 5,2 % vs. híbrido 13,6 % (+8,4 p.p., IC [+3,2; +13,6]); **no es victoria**: la comparación favorece al híbrido porque las películas ocultas nunca son de las más votadas. La válida es la de nicho |
| 3 | Recall@100 | popularidad **50,0 %** vs. híbrido **33,6 %** (gana la popularidad) |
| 4 | Híbrido vs. otros modelos (nicho) | supera a solo géneros (3,2 %) y a contenido + grafo (7,2 %) |
| 5 | Evaluación | **250 sesiones de 160 usuarios**; LambdaMART con otros 98 usuarios, 0 compartidos |
| 6 | Uso de MovieLens | todo `ml-latest-small`; solo el **8,11 %** de las calificaciones cae en el catálogo internacional; `ml-latest` completo no se descargó |
| 7 | Corea (ranking ML) | **#1, 76,4 / 100** |
| 8 | Corea (descriptivo) | 955 títulos, **+0,37** calidad, **+5,95** alcance, 213 en Top 10; también superan el promedio Japón, Francia, Dinamarca, Argentina y Bélgica |
| 9 | Spearman | **0,693** (probabilidad predicha vs. realidad) y **0,614** (puntaje final vs. realidad) |
| 10 | Puntaje final de países | probabilidad predicha + costo + usuarios de internet + ajuste por sesgo de IMDb; el modelo no recibe el país |
| 11 | Era no anglo (2017-2024) | mediana **11 regiones**, **82,67 %** con >= 5; 1.547 vs. 1.121 títulos distintos; era DVD (1997-2009) mediana 8, 69,83 % |
| 12 | Lugares semanales no anglo (corte **2023-10-22**) | 30,0 % (2021), **34,8 %** (2022), 37,4 % (2023); "no anglo" = todos menos EE. UU. y Reino Unido (incluye Canadá y Australia) |
| 13 | Localización >= 4 idiomas | **+12,25 regiones**, IC [11,74; 12,76]; correlación idiomas-regiones **0,887** (hipótesis, no causa) |
| 14 | Costos | métrica película contra película válida en **13 de 57** países |
| 15 | Homónimos (horas mal asignadas) | **0,79 %** (hubs, sin EE. UU., desde 2015), **2,65 %** (sin EE. UU.), **5,89 %** (todo el catálogo); Corea sigue #1 |
| 16 | Variables principales | modelo de éxito: **duración**; modelo de internacionalización: **exportación previa del director y del elenco** |
| 17 | LR vs. LightGBM, éxito (test) | PR-AUC 0,441 vs. 0,439 (empate); Brier 0,112 vs. **0,110**; LightGBM "mejor en promedio" en validación cruzada |
| 18 | Propuesta, valores exactos | equipo con historial 68,0 % · autor + elenco local 49,7 % · debutante 20,2 %; el simulador no recibe el país |
| 19 | A/B test (EJEMPLO HIPOTÉTICO) | retención base 90 %, mejora mínima 0,5 puntos, 5 % de significancia, 80 % de potencia → unas 55.000 cuentas por grupo (55.252) |

Datos de apoyo, por si preguntan: 1.130.064 títulos iniciales → 35.967 en el corpus ML · `title_basics` 282 MB → 3,1 MB
con tipos chicos · eficiencia por película válida: Polonia 8,02, Brasil 7,07, Turquía 6,01, España 5,17, Corea 2,21
(M de horas por USD 1 M) · MAP del híbrido 0,0687 vs. 0,0265 de la popularidad de MovieLens · `scikit-learn==1.7.0` ·
tests 12/12 OK.

---

## 4. Frases que ya no se dicen

| No decir | Decir |
| :--- | :--- |
| "Acierta 2,25 veces más que lo más popular" / "multiplica por 2,6x" | "En nicho empata con la popularidad de MovieLens; su ventaja es la cobertura (35 % vs. 0,8 %)." |
| "En el catálogo completo el híbrido gana" | "En el catálogo completo da 13,6 % contra 5,2 %, pero esa comparación lo favorece: las películas ocultas nunca son de las más votadas. La válida es la de nicho, que es un empate." |
| "El contenido no anglo ya ocupa más lugares del Top 10 que el anglo" | "Gana lugares cada año (de 30,0 % a 37,4 %), pero todavía es minoría y tiene menos horas por título." |
| "Corea es el único país grande que supera el promedio en calidad y alcance" | "Es el que más supera el promedio en las dos cosas a la vez (+0,37 y +5,95)." |
| "Dos lentes independientes" | "Dos enfoques que se complementan (comparten datos de IMDb y del Top 10)." |
| "Ganó en las cinco particiones" | "Fue el mejor en promedio en la validación cruzada." |
| "Colombia rinde 51,9 M de horas por millón" | "Descartado: 99,2 % de sus horas son series. La métrica válida es película contra película, en 13 de 57 países." |
| "Del 27 % al 36 % de los lugares del Top 10" | "30,0 % → 34,8 % → 37,4 % de los lugares semanales, con corte el 2023-10-22." |
| "El simulador recomienda un país" / "Mejor retorno: Rumania" | "Corea sale del análisis de países; el simulador no recibe el país." |
| "La localización causa más alcance" | "Va de la mano de más alcance (correlación 0,887); es una hipótesis a probar." |

---

## 5. Si preguntan por versiones anteriores

Estos relatos salieron de los textos hablados. Usarlos solo si alguien pregunta qué cambió.

* **Colombia, 51,9 M de horas por millón (bloque 3).** La primera versión decía que Colombia rendía 51,9 millones de
  horas por millón invertido. Lo descartamos: el 99,2 % de sus horas son de series, que no tienen presupuesto público;
  solo dos de sus películas están en el Top 10 y el costo sale de apenas 12 presupuestos. Ahora comparamos película
  contra película, y solo si el país tiene al menos 10 películas en el Top 10 y 10 presupuestos (cumplen 13 de 57).
* **Rumania como "mejor retorno" (bloques 6 y 8).** El simulador mostraba una línea de "mejor retorno" que terminaba
  en Rumania, pero salía de ordenar países solo por costo, porque la probabilidad era igual para todos. La eliminamos:
  el simulador no recibe el país.
* **Popularidad por votos de IMDb, 6,4 % (bloque 7).** La primera versión comparaba el recomendador contra la
  popularidad por votos de IMDb, que en el nicho daba 6,4 %. Ese número queda solo como referencia: la definición
  correcta de la clase es cuántos usuarios de MovieLens calificaron cada película (15,2 % en el nicho).
