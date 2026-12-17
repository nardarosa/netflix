# Localización multi-idioma y alcance regional: asociación ajustada por covariables pre-estreno

## 1. ¿Los títulos con >= 4 idiomas llegan a más regiones que títulos comparables?

- **Datos:** tratamiento `num_idiomas >= 4` y resultado `num_regiones`, ambos de `title.akas` (IMDb). Obras no anglo (sin US/GB) desde 2005.
- **Ajuste:** se comparan títulos dentro del mismo estrato de país, género, lustro, formato, duración y reputación previa del director. No se usa `numVotes` porque se genera después del estreno.
- **Muestra emparejada:** `8,257` títulos con >= 4 idiomas vs. `28,940` controles en los mismos estratos.
- **Diferencia cruda:** `+15.11` regiones. **Diferencia ajustada:** `+12.25` regiones (IC 95%: `[11.74, 12.76]`, `t = 46.91`, p < 0.0001; multiplicador `2.08x`).
- **Cómo leerlo:** es una asociación ajustada, no un efecto causal. Puede haber confusores no observados (presupuesto de marketing, acuerdos de distribución, calidad) y ambas variables salen de la misma fuente.

## 2. Sensibilidad a la ventana del Top 10 de Netflix (2015-2024 vs. 2021-2024)

- **Correlación de Spearman entre rankings:** `0.934`.
- **Top 3 usando solo 2021-2024:** `KR - Corea del Sur, ES - España, FR - Francia`.
