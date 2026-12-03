
# 045 — Series temporales y backtesting

> [← Clase anterior](../../../classes/part-03-classical-machine-learning/044-deteccion-de-anomalias/README.md) · [Índice de la parte](../README.md) · [Clase siguiente →](../../../classes/part-03-classical-machine-learning/046-sistemas-de-recomendacion/README.md)

**Parte:** 03 — Machine learning clásico  
**Nivel:** intermedio · **Horas estimadas:** 6  
**Laboratorio:** `risk_point` · **Estado:** `EXECUTABLE_CORE`

## 🎯 Propósito

Comprender **series temporales y backtesting** dentro de la evolución de la inteligencia
artificial, implementar un experimento mínimo verificable y distinguir qué parte
constituye evidencia frente a una afirmación todavía no comprobada.

## 📚 Resultados de aprendizaje

Al finalizar podrás:

1. Explicar series temporales y backtesting usando los conceptos `series`, `ventana`, `backtesting`, `forecasting`.
2. Ejecutar el laboratorio con una semilla explícita y revisar su contrato JSON.
3. Identificar al menos un supuesto, una limitación y un riesgo de aplicación.
4. Comparar el enfoque con la etapa anterior de la ruta de aprendizaje.
5. Producir una evidencia reproducible y una conclusión que no exceda los datos.

## 🧩 Conceptos centrales

`series`, `ventana`, `backtesting`, `forecasting`

## 🗺️ Ubicación en el mapa de la IA

Las series temporales rompen el supuesto i.i.d. sobre el que descansa todo lo anterior:
las observaciones están ordenadas y correlacionadas, y el futuro no está disponible al
entrenar. Esta clase adapta el protocolo de la clase 037 al tiempo — el split aleatorio se
convierte en **backtesting** con ventanas — e introduce el modelado clásico (tendencia,
estacionalidad, ARIMA de Box & Jenkins, 1970). La disciplina de "validar solo hacia
adelante" que se aprende aquí es la misma que gobierna la evaluación de agentes y modelos
en producción: todo sistema desplegado vive en una serie temporal.

## 📖 Fundamentos

### 🧱 Descomposición y estacionariedad

Una serie `y_t` se piensa como composición de **tendencia** (nivel que cambia lento),
**estacionalidad** (patrón periódico: semana, año) y **residuo**:

```text
aditiva:        y_t = T_t + S_t + e_t      (amplitud estacional constante)
multiplicativa: y_t = T_t · S_t · e_t      (amplitud crece con el nivel → log la vuelve aditiva)
```

Una serie es (débilmente) **estacionaria** si su media, varianza y autocovarianzas no
dependen de t. Importa porque los modelos clásicos (AR, MA, ARMA) suponen
estacionariedad: sus parámetros son constantes en el tiempo. Herramientas para llegar a
ella: **diferenciación** `y'_t = y_t − y_{t−1}` (elimina tendencia; la estacional,
`y_t − y_{t−s}`, elimina el patrón de período s) y transformación log (estabiliza
varianza). El diagnóstico usa la **ACF** (autocorrelación por rezago): una serie no
estacionaria muestra ACF que decae muy lento; los tests formales (ADF, KPSS) contrastan
raíz unitaria.

### 📐 La familia ARIMA (conceptual)

ARIMA(p, d, q) combina tres piezas sobre la serie diferenciada d veces:

```text
AR(p):  y_t = c + φ₁y_{t−1} + ... + φ_p y_{t−p} + e_t     (regresión sobre su pasado)
MA(q):  y_t = c + e_t + θ₁e_{t−1} + ... + θ_q e_{t−q}     (media móvil de errores pasados)
I(d):   aplicar d diferenciaciones antes de modelar
```

Casos límite instructivos: ARIMA(0,1,0) es el **paseo aleatorio** (`y_t = y_{t−1} + e_t`,
cuya mejor predicción es el último valor: el baseline *naive*); AR(1) con |φ|<1 revierte
a la media a velocidad φ. La metodología Box-Jenkins: identificar (p,d,q) con ACF/PACF,
estimar, validar residuos (deben ser ruido blanco: sin autocorrelación restante) e
iterar. SARIMA añade los mismos bloques en el período estacional. En la práctica moderna,
ARIMA compite con suavizado exponencial (ETS) y con gradient boosting sobre features de
calendario y rezagos (clase 041 + 042).

### ⏮️ Backtesting: validación que respeta la flecha del tiempo

El split aleatorio mezclaría futuro en el train (fuga temporal). El backtesting simula el
uso real: entrenar con el pasado, predecir el futuro inmediato, avanzar y repetir.

```text
Origen rodante (rolling origin / walk-forward):
  fold 1: train [1..100]  → test [101..112]
  fold 2: train [1..112]  → test [113..124]   (ventana expansiva)
  fold 3: train [1..124]  → test [125..136]
  ...                                          (ventana deslizante: se descarta lo más viejo)
```

Reglas anti-fuga específicas: los rezagos y estadísticas móviles se calculan solo con
datos ≤ t; el escalado se ajusta con cada train del fold; si hay retardo de publicación
del dato (la cifra de hoy se conoce mañana), el backtest debe respetarlo; y los **gaps**
entre train y test evitan que la autocorrelación de corto plazo filtre información.
Métricas: MAE, RMSE, MAPE (cuidado con ceros) y siempre el *skill* relativo al baseline
naive o naive estacional: `skill = 1 − MAE_modelo / MAE_naive`.

## 🧮 Ejemplo trabajado

Serie de ventas semanales: [10, 12, 11, 13, 12, 14, 13, 15]. Comparamos el baseline naive
(`ŷ_t = y_{t−1}`) contra una media móvil de 3 (`ŷ_t = media(y_{t−1}, y_{t−2}, y_{t−3})`),
prediciendo t = 4..8 (backtest de origen rodante, horizonte 1):

```text
t  real  naive  |err|   MM3                    |err|
4  13    11     2       (10+12+11)/3 = 11.00   2.00
5  12    13     1       (12+11+13)/3 = 12.00   0.00
6  14    12     2       (11+13+12)/3 = 12.00   2.00
7  13    14     1       (13+12+14)/3 = 13.00   0.00
8  15    13     2       (12+14+13)/3 = 13.00   2.00
MAE naive = 8/5 = 1.60          MAE MM3 = 6/5 = 1.20
skill = 1 − 1.20/1.60 = 0.25    (la MM3 mejora 25 % al naive)
```

La serie alterna subidas y bajadas (autocorrelación negativa a rezago 1): el naive siempre
llega "una semana tarde", la media móvil la suaviza. Primera diferencia:
[2, −1, 2, −1, 2, −1, 2] — patrón claro que un AR(1) con φ < 0 modelaría; nada de esto se
ve si se evalúa con un split aleatorio.

## 📊 Propiedades y comparación

| Método | Supuestos | Estacionalidad | Exógenas | Interpretación | Cuándo |
|---|---|---|---|---|---|
| Naive / naive estacional | Ninguno | Solo el estacional | No | Total | SIEMPRE como baseline |
| Media móvil / ETS | Nivel/tendencia suaves | ETS sí | No | Alta | Series cortas, univariantes |
| ARIMA / SARIMA | Estacionariedad tras d | SARIMA | ARIMAX | Media (coeficientes) | Autocorrelación clara |
| Boosting con rezagos | Features bien hechas | Vía features calendario | Sí, natural | Baja | Muchas series + exógenas |

| Esquema de validación | ¿Respeta el tiempo? | Uso |
|---|---|---|
| Split aleatorio / k-fold | ❌ (fuga temporal) | Nunca en series |
| Hold-out temporal único | ✅ | Chequeo rápido, alta varianza |
| Rolling origin expansivo | ✅ | Estándar; usa todo el histórico |
| Ventana deslizante | ✅ | Cuando lo viejo ya no representa |

```mermaid
flowchart TD
    Y["Serie y_t"] --> DES["Descomponer: tendencia +<br/>estacionalidad + residuo"]
    DES --> EST{"¿Estacionaria?<br/>ACF, ADF/KPSS"}
    EST -- "No" --> DIF["Diferenciar (d, D estacional)<br/>y/o log"]
    DIF --> EST
    EST -- "Sí" --> MOD["Candidatos: naive, ETS,<br/>ARIMA(p,d,q), boosting+rezagos"]
    MOD --> BT["Backtesting rolling origin:<br/>train pasado → test futuro, avanzar"]
    BT --> CMP["Comparar MAE/RMSE<br/>contra naive (skill)"]
    CMP --> RES{"¿Residuos = ruido blanco?"}
    RES -- "No: queda señal" --> MOD
    RES -- "Sí" --> FIN["Modelo final + intervalo<br/>de predicción honesto"]
```

## ⚠️ Errores conceptuales frecuentes

1. **"Hice k-fold sobre la serie y el modelo es buenísimo."** El fold entrenó con el
   futuro del que predice: fuga temporal pura. En series, la única validación válida
   avanza en el tiempo.
2. **"R² de 0.98 prediciendo el nivel."** Con series persistentes, predecir `y_{t−1}`
   ya da R² altísimo. El mérito se mide contra el naive (skill), no contra la media.
3. **"Mi modelo detectó la tendencia" (ajustada sobre toda la serie).** Cualquier
   suavizado descriptivo (media centrada, filtros bidireccionales) usa datos futuros:
   sirve para describir, no para predecir ni para generar features.
4. **"Más horizonte, misma confianza."** El error crece con el horizonte (en un paseo
   aleatorio, la varianza crece linealmente con h); un backtest serio reporta métricas
   POR horizonte, no promediadas.
5. **"La estacionalidad es obvia, el modelo la aprenderá solo."** Sin el rezago
   estacional o la feature de calendario, un modelo de rezagos cortos no puede ver el
   período; el naive estacional lo humilla.

## 🚀 Del aprendizaje a la operación

Producción añade: re-entrenos programados con ventanas que reflejen la vida útil real de
los patrones, monitoreo del error en vivo contra el error prometido por el backtest (si
divergen, hubo fuga o el régimen cambió), manejo de datos que llegan tarde o se corrigen
(la serie "real" de hace un mes puede cambiar), intervalos de predicción calibrados para
decisiones de inventario/capacidad, y detección de cambios de régimen (una pandemia
invalida el histórico: saber CUÁNDO tirar datos es tan importante como modelarlos).

## 🌐 Ampliación: predicción temporal bajo incertidumbre y cambio de régimen

**Contexto.** Las competiciones M (la M4 reunió 100 000 series) mostraron que la
complejidad no garantiza mejor pronóstico. Aquí se reproduce la pregunta, no sus
resultados: ¿qué aporta un ensamble frente a una regresión con rezagos?

**Concepto y matemática.** Una fila en `t` solo usa información conocida en `t`; el
objetivo es `spread_(t+1)`. Un intervalo *conforme* toma como radio el cuantil 90 % de
`|y − ŷ|` en validación. Su garantía supone que los datos son intercambiables; en una
serie con cambio de régimen ese supuesto se rompe.

**Ejemplo simple.** Si en validación el 90 % de los errores absolutos es ≤ 0,5, para
`ŷ = 3` se publica `[2,5 ; 3,5]`. Nada obliga a que en el futuro siga cubriendo 90 %.

**Experimento** (tarea A, semilla 45, panel sintético de 8 economías; el proceso generador
es mayormente lineal y cambia de coeficientes al empezar la prueba):

| Modelo | MAE train | MAE validación | MAE prueba | RMSE prueba |
|---|---:|---:|---:|---:|
| persistencia | 0,2796 | 0,3479 | 0,3053 | 0,4408 |
| lineal_con_rezagos | 0,2232 | 0,2687 | 0,4405 | 0,5557 |
| random_forest | 0,2238 | 0,3971 | 0,8794 | 1,1072 |
| gradient_boosting | 0,2318 | 0,3566 | 0,7488 | 0,9582 |
| bosque_sin_poda | 0,1025 | 0,3531 | 0,7949 | 1,0061 |

| Auditoría | Resultado |
|---|---|
| IC 90 % de MAE(boosting) − MAE(lineal), bootstrap por trimestres | [0.2536, 0.366] |
| Cobertura del intervalo conforme 90 %: validación → prueba | 0,9 → 0,6875 |
| MAE de prueba sin fuga → con fuga deliberada | 0,4405 → 0,0 |
| Random forest: MAE con split aleatorio → temporal | 0,3035 → 0,8794 |
| Economía excluida del ajuste: rango de MAE en validación | 0,171 – 0,3866 |
| Coeficiente de fragilidad: train → prueba | 0,2083 → 0,4978 |
| Escenario extremo (spread 8,419): lineal / forest | 7,3335 / 4,136 |

**Comparación crítica.** Los ensambles no superan a la regresión: el mecanismo simulado es
casi lineal y los árboles no extrapolan fuera del rango visto (mira el escenario extremo).
El bosque sin poda tiene el menor error de entrenamiento y no el de prueba: sobreajuste.
En prueba, la regresión llega a perder contra la persistencia porque la relación cambió.
La fuga deja el MAE en cero porque un modelo lineal puede despejar el futuro de la media
que lo contiene. No se usan redes neuronales: con unos cientos de filas, cinco variables
y señal casi lineal no hay una razón técnica para ellas.

**Ejercicios.** (1) Explica por qué `temporal_split` corta por la fecha del objetivo.
(2) Sustituye la fuga por un rezago legítimo y compara. (3) Propón una regla de
reentrenamiento y di qué datos habría tenido disponibles al activarse. Protocolo completo
en el [caso de riesgo e incertidumbre](../../../docs/case-studies/RIESGO_SOBERANO_E_INCERTIDUMBRE.md).

## 📈 Ampliación Debt-at-Risk: varios horizontes y variables que llegan tarde

Ejercicio con deuda **sintética**; no describe países ni reproduce el trabajo del FMI.
Detalle en el [caso de riesgo e incertidumbre](../../../docs/case-studies/RIESGO_SOBERANO_E_INCERTIDUMBRE.md).

### Fundamento teórico

Predecir `h` periodos adelante exige un modelo (o un corte) por horizonte. Dos reglas evitan fugas: ningún objetivo de entrenamiento puede ocurrir después del corte, y las variables deben estar **publicadas** en el origen. Los objetivos a varios años se solapan, así que las filas no son independientes.

### Explicación matemática

```text
fila (t, h): x = (deuda_{t−1}, g_{t−1}, pb_{t−1}, r_t, cf_t),  y = d_{t+h}
entrenamiento: t + h ≤ T_train
d_t = d_{t−1}·(1 + r_t)/(1 + g_t) − pb_t + sfa_t
```

### Ejemplo básico

Con T_train = 39 y h = 5, el último origen utilizable es 34: el origen 35 apunta al año 40.

### Ejemplo profesional

Con deuda 80 %, r = 6 %, g = 4 %, superávit primario 1 y sin ajuste stock-flujo, la deuda siguiente es 80·1,06/1,04 − 1 = 80,54 %.

### Código comentado

```python
import json
from ai_evolution import debt_risk as dar
from ai_evolution.labs import run_lab
from ai_evolution.risk import coverage_below, empirical_quantile, pinball

train, valid, test = dar.split(dar.supervised(45, 5))
assert max(r['origin'] for r in train) == dar.TRAIN_END - 5  # ningún objetivo cruza el corte
siguiente = 80 * 1.06 / 1.04 - 1
assert round(siguiente, 2) == 80.54
for h, bloque in run_lab('risk_debt', seed=45)['result']['horizontes'].items():
    m = bloque['modelos']['localizacion_escala']['prueba']
    print('h', h, m['pinball_p95'], m['cobertura_p95'], m['brecha_p95_p50_media'])
```

### Interpretación de métricas

A mayor horizonte crecen la brecha P95−P50 y la pinball. No compares la pinball de h=1 con la de h=5 como si fuera la misma tarea.

### Riesgos de uso

Usar deuda o crecimiento del mismo año del origen supone una información que normalmente aún no existe. Las revisiones de datos no se simulan.

### Evaluación y solución

¿Por qué un backtest con la deuda del año t parecería mejor de lo que sería en uso real?

<details><summary>Solución</summary>

Porque entrega al modelo un dato publicado después del momento de decidir: es fuga temporal.

</details>

## 💱 Ampliación spread: directo o iterado a varios años

Ejercicio con spreads **sintéticos**; no son cotizaciones ni pronósticos de ningún país.
Detalle en el [caso de riesgo e incertidumbre](../../../docs/case-studies/RIESGO_SOBERANO_E_INCERTIDUMBRE.md).

### Fundamento teórico

Un modelo **directo** predice t+h de una vez. Uno **iterado** predice un paso y reutiliza su salida: los errores se propagan. Un escenario plurianual iterado no es lo mismo que un pronóstico a un año.

### Explicación matemática

```text
directo: ŝ_{t+h} = f_h(x_t)
iterado: ŝ_{t+k} = f_1(ŝ_{t+k−1}),  k = 1…h
```

### Ejemplo básico

Con f_1(z) = 0,5·z + 1 y z = 4: los pasos son 3 y 2,5.

### Ejemplo profesional

En la semilla 45 a ocho trimestres, directo e iterado quedan cerca (131,6 y 133,0 pb) y ambos mucho peor que a un trimestre.

### Código comentado

```python
import json
from ai_evolution import spread_risk as sr
from ai_evolution.labs import run_lab

z = 4
for _ in range(2):
    z = 0.5 * z + 1  # cada paso usa la predicción anterior
assert z == 2.5
r = run_lab('risk_spread', seed=45)['result']
print(r['directo_frente_a_iterado'])
for h, b in r['horizontes'].items():
    print(h, b['modelos'][b['elegido_en_validacion']]['prueba']['mae_pb'])
```

### Interpretación de métricas

El error crece con el horizonte; no compares MAE de horizontes distintos como si fueran la misma tarea.

### Riesgos de uso

A tres años quedan muy pocas observaciones independientes.

### Evaluación y solución

¿Por qué el ejemplo de US$6.000 millones no da spreads predichos para los años 4 y 5?

<details><summary>Solución</summary>

No hay un modelo entrenado y evaluado para esos horizontes; rellenarlos sería una cifra sin respaldo.

</details>

## 🧪 Laboratorio

```bash
python lab.py
```

El laboratorio llama a `ai_evolution.labs.run_lab("risk_point")`. Esta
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

- [Valenzuela (2026) — Fragilidad bancaria, riesgo de cola del crecimiento y spread soberano en economías emergentes (repositorio de tesis; caso aplicado econométrico)](https://github.com/mauriciovalenzuela742/Financial-fragility-tail-risk-and-sovereign-spread-in-emerging-economies) — uso: referencia consultada en su fuente original
- [Hyndman & Athanasopoulos — *Forecasting: Principles and Practice* (3e), libro completo gratuito en línea](https://otexts.com/fpp3/) — uso: referencia consultada en su fuente original
- [Box, Jenkins, Reinsel & Ljung — *Time Series Analysis: Forecasting and Control* (5e, 2015). DOI 10.1002/9781118619193 (edición 4e)](https://doi.org/10.1002/9781118619193) — uso: fuente primaria del mecanismo estudiado
- [Bergmeir & Benítez (2012), "On the Use of Cross-validation for Time Series Predictor Evaluation", *Information Sciences*. DOI 10.1016/j.ins.2011.12.028](https://doi.org/10.1016/j.ins.2011.12.028) — uso: fuente primaria del mecanismo estudiado
- [scikit-learn — TimeSeriesSplit (validación con orden temporal)](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) — uso: referencia consultada en su fuente original
- [statsmodels — Time Series Analysis (ARIMA, descomposición, ACF/PACF)](https://www.statsmodels.org/stable/tsa.html) — uso: referencia consultada en su fuente original
- [Furceri, Giannone, Kisat, Lam & Li (2025), "Debt-at-Risk", IMF Working Paper 25/86. DOI 10.5089/9798229010122.001](https://doi.org/10.5089/9798229010122.001) — uso: investigación aplicada que inspira el ejercicio

<!-- papers:inicio -->

---

## 📜 Papers que fundamentan esta clase

> Bloque generado por `python scripts/link_papers_to_classes.py`. La fuente es [`papers/catalog/papers.json`](../../../papers/catalog/papers.json).

| Paper | Año | Qué desbloqueó | Miniatura |
|---|---:|---|---|
| [P86 · La competición M4: resultados, hallazgos, conclusiones y camino a seguir](../../../papers/foundational/P86_m4/README.md) | 2018 | Cien mil series y sesenta y un métodos para responder empíricamente qué funciona al predecir series temporales — y la respuesta incomoda a todo el mundo. | [notebook](../../../notebooks/papers/P86_m4.ipynb) |

Cada ficha explica el problema anterior, la matemática mínima, los límites y los errores de atribución más frecuentes. Para leerlas con método: [cómo leer un paper de IA](../../../papers/guides/COMO_LEER_UN_PAPER_DE_IA.md) · [anexos matemáticos](../../../papers/annexes/README.md).
<!-- papers:fin -->
<!-- bibliografia:inicio -->

---

## 📚 Bibliografía de apoyo

> Bloque generado por `python scripts/link_sources_to_classes.py`. Cada obra lleva su localizador verificado en [`sources/bibliography.json`](../../../sources/bibliography.json).

Los papers dicen **de dónde salió** el mecanismo. Estas obras lo **desarrollan** con el espacio que una clase no tiene: teoría completa, demostraciones y ejercicios.

| Obra | Edición | Localizador | Papel en esta clase |
|---|---|---|---|
| Hastie, Trevor, Tibshirani, Robert y Friedman, Jerome — *The Elements of Statistical Learning* | 2.ª · 2009 | [ISBN 9780387848570](https://openlibrary.org/isbn/9780387848570) · [web de la obra](https://hastie.su.domains/ElemStatLearn/) | obra de referencia de la parte 03 · toda la parte |
| James, Gareth et al. — *An Introduction to Statistical Learning* | 2021 | [ISBN 9783031387470](https://openlibrary.org/isbn/9783031387470) · [web de la obra](https://www.statlearning.com/) | obra de referencia de la parte 03 · toda la parte, nivel introductorio |
| Murphy, Kevin P. — *Probabilistic Machine Learning* | 2022 | [ISBN 9780262046824](https://openlibrary.org/isbn/9780262046824) · [web de la obra](https://probml.github.io/pml-book/) | obra de referencia de la parte 03 · fundamentos probabilísticos del aprendizaje |
<!-- bibliografia:fin -->

---

## ⬅️ Clase anterior

[044 — Detección de anomalías](../../part-03-classical-machine-learning/044-deteccion-de-anomalias/README.md)

## ➡️ Siguiente clase

[046 — Sistemas de recomendación](../../part-03-classical-machine-learning/046-sistemas-de-recomendacion/README.md)
