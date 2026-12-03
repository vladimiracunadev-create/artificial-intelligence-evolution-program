# 🌫️ Caso: modelizar riesgo, predecir e incertidumbre

> Caso de estudio transversal. Todos los resultados salen de un **panel sintético** y de
> [`src/ai_evolution/risk.py`](../../src/ai_evolution/risk.py). No son hallazgos sobre
> ningún país ni reproducen la investigación citada.

## 1. Referencia aplicada y qué se toma de ella

M. Valenzuela, *Fragilidad bancaria, riesgo de cola del crecimiento y spread soberano en
economías emergentes* (tesis de magíster, Universidad de Chile, 2026;
[repositorio](https://github.com/mauriciovalenzuela742/Financial-fragility-tail-risk-and-sovereign-spread-in-emerging-economies),
consultado el 2026-12-03). Es **econometría y estadística; no es un sistema de IA**. Esta
ficha se basa en su README, `CITATION.cff` y licencia: no se leyó el PDF de la tesis ni se
ejecutó su código.

| Usado en la tesis, según su README | Añadido por este programa (no está en la tesis según su README) |
|---|---|
| Regresión cuantílica de panel (Growth-at-Risk) | Boosting con pérdida pinball |
| Panel con efectos fijos; errores Driscoll–Kraay; *wild cluster bootstrap* | Random forest y gradient boosting |
| PMG, CCE, variables instrumentales *shift-share* | Intervalo conforme, PSI, importancia por permutación |
| Prerregistro, corrección de Holm, prueba de equivalencia | Calibración, costos de decisión, anomalías |
| Ejercicio de alerta temprana: informa AUROC 0,49 fuera de muestra | Tres tareas sobre datos sintéticos |

El README declara que sus coeficientes son asociaciones, no efectos causales, y que los
datos de proveedores (J.P. Morgan, Bloomberg, V-Lab y otros) conservan sus propios
términos. **Este programa no redistribuye ningún dato ni código de ese repositorio.** La
tesis no se incorpora al catálogo de papers fundacionales.

## 2. Auditoría de competencias existentes

| Competencia | Antes | Brecha detectada |
|---|---|---|
| Probabilidad y creencias (025–031) | Enseñada | No se conectaba con pérdidas predictivas |
| Particiones y backtesting (037, 045) | Enseñada en texto | El laboratorio de 045 era un umbral sin tiempo |
| Regresión (038) | Media y regularización | Sin cuantiles |
| Métricas y calibración (047, 167) | Enseñada en texto | Sin experimento con cambio de prevalencia |
| Ensambles (041), anomalías (044) | Enseñadas | Sin caso donde no ganen |
| Deriva (154), reproducibilidad (149), gobernanza (169) | Enseñadas | Sin ejemplo predictivo común |
| Redes neuronales (parte 04) | Enseñadas | Sin brecha: no se justifican para este caso |

## 3. Matriz de integración

| Clase | Cambio | Temas |
|---|---|---|
| 025 | Ampliación conceptual | aprendizaje probabilístico, tipos de incertidumbre; DaR: distribución y cuantiles |
| 038 | Ampliación, laboratorio `risk_quantile`, notebooks, evaluación | cuantiles, eventos extremos |
| 041 | Ampliación | comparación con estimadores simples |
| 044 | Ampliación | anomalías frente a eventos |
| 045 | Ampliación, laboratorio `risk_point`, notebooks, evaluación | rezagos, generalización temporal y geográfica, fuga, sobreajuste, sensibilidad |
| 047 | Ampliación, laboratorio `risk_tension`, notebooks, evaluación | calibración, extremos, costos |
| 149 | Ampliación | reproducibilidad |
| 154 | Ampliación y evaluación | deriva de datos y de concepto, evaluación en producción |
| 167 | Ampliación y evaluación | interpretación, incertidumbre, robustez |
| 169 | Ampliación y evaluación | automatización de decisiones |

## 4. Datos sintéticos

`synthetic_panel(semilla)`: 8 economías ficticias, 100 trimestres, factor global común.
Variables observables en `t`: spread, fragilidad, riesgo global, deuda y crecimiento
(índices sin unidades). Se supone **sin retardo de publicación ni revisiones**, algo que
casi nunca se cumple con datos macroeconómicos reales. Cortes: entrenamiento con objetivo
≤ 59, validación 60–79, prueba 80–99; el cambio de régimen empieza en la prueba.

## 5. Protocolo experimental

| Campo | A — continuo | B — cuantil extremo | C — tensión |
|---|---|---|---|
| Hipótesis | un ensamble reduce el MAE frente a rezagos lineales | condicionar mejora la cola frente al cuantil histórico | un clasificador anticipa inicios mejor que la cercanía al umbral |
| Objetivo | spread en t+1 | cuantil 5 % del crecimiento en t+1 | spread en t+1 sobre el percentil 85 de train |
| Referencia | persistencia; regresión lineal | cuantil histórico; regresión cuantílica | tasa base; ya en tensión; logística |
| ML | random forest, boosting | boosting cuantílico | random forest |
| Métricas | MAE, RMSE | pinball, cobertura | AUROC, AUPRC, Brier, ECE |
| Incertidumbre | bootstrap por trimestres; intervalo conforme | eventos esperados en cola | nº de positivos en inicios |

Hiperparámetros fijados de antemano: no hay búsqueda. Validación sirve para calibrar el
radio conforme y elegir el umbral de decisión; la prueba no selecciona nada.

## 6. Resultados reproducidos

Obtenidos con Python 3.12. Se repiten con `python lab.py` en las clases 045, 038 y 047.

### Tarea A (semilla 45)

| Modelo | MAE train | MAE validación | MAE prueba | RMSE prueba |
|---|---:|---:|---:|---:|
| persistencia | 0,2796 | 0,3479 | 0,3053 | 0,4408 |
| lineal_con_rezagos | 0,2232 | 0,2687 | 0,4405 | 0,5557 |
| random_forest | 0,2238 | 0,3971 | 0,8794 | 1,1072 |
| gradient_boosting | 0,2318 | 0,3566 | 0,7488 | 0,9582 |
| bosque_sin_poda | 0,1025 | 0,3531 | 0,7949 | 1,0061 |

Hipótesis **rechazada** en esta simulación: el IC 90 % de MAE(boosting) − MAE(lineal) es
[0.2536, 0.366]. En diez semillas de control (1–10), el random forest
tuvo más MAE de prueba que la regresión en todas. Aun así la regresión no es «buena» en
términos absolutos: en varias semillas pierde contra la persistencia.

### Tarea B (semilla 38)

| Modelo | Pinball validación | Cobertura validación | Pinball prueba | Cobertura prueba |
|---|---:|---:|---:|---:|
| cuantil_historico | 0,0867 | 0,025 | 0,1048 | 0,0375 |
| regresion_cuantilica | 0,0706 | 0,0375 | 0,0985 | 0,0063 |
| boosting_cuantilico | 0,0692 | 0,0625 | 0,0969 | 0,0125 |

Evidencia **no concluyente**: sin ganador estable entre semillas y con cobertura de prueba
lejos del 5 % nominal.

### Tarea C (semilla 47)

| Modelo | AUROC prueba | AUPRC prueba | Brier validación | Brier prueba | ECE prueba |
|---|---:|---:|---:|---:|---:|
| tasa_base | 0,5 | 0,5625 | 0,0406 | 0,4142 | 0,41 |
| ya_en_tension | 0,9175 | 0,9144 | 0,0437 | 0,0875 | 0,0875 |
| logistica | 0,9862 | 0,992 | 0,0286 | 0,0912 | 0,1163 |
| random_forest | 0,9833 | 0,9895 | 0,0316 | 0,0983 | 0,1539 |

Inicios de episodio: 78 casos, 11 positivos; AUROC logística
0,9145 frente a 0,8507 de la
cercanía al umbral. **No se declara capacidad de alerta temprana.**

## 7. Por qué algo funciona dentro de muestra y falla fuera

El ajuste aprende la relación del periodo observado. Si cambian los coeficientes, la
prevalencia o el rango de las variables, ni la validación anterior ni el intervalo
calibrado lo anuncian. Un modelo muy flexible además memoriza ruido (compara train y
prueba del bosque sin poda).

## 8. Límites de los experimentos A–C

Un proceso generador diseñado a mano decide en buena parte quién gana: aquí es casi lineal
y eso favorece a la regresión. No hay variables instrumentales, causalidad, retardos de
publicación, búsqueda de hiperparámetros ni datos reales. Los algoritmos son didácticos,
no sustitutos de una biblioteca auditada.

## 9. Debt-at-Risk: predicción distribucional de deuda/PIB

> Experimento **D**, añadido a los tres anteriores. Código en
> [`src/ai_evolution/debt_risk.py`](../../src/ai_evolution/debt_risk.py), motor `risk_debt`.
> Deuda 100 % sintética. **No reproduce la investigación del FMI.**

### 9.1 Definición y lo que no es

`DaR(h) = Q0,95(deuda/PIB en t+h | información disponible en t)`

| Magnitud | Qué es | ¿Se deduce del DaR? |
|---|---|---|
| Percentil 95 de deuda/PIB | un nivel de deuda | es el DaR |
| Brecha P95−P50 | amplitud de la cola superior | es una resta de dos cuantiles |
| Probabilidad de crisis fiscal | probabilidad de un evento definido | no: hay que definir y modelar el evento |
| Probabilidad de incumplimiento soberano | probabilidad de otro evento | no |

### 9.2 Referencia aplicada

Furceri, Giannone, Kisat, Lam y Li (2025), *Debt-at-Risk*, IMF WP/25/86
([página](https://www.imf.org/en/publications/wp/issues/2025/05/05/debt-at-risk-566595),
[DOI 10.5089/9798229010122.001](https://doi.org/10.5089/9798229010122.001), consultado el
2026-12-03 leyendo el texto extraído del PDF; las figuras no se revisaron). Es
**investigación econométrica aplicada**, no un algoritmo de IA, y no forma parte de los
papers fundacionales. La página anuncia código de replicación, pero no se pudo acceder a él.

| Aspecto | Trabajo del FMI | Este programa |
|---|---|---|
| Datos | anuales 1980–2024; regresiones sobre 90 economías | 20 economías ficticias, 70 años simulados |
| Modelo | panel de localización-escala por cuantiles vía momentos, con efectos fijos por país | seis modelos didácticos sin efectos fijos |
| Variables | financieras, políticas y económicas; una por regresión junto a la deuda inicial | cinco variables simuladas, todas juntas |
| Distribución | t sesgada ajustada a cuantiles; densidades combinadas | cuantiles 50, 90 y 95; reordenamiento si se cruzan |
| Horizontes | 1 a 5 años (titular: 3) | 1, 3 y 5 |
| Crisis fiscales | logit, promedio bayesiano de modelos y random forest | no se modelan |

El paper informa para 2027 un DaR global a tres años de 116,6 % del PIB frente a una mediana
de 97,5 %. Esas cifras son suyas y aquí no se verifican ni se reproducen. El random forest
del paper se usa para ordenar predictores de crisis, no para estimar el DaR.

### 9.3 Cómo se relaciona con lo demás

| Enfoque | Variable | Qué estima | Relación con el caso |
|---|---|---|---|
| Growth-at-Risk (Adrian et al.) | crecimiento | cola **inferior** | experimento B |
| Debt-at-Risk (Furceri et al.) | deuda/PIB | cola **superior** | experimento D |
| Spread soberano | precio de financiarse | nivel o cambio del spread | experimento A, con un índice sintético |
| Fragilidad bancaria | estado del sistema bancario | variable explicativa o medida de riesgo | el índice sintético de A–C |
| Modelo estadístico | — | supuestos explícitos, pocos parámetros | persistencia, lineal, cuantílica, localización-escala |
| Modelo de ML | — | forma flexible aprendida de datos | bosque y boosting cuantílicos |

La variable `debt` del panel de los experimentos A–C es un índice sin unidades: **no** es
deuda/PIB y no se reutiliza aquí.

### 9.4 Generador sintético

`debt_panel(semilla, regime_change)`: unidades en % anual o % del PIB. La deuda sigue
`d_t = d_{t−1}(1+r_t)/(1+g_t) − pb_t + sfa_t` (piso de 1). Un factor común mueve las
condiciones financieras; condiciones restrictivas elevan la varianza del crecimiento y la
probabilidad de un salto positivo del ajuste stock-flujo; el balance primario reacciona a la
deuda. Desde el año 52, después de validación, suben tasas y saltos y cae el crecimiento.
Los coeficientes están en el código y son una elección de diseño, no una calibración.

### 9.5 Protocolo

| Campo | Decisión |
|---|---|
| Hipótesis | un modelo flexible reduce la pinball P95 frente a modelos simples |
| Información en t | tasa y condiciones en t; deuda, crecimiento y balance de t−1 (un año de retardo) |
| Objetivo | deuda en t+h; se ajusta el cambio respecto de la última deuda publicada |
| Cortes | entrenamiento: año objetivo ≤ 39; validación: origen > 39 y objetivo ≤ 51; prueba: origen > 51 |
| Referencias | persistencia y lineal de varianza constante, fijadas de antemano |
| Selección | tamaño de hoja (10, 30) y rondas (15, 45) con pinball media de validación |
| Métricas | pinball P50/P90/P95, cobertura, brecha, cruce, grupos de deuda, cola, economías no vistas |

No se simulan revisiones de datos. Las filas se solapan entre horizontes y comparten choques.

### 9.6 Resultados (semilla 45, prueba, h = 3)

| Modelo | Pinball P50 | Pinball P95 | Cobertura P95 | Brecha P95−P50 | Cruce previo |
|---|---:|---:|---:|---:|---:|
| persistencia | 8,75 | 3,85 | 0,70 | 22,3 | 0 % |
| lineal_varianza_constante | 6,69 | 3,94 | 0,66 | 15,8 | 0 % |
| regresion_cuantilica | 7,03 | 3,23 | 0,65 | 17,4 | 0 % |
| localizacion_escala | 6,79 | 2,98 | 0,71 | 18,0 | 0 % |
| bosque_cuantilico | 7,02 | 3,23 | 0,74 | 18,4 | 0 % |
| boosting_cuantilico | 6,97 | 4,09 | 0,62 | 15,1 | 11 % |

Por horizonte, pinball P95 / cobertura del modelo de localización-escala: h=1, 1,28 / 0,86;
h=3, 2,98 / 0,71; h=5, 7,15 / 0,53.

**Régimen (h = 3).** Sin el cambio simulado las coberturas van de 0,85 a 0,89; con él, de
0,62 a 0,74. Incluso sin cambio quedan bajo 0,95.

**Grupos.** En localización-escala la cobertura es 0,75 con deuda baja y 0,67 con deuda alta.

**Extremos.** En el 10 % de mayores aumentos observados, entre 87 % y 100 % de los casos
supera el P95 según el modelo. Es un diagnóstico condicionado al resultado, no un criterio
de selección.

**Economías no vistas.** Excluir 5 de 20 del ajuste casi no cambia la pinball P95 de los
modelos simples: en este generador las economías comparten la misma ley.

**Incertidumbre epistémica.** Ancho medio del IC 90 % del P95 por remuestreo de años: 5,8
puntos (localización-escala).

**Explicabilidad.** Barajar las condiciones financieras es lo que más empeora la pinball P95
(+1,30), seguido del crecimiento (+0,51). Describe al modelo; no identifica causas.

### 9.7 Diez semillas (1–10, h = 3)

| Modelo | Pinball P95 media | Cobertura P95 (mín–máx) | Semillas ganadas |
|---|---:|---|---:|
| persistencia | 1,72 | 0,73–0,99 | 3 |
| lineal_varianza_constante | 1,77 | 0,72–0,94 | 2 |
| regresion_cuantilica | 1,95 | 0,66–0,89 | 1 |
| localizacion_escala | 1,80 | 0,70–0,90 | 2 |
| bosque_cuantilico | 1,80 | 0,74–0,92 | 1 |
| boosting_cuantilico | 1,92 | 0,69–0,91 | 1 |

**Hipótesis no sostenida.** El mejor modelo en la semilla 45 no lo es en promedio, y la
persistencia, sin variables, tiene la menor pérdida media. `multi_seed_summary()` repite los
cuatro modelos simples; para los seis, recorre las semillas con `fit_all`.

### 9.8 Límites y decisiones automatizadas

Todo orden entre modelos depende del generador. Remuestrear años no corrige el solapamiento.
No hay efectos fijos, densidad completa, inferencia sobre diferencias de pérdida ni modelo de
crisis. Una regla automática sobre un P95 mal calibrado omite casos o activa alertas falsas y
puede cambiar la conducta que predice: el uso admisible aquí es pedir revisión humana.

## 10. Predicción de spread en pb y riesgo de refinanciamiento

> Experimento **E**: [`src/ai_evolution/spread_risk.py`](../../src/ai_evolution/spread_risk.py),
> motor `risk_spread`. Spreads **sintéticos**: no son cotizaciones ni pronósticos.

### 10.1 Auditoría: qué predecían los modelos anteriores

| Experimento | Objetivo | ¿Spread en pb? |
|---|---|---|
| A (`risk.py`) | índice de spread sin unidades, a 1 trimestre | no |
| B | cuantil del crecimiento | no |
| C | episodios de tensión | no |
| D (`debt_risk.py`) | cuantiles de deuda/PIB | no |

Por eso E tiene módulo propio y reutiliza los algoritmos y métricas de `risk.py`.

### 10.2 Tres cosas que no se mezclan

| | Ejemplo | Origen |
|---|---|---|
| Predicción | spread a 4 trimestres | modelo entrenado y evaluado |
| Supuesto | referencia 4 %, spreads 250→1100 pb | escrito a mano |
| Cálculo | 6000 · 0,065 = 390 | aritmética |

### 10.3 Variables

Observadas en t: spread, crecimiento esperado, tasa de referencia, condiciones y tensión
globales, exposición externa, necesidad de refinanciamiento. Con un trimestre de retardo:
deuda/PIB, balance primario, fragilidad bancaria. **Estimada**, no observada: cola del
crecimiento (cuantil 5 % ajustado solo con entrenamiento). Las variables futuras no se usan.

### 10.4 Protocolo

Entrenamiento: objetivo ≤ trimestre 59; validación: origen > 59 y objetivo ≤ 79; prueba:
origen > 79, con cambio de régimen simulado. Horizontes 1, 4, 8 y 12 trimestres, modelos
directos. Hiperparámetros fijos. El recomendado es el de menor MAE de **validación**.

### 10.5 Resultados (semilla 45, MAE en pb)

| Modelo (prueba) | 1 trim. | 4 trim. | 8 trim. | 12 trim. |
|---|---:|---:|---:|---:|
| persistencia | 30,7 | 81,5 | 129,3 | 186,6 |
| media histórica | 94,1 | 98,4 | 112,2 | 136,0 |
| autorregresivo | 30,4 | 81,0 | 131,6 | 181,1 |
| regresión lineal | 25,7 | 76,8 | 130,8 | 184,2 |
| random forest | 27,0 | 80,1 | 135,7 | 192,0 |
| gradient boosting | 27,3 | 81,4 | 133,8 | 193,4 |
| mediana cuantílica | 25,4 | 74,3 | 130,2 | 185,5 |
| **elegido en validación** | lineal | cuantílica | cuantílica | lineal |
| cobertura 90 % en validación | 0,89 | 0,79 | 0,53 | 0,80 |
| cobertura 90 % en prueba | 0,79 | 0,65 | 0,49 | 0,30 |

- A 4 trimestres, error en el 10 % de spreads más altos: unas tres veces el MAE general.
- El MAE de prueba del elegido es entre 2,1 y 5,7 veces el de validación.
- A 4 trimestres, el MAE lineal es 33 pb sin cambio de régimen y 77 pb con él.
- A 8 y 12 trimestres la media histórica, que no se elige, tiene menos error de prueba:
  informarlo no autoriza a cambiar la elección.
- Diez semillas: a 1 trimestre la regresión gana en nueve; a 4 trimestres nadie domina, y
  algunas semillas tienen errores mucho mayores que la 45.
- Datos faltantes al azar (20 %, imputados) casi no cambian el MAE (76,8 → 77,2);
  entrenar sin los episodios altos lo empeora (81,6).

### 10.6 Ejemplo de US$6.000 millones

Supuestos: vence y se refinancia todo cada año, referencia 4 %, crecimiento −2 %.

| Año | Spread **supuesto** | Tasa total | Intereses (US$ M) | Con acceso restringido: refinanciado / brecha / intereses |
|---|---:|---:|---:|---|
| 1 | 250 | 6,5 % | 390 | 6000 / 0 / 390 |
| 2 | 400 | 8,0 % | 480 | 6000 / 0 / 480 |
| 3 | 600 | 10,0 % | 600 | 4800 / 1200 / 480 |
| 4 | 850 | 12,5 % | 750 | 2400 / 2400 / 300 |
| 5 | 1100 | 15,0 % | 900 | 0 / 2400 / 0 |

La brecha es principal que no se refinanció: no se modela cómo se paga y pagar menos
intereses ahí no es una buena noticia.

Aparte, **predicciones del modelo sintético** para un caso con crecimiento −2 %, tensión
elevada y spread actual de 250 pb: año 1, 81 pb; año 2, 103 pb; año 3, 34 pb; los tres con
advertencia. Que *bajen* en un escenario adverso muestra que el modelo revierte a lo visto en
entrenamiento y no sirve para sustituir los supuestos. Años 4 y 5: sin predicción.

La retroalimentación spread–deuda (`feedback_scenario`) también es un supuesto (5 pb por
punto de deuda): el spread del año usa la deuda cerrada el año anterior.

### 10.7 Abstención

Se abstiene ante incumplimiento o reestructuración, falta de compradores, spread sobre
1500 pb, dos o más variables fuera de rango o una a más de 25 % del rango. Advierte ante
economía no vista, una variable fuera de rango, mala calibración en validación u horizonte
de varios años. Los umbrales son decisiones del ejercicio.

### 10.8 Límites de generalización

El generador decide los resultados. No hay datos, instrumentos, curva de plazos, liquidez
ni revisiones reales. Los objetivos se solapan y las economías comparten choques. Las reglas
de abstención miran variables una a una, así que una combinación inédita puede pasar. La
selección por validación falla cuando el régimen cambia después. No automatizar emisión,
refinanciamiento, recortes ni calificaciones.

Las clases 038, 041, 045, 047, 149, 154, 167 y 169 incluyen la ampliación de spread.

## Fuentes

- Koenker y Bassett (1978): [DOI 10.2307/1913643](https://doi.org/10.2307/1913643)
- Adrian, Boyarchenko y Giannone (2019): [DOI 10.1257/aer.20161923](https://doi.org/10.1257/aer.20161923)
- Gneiting y Raftery (2007): [DOI 10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437)
- Furceri et al. (2025): [DOI 10.5089/9798229010122.001](https://doi.org/10.5089/9798229010122.001)
- Machado y Santos Silva (2019): [DOI 10.1016/j.jeconom.2019.04.009](https://doi.org/10.1016/j.jeconom.2019.04.009)
- Chernozhukov, Fernández-Val y Galichon (2010): [DOI 10.3982/ECTA7880](https://doi.org/10.3982/ECTA7880)
- Meinshausen (2006): [Quantile Regression Forests, JMLR 7](https://jmlr.org/papers/v7/meinshausen06a.html)

Las clases 025, 038, 041, 045, 047, 154, 167 y 169 tienen además una ampliación
Debt-at-Risk con teoría, matemática, ejemplos, código, métricas, riesgos, evaluación y
solución en README, evaluación y los tres notebooks. Las clases 044 y 149 no se tocaron:
DaR no les añade una brecha (un cuantil no es una anomalía; la trazabilidad ya está cubierta).
