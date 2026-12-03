
# 047 — Métricas, calibración, sesgo y costo de error

> [← Clase anterior](../../../classes/part-03-classical-machine-learning/046-sistemas-de-recomendacion/README.md) · [Índice de la parte](../README.md) · [Clase siguiente →](../../../classes/part-03-classical-machine-learning/048-proyecto-producto-ml-reproducible/README.md)

**Parte:** 03 — Machine learning clásico  
**Nivel:** intermedio · **Horas estimadas:** 6  
**Laboratorio:** `risk_tension` · **Estado:** `EXECUTABLE_CORE`

## 🎯 Propósito

Comprender **métricas, calibración, sesgo y costo de error** dentro de la evolución de la inteligencia
artificial, implementar un experimento mínimo verificable y distinguir qué parte
constituye evidencia frente a una afirmación todavía no comprobada.

## 📚 Resultados de aprendizaje

Al finalizar podrás:

1. Explicar métricas, calibración, sesgo y costo de error usando los conceptos `métricas`, `calibración`, `fairness`, `costo`.
2. Ejecutar el laboratorio con una semilla explícita y revisar su contrato JSON.
3. Identificar al menos un supuesto, una limitación y un riesgo de aplicación.
4. Comparar el enfoque con la etapa anterior de la ruta de aprendizaje.
5. Producir una evidencia reproducible y una conclusión que no exceda los datos.

## 🧩 Conceptos centrales

`métricas`, `calibración`, `fairness`, `costo`

## 🗺️ Ubicación en el mapa de la IA

Esta clase cierra el círculo metodológico de la parte 03: después de aprender a entrenar
modelos, sistematiza cómo **juzgarlos**. Una métrica mal elegida convierte un buen
pipeline en una mala decisión; la calibración conecta scores con probabilidades
accionables; el análisis por subgrupos convierte "el modelo funciona" en "¿para quién
funciona?". Estas herramientas — matriz de confusión, curvas ROC/PR, Brier, matrices de
costo, criterios de equidad — son las mismas con las que después se auditan LLM, agentes
y cualquier sistema que decida sobre personas.

## 📖 Fundamentos

### 🔢 Matriz de confusión y métricas derivadas

Toda decisión binaria produce cuatro conteos: TP, FP, FN, TN. De ahí:

```text
precision = TP/(TP+FP)     "de las alarmas, cuántas eran reales"
recall    = TP/(TP+FN)     "de los casos reales, cuántos atrapé"  (= sensibilidad, TPR)
FPR       = FP/(FP+TN)     "de los negativos, cuántos molesté"
F1        = 2·P·R/(P+R)    media armónica: castiga el desbalance entre P y R
accuracy  = (TP+TN)/n      engañosa con clases desbalanceadas
```

Precision y recall están en tensión: mover el umbral hacia abajo sube recall y baja
precision. Cuál priorizar es una decisión de costos, no de estadística.

### 📈 Curvas: ROC vs. Precision-Recall

Barriendo el umbral se obtienen curvas que evalúan el **score completo**, no una decisión:

- **ROC** (TPR vs. FPR): AUC-ROC = probabilidad de que un positivo al azar reciba score
  mayor que un negativo al azar (0.5 = azar). Insensible a la prevalencia: útil para
  comparar modelos, engañosa con clases muy raras (un FPR "bajo" puede ser una avalancha
  de falsas alarmas en números absolutos).
- **Precision-Recall:** con prevalencia baja es la curva honesta — su baseline es la
  prevalencia misma, no 0.5. Con 1 % de positivos, un AUC-ROC de 0.95 puede convivir con
  precision < 0.2 en todo umbral útil.

### 🌡️ Calibración y Brier

Un score es **calibrado** si p̂ = 0.7 implica ~70 % de positivos reales. El **Brier
score** mide el error cuadrático de la probabilidad y se descompone (Murphy, 1973):

```text
Brier = (1/n) Σ (p̂ᵢ − yᵢ)²  =  incertidumbre − resolución + descalibración
```

- *Incertidumbre* = p̄(1−p̄): piso impuesto por la prevalencia, no reducible.
- *Resolución*: cuánto separan los scores a los grupos con distinta frecuencia real (más es mejor).
- *Descalibración* (reliability): distancia entre score y frecuencia observada (menos es mejor).

Diagnóstico: diagrama de confiabilidad + ECE (error de calibración esperado por bins).
Corrección sin reentrenar: Platt o isotónica en validación (clase 039). AUC mide solo
*ranking*; Brier/log-loss miden ranking Y calibración: dos modelos con igual AUC pueden
diferir radicalmente como estimadores de probabilidad.

### 💰 Matriz de costos: de métrica a decisión

Asignar costo a cada celda (C_TP, C_FP, C_FN, C_TN) convierte la evaluación en
optimización del costo esperado. Con scores calibrados, la decisión óptima por caso es
umbral `t* = C_FP/(C_FP + C_FN)` (con C_TP = C_TN = 0); sobre un conjunto:

```text
costo total = FP·C_FP + FN·C_FN     → elegir el umbral que lo minimiza en validación
```

Dos modelos deben compararse por costo total con SUS umbrales óptimos respectivos, no por
accuracy con t = 0.5.

### ⚖️ Sesgo y equidad entre subgrupos

Las métricas agregadas ocultan disparidades. Con grupos A y B (género, edad, región…):

- **Paridad demográfica:** misma tasa de predicción positiva por grupo.
- **Igualdad de oportunidades** (Hardt et al. 2016): mismo recall (TPR) por grupo.
- **Igualdad de odds:** mismo TPR y mismo FPR por grupo.
- **Calibración por grupo:** p̂ significa lo mismo en A que en B.

Resultado central (Kleinberg et al. 2016; Chouldechova 2017): con prevalencias distintas
entre grupos, calibración por grupo e igualdad de tasas de error son **matemáticamente
incompatibles** salvo casos triviales (el caso COMPAS: calibrado por raza, pero FPR del
doble para acusados negros). Elegir qué criterio priorizar es una decisión normativa que
la técnica informa pero no resuelve; el mínimo exigible es **reportar** las métricas por
subgrupo.

## 🧮 Ejemplo trabajado

Screening de una enfermedad con prevalencia 1 %: 10 000 personas, 100 enfermas. Test con
recall 90 % y FPR 5 %:

```text
TP = 90    FN = 10    FP = 0.05·9900 = 495    TN = 9405
accuracy  = (90+9405)/10000 = 0.9495          ← parece excelente
precision = 90/(90+495) ≈ 0.154               ← 85 % de las alarmas son falsas
```

El baseline "nadie está enfermo" logra accuracy 0.99 — mayor que el test — con recall 0.
Con costos C_FN = 1000 (enfermo no detectado) y C_FP = 20 (confirmación innecesaria):

```text
costo del test    = 495·20 + 10·1000 = 9900 + 10000 = 19 900
costo del "nadie" = 100·1000         = 100 000
```

El test que la accuracy declaraba "peor que no hacer nada" ahorra el 80 % del costo. Y el
Brier de un modelo que asignara p̂ = 0.5 a todos sería 0.25, mientras el trivial
p̂ = 0.01 constante logra ≈ 0.0099: mejor Brier con cero resolución — por eso la
descomposición (y no el número solo) es la lectura correcta.

## 📊 Propiedades y comparación

| Métrica | Evalúa | Sensible a prevalencia | Necesita umbral | Úsala cuando |
|---|---|---|---|---|
| Accuracy | Decisión | Mucho (engañosa) | Sí | Clases balanceadas, costos simétricos |
| Precision / Recall / F1 | Decisión | Sí (esa es su gracia) | Sí | Clase positiva rara o costosa |
| AUC-ROC | Ranking | No | No | Comparar scores; cuidado con clase rara |
| AUC-PR | Ranking | Sí | No | Clase rara: la curva honesta |
| Log-loss / Brier | Probabilidad | Sí | No | Los scores alimentan decisiones por costo |
| ECE / confiabilidad | Calibración | Sí | No | Antes de usar t* por costos |
| Costo esperado | Decisión + negocio | Sí | Sí (t*) | Siempre que haya matriz de costos |

```mermaid
flowchart TD
    S["Modelo produce scores p̂"] --> R{"¿Qué se evalúa?"}
    R -- "ranking" --> ROC["AUC-ROC / AUC-PR<br/>(PR si la clase es rara)"]
    R -- "probabilidad" --> CAL["Brier + diagrama de<br/>confiabilidad + ECE"]
    CAL -- "descalibrado" --> FIX["Platt / isotónica<br/>en validación"]
    FIX --> COST
    CAL -- "calibrado" --> COST["Matriz de costos:<br/>t* = C_FP/(C_FP+C_FN)"]
    ROC --> COST
    COST --> DEC["Decisiones TP/FP/FN/TN"]
    DEC --> SUB["Desagregar por subgrupo:<br/>TPR, FPR, calibración por grupo"]
    SUB -- "disparidad" --> NORM["Decisión normativa documentada:<br/>qué criterio de equidad priorizar"]
    SUB -- "aceptable" --> REP["Reporte: métrica + intervalo,<br/>baseline, costos, subgrupos"]
```

## ⚠️ Errores conceptuales frecuentes

1. **"Accuracy 95 %: excelente modelo."** Con prevalencia 1 %, el baseline trivial da
   99 %. Toda métrica se lee contra la prevalencia y el baseline, nunca en absoluto.
2. **"AUC-ROC alto = modelo útil en producción."** El AUC evalúa el ranking global con
   pares sintéticos; el uso real opera en UN umbral, con prevalencia y costos concretos.
   Con clase rara, mirar la curva PR y el costo esperado.
3. **"Mis probabilidades salen del modelo, así que son probabilidades."** La salida de
   `predict_proba` puede estar sistemáticamente desalineada con las frecuencias reales
   (boosting, redes). Sin verificar calibración, el umbral por costos decide mal.
4. **"El modelo es justo: no usa la variable protegida."** Los proxies (código postal,
   historial) reconstruyen la variable omitida. La equidad se verifica midiendo por
   subgrupo, no inspeccionando la lista de features.
5. **"Buscaré un modelo calibrado y con tasas de error iguales entre grupos."** Con
   prevalencias distintas es imposible (teorema de imposibilidad); hay que elegir qué
   propiedad priorizar y documentar la decisión.

## 🚀 Del aprendizaje a la operación

Operar la evaluación implica: intervalos de confianza (bootstrap) sobre cada métrica
antes de declarar mejoras, monitoreo de calibración en producción (se degrada con el
drift antes que el AUC), revisión periódica de la matriz de costos con el negocio (los
costos cambian), paneles por subgrupo con alertas de disparidad, y un registro de
decisiones (modelo + umbral + versión de datos) por cada predicción servida — sin esa
trazabilidad, ni la auditoría de equidad ni la explicación de un caso individual son
posibles.

## 🚨 Ampliación: episodios extremos, calibración y la trampa de la alerta temprana

**Contexto.** Brier (1950) propuso evaluar probabilidades, no solo etiquetas; Gneiting y
Raftery (2007) formalizaron las reglas de puntuación *propias*. Ordenar bien (AUROC) y
estar calibrado son propiedades distintas.

**Concepto y matemática.** `Brier = media (p − y)²`; `ECE = Σ_bin (n_bin/n)·|p̄ − ȳ|`.
La línea base de la AUPRC es la prevalencia, no 0,5. Con costos `c_FN` y `c_FP` y
probabilidades calibradas, el umbral teórico es `c_FP / (c_FP + c_FN)` (1/6 si es 5:1).

**Ejemplo simple.** Predecir siempre 0,02 cuando el evento ocurre el 2 % de las veces da
buen Brier y AUROC 0,5: está calibrado y no discrimina nada.

**Experimento** (tarea C, semilla 47; tensión = spread del próximo trimestre sobre el
percentil 85 de su economía, fijado **solo** con entrenamiento). Prevalencia: validación
0,025, prueba
0,5625.

| Modelo | AUROC prueba | AUPRC prueba | Brier validación | Brier prueba | ECE prueba |
|---|---:|---:|---:|---:|---:|
| tasa_base | 0,5 | 0,5625 | 0,0406 | 0,4142 | 0,41 |
| ya_en_tension | 0,9175 | 0,9144 | 0,0437 | 0,0875 | 0,0875 |
| logistica | 0,9862 | 0,992 | 0,0286 | 0,0912 | 0,1163 |
| random_forest | 0,9833 | 0,9895 | 0,0316 | 0,0983 | 0,1539 |

**¿Es alerta temprana?** No está demostrado. La regla `ya_en_tension` ya discrimina
mucho porque los episodios persisten. Restringiendo a economías que hoy **no** están en
tensión (78 casos, 11 positivos), la logística logra AUROC
0,9145 y la mera cercanía al umbral 0,8507.
Con tan pocos positivos, un solo régimen simulado y un horizonte de un trimestre, la
diferencia no autoriza hablar de alerta temprana.

**Decisión.** El umbral elegido en validación (0,3)
costaba 0,1 por caso y en prueba cuesta
0,5. La anomalía no supervisada (z robusto del cambio de
spread, clase 044) logra AUROC 0,6475: detectar algo
raro no es lo mismo que predecir tensión.

**Ejercicios.** (1) Calcula el Brier de `p = [0,9; 0,2]`, `y = [1; 0]`. (2) Explica por
qué la AUPRC de `tasa_base` coincide con la prevalencia. (3) Recalibra con validación y
discute por qué no puede anticipar un cambio de prevalencia. Protocolo completo en el
[caso de riesgo e incertidumbre](../../../docs/case-studies/RIESGO_SOBERANO_E_INCERTIDUMBRE.md).

## 📈 Ampliación Debt-at-Risk: calibrar cuantiles y no confundir DaR con probabilidad de crisis

Ejercicio con deuda **sintética**; no describe países ni reproduce el trabajo del FMI.
Detalle en el [caso de riesgo e incertidumbre](../../../docs/case-studies/RIESGO_SOBERANO_E_INCERTIDUMBRE.md).

### Fundamento teórico

Un cuantil está calibrado si la fracción de resultados por debajo coincide con su nivel, también por horizonte y por grupo. La cobertura no basta: un P95 enorme cubre todo y no sirve. La pinball es una regla propia que penaliza ambas cosas (Gneiting y Raftery). **DaR(h) = Q_0,95(d_{t+h} | información en t)** es un nivel de deuda. No es la brecha P95−P50, ni la probabilidad de crisis fiscal, ni la de incumplimiento soberano.

### Explicación matemática

```text
cobertura = (1/n)·Σ 1[yᵢ < Q̂_0,95(xᵢ)]   (ideal 0,95)
brecha = Q̂_0,95 − Q̂_0,50
```

### Ejemplo básico

20 pronósticos y 3 resultados por encima del P95: cobertura 17/20 = 0,85, bajo la nominal.

### Ejemplo profesional

En la semilla 45 a tres años, el modelo de localización y escala cubre alrededor de 0,89 sin cambio de régimen y 0,71 con él; en deuda alta y baja la cobertura difiere.

### Código comentado

```python
import json
from ai_evolution import debt_risk as dar
from ai_evolution.labs import run_lab
from ai_evolution.risk import coverage_below, empirical_quantile, pinball

y = [0] * 17 + [2] * 3
p95 = [1] * 20
assert coverage_below(y, p95) == 0.85
resultado = run_lab('risk_debt', seed=45)['result']
for nombre, m in resultado['horizontes']['3']['modelos'].items():
    print(nombre, m['prueba']['cobertura_p95'], m['grupos_prueba'], m['cola_prueba'])
```

### Interpretación de métricas

Lee cobertura junto a pinball y brecha. El error en el 10 % de mayores aumentos es un diagnóstico condicionado al resultado: no sirve para elegir modelo.

### Riesgos de uso

Observaciones solapadas y de economías con un factor común: hay mucha menos información que filas.

### Evaluación y solución

Si el DaR de un país es 90 %, ¿cuál es su probabilidad de incumplimiento?

<details><summary>Solución</summary>

No se puede deducir: DaR es un cuantil de deuda/PIB. Una probabilidad de crisis o incumplimiento requiere definir ese evento y modelarlo aparte.

</details>

## 💱 Ampliación spread: calibración, extremos y escenario de refinanciamiento

Ejercicio con spreads **sintéticos**; no son cotizaciones ni pronósticos de ningún país.
Detalle en el [caso de riesgo e incertidumbre](../../../docs/case-studies/RIESGO_SOBERANO_E_INCERTIDUMBRE.md).

### Fundamento teórico

Un intervalo nominal 90 % debe contener cerca de 90 % de los resultados fuera de muestra. El error en valores extremos se informa aparte. Los intereses de un escenario son **aritmética** sobre supuestos, no una predicción.

### Explicación matemática

```text
cobertura = (1/n)·Σ 1[bajo ≤ y ≤ alto]
interés = monto_refinanciado · (referencia + pb / 10 000)
```

### Ejemplo básico

US$6.000 millones, referencia 4 % y spread 250 pb: 6000 · 0,065 = US$390 millones al año.

### Ejemplo profesional

A cuatro trimestres la cobertura de prueba es 0,65 y a doce 0,30, muy por debajo de 0,90.

### Código comentado

```python
import json
from ai_evolution import spread_risk as sr
from ai_evolution.labs import run_lab

años = sr.refinancing_scenario([250, 400, 600])  # spreads SUPUESTOS
assert años[0]['intereses_musd'] == 390.0
print(años)
for h, b in run_lab('risk_spread', seed=45)['result']['horizontes'].items():
    print(h, b['intervalo_90']['prueba'])
```

### Interpretación de métricas

Una cobertura baja con intervalos anchos indica sesgo, no solo dispersión.

### Riesgos de uso

Presentar intereses con spreads inventados como si fueran un pronóstico.

### Evaluación y solución

Si el mercado solo refinancia 50 %, ¿sobre qué monto calculas intereses y qué pasa con el resto?

<details><summary>Solución</summary>

Sobre el 50 % refinanciado; el resto es una brecha de financiamiento que hay que declarar, no interés cero sin consecuencias.

</details>

## 🧪 Laboratorio

```bash
python lab.py
```

El laboratorio llama a `ai_evolution.labs.run_lab("risk_tension")`. Esta
decisión evita una implementación divergente por clase: cada una conserva un entrypoint
propio, pero los motores didácticos se prueban como una biblioteca común.

### 🔍 Evidencia esperada

- tipo de laboratorio y semilla;
- entradas o decisiones observables;
- resultado estructurado;
- lista `evidence` con hechos que pueden inspeccionarse;
- lista `limitations` que impide presentar la demo como producción.

## 📓 Notebooks

- [📓 `notebook.ipynb`](notebook.ipynb): recorrido guiado con la materia resumida.
- [✍️ `notebook_student.ipynb`](notebook_student.ipynb): ejercicios para resolver.
- [✅ `notebook_solution.ipynb`](notebook_solution.ipynb): solución de referencia explicada.

## 📝 Evaluación

| Criterio | Peso |
|---|---:|
| Comprensión conceptual | 25 % |
| Ejecución reproducible | 25 % |
| Interpretación basada en evidencia | 25 % |
| Riesgos, límites y mejora propuesta | 25 % |

Consulta [assessment.md](assessment.md) para preguntas y criterio de aceptación.

## ⚠️ Errores comunes

| Síntoma | Causa probable | Corrección |
|---|---|---|
| El código corre, pero no hay conclusión | Se confundió ejecución con aprendizaje | Explica qué demuestra y qué no demuestra |
| El resultado cambia sin explicación | No se registró semilla o configuración | Conserva semilla, versión y parámetros |
| Se promete uso real | Se extrapoló desde una demo educativa | Declara entorno, datos, límites y revisión humana |
| Se copia una métrica aislada | No existe baseline ni costo de error | Añade comparación y criterio de decisión |

## ❓ Preguntas frecuentes

**¿Debo usar una API comercial?**  
No. El núcleo funciona localmente. Las extensiones LIVE se documentan por separado.

**¿El laboratorio representa una implementación industrial?**  
No por sí solo. Enseña el contrato y el patrón; producción exige integración,
seguridad, observabilidad, pruebas y operación.

**¿Dónde profundizo?**  
Revisa las especializaciones enlazadas en el README raíz y la ruta siguiente.

## 🔗 Referencias

- [Gneiting & Raftery (2007), "Strictly Proper Scoring Rules, Prediction, and Estimation", *JASA*. DOI 10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437) — uso: fuente primaria del mecanismo estudiado
- [Hastie, Tibshirani, Friedman — *The Elements of Statistical Learning* (2e), cap. 7 "Model Assessment and Selection", PDF oficial](https://hastie.su.domains/ElemStatLearn/) — uso: desarrollo extendido del tema
- [Brier (1950), "Verification of Forecasts Expressed in Terms of Probability", *Monthly Weather Review*. DOI 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281950%29078%3C0001:VOFEIT%3E2.0.CO;2) — uso: fuente primaria del mecanismo estudiado
- [Hardt, Price & Srebro (2016), "Equality of Opportunity in Supervised Learning", NeurIPS. arXiv:1610.02413](https://arxiv.org/abs/1610.02413) — uso: fuente primaria del mecanismo estudiado
- [Kleinberg, Mullainathan & Raghavan (2016), "Inherent Trade-Offs in the Fair Determination of Risk Scores". arXiv:1609.05807](https://arxiv.org/abs/1609.05807) — uso: fuente primaria del mecanismo estudiado
- [Chouldechova (2017), "Fair Prediction with Disparate Impact", *Big Data* 5(2). DOI 10.1089/big.2016.0047](https://doi.org/10.1089/big.2016.0047) — uso: fuente primaria del mecanismo estudiado
- [scikit-learn User Guide — Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html) — uso: referencia consultada en su fuente original
- [Furceri, Giannone, Kisat, Lam & Li (2025), "Debt-at-Risk", IMF Working Paper 25/86. DOI 10.5089/9798229010122.001](https://doi.org/10.5089/9798229010122.001) — uso: investigación aplicada que inspira el ejercicio

<!-- papers:inicio -->

---

## 📜 Papers que fundamentan esta clase

> Bloque generado por `python scripts/link_papers_to_classes.py`. La fuente es [`papers/catalog/papers.json`](../../../papers/catalog/papers.json).

| Paper | Año | Qué desbloqueó | Miniatura |
|---|---:|---|---|
| [P80 · Modelización estadística: las dos culturas](../../../papers/foundational/P80_dos_culturas/README.md) | 2001 | Nombra la división que organiza el campo: suponer un mecanismo generador frente a medir la capacidad de predecir. | [notebook](../../../notebooks/papers/P80_dos_culturas.ipynb) |
| [P82 · Predecir buenas probabilidades con aprendizaje supervisado](../../../papers/foundational/P82_calibracion/README.md) | 2005 | Separa dos cosas que se confundían: ordenar bien los ejemplos y estimar bien la probabilidad de cada uno. | [notebook](../../../notebooks/papers/P82_calibracion.ipynb) |

Cada ficha explica el problema anterior, la matemática mínima, los límites y los errores de atribución más frecuentes. Para leerlas con método: [cómo leer un paper de IA](../../../papers/guides/COMO_LEER_UN_PAPER_DE_IA.md) · [anexos matemáticos](../../../papers/annexes/README.md).
<!-- papers:fin -->
<!-- bibliografia:inicio -->

---

## 📚 Bibliografía de apoyo

> Bloque generado por `python scripts/link_sources_to_classes.py`. Cada obra lleva su localizador verificado en [`sources/bibliography.json`](../../../sources/bibliography.json).

Los papers dicen **de dónde salió** el mecanismo. Estas obras lo **desarrollan** con el espacio que una clase no tiene: teoría completa, demostraciones y ejercicios.

| Obra | Edición | Localizador | Papel en esta clase |
|---|---|---|---|
| Hastie, Trevor, Tibshirani, Robert y Friedman, Jerome — *The Elements of Statistical Learning* | 2.ª · 2009 | [ISBN 9780387848570](https://openlibrary.org/isbn/9780387848570) · [web de la obra](https://hastie.su.domains/ElemStatLearn/) | citada en las referencias de esta clase · cap. 7 · obra de referencia de la parte 03 |
| James, Gareth et al. — *An Introduction to Statistical Learning* | 2021 | [ISBN 9783031387470](https://openlibrary.org/isbn/9783031387470) · [web de la obra](https://www.statlearning.com/) | obra de referencia de la parte 03 · toda la parte, nivel introductorio |
| Murphy, Kevin P. — *Probabilistic Machine Learning* | 2022 | [ISBN 9780262046824](https://openlibrary.org/isbn/9780262046824) · [web de la obra](https://probml.github.io/pml-book/) | obra de referencia de la parte 03 · fundamentos probabilísticos del aprendizaje |
<!-- bibliografia:fin -->

---

## ⬅️ Clase anterior

[046 — Sistemas de recomendación](../../part-03-classical-machine-learning/046-sistemas-de-recomendacion/README.md)

## ➡️ Siguiente clase

[048 — Proyecto: producto ML reproducible](../../part-03-classical-machine-learning/048-proyecto-producto-ml-reproducible/README.md)
