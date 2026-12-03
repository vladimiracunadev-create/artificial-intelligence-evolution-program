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
| 025 | Ampliación conceptual | aprendizaje probabilístico, tipos de incertidumbre |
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

## 8. Límites

Un proceso generador diseñado a mano decide en buena parte quién gana: aquí es casi lineal
y eso favorece a la regresión. No hay variables instrumentales, causalidad, retardos de
publicación, búsqueda de hiperparámetros ni datos reales. Los algoritmos son didácticos,
no sustitutos de una biblioteca auditada.

## Fuentes

- Koenker y Bassett (1978): [DOI 10.2307/1913643](https://doi.org/10.2307/1913643)
- Adrian, Boyarchenko y Giannone (2019): [DOI 10.1257/aer.20161923](https://doi.org/10.1257/aer.20161923)
- Gneiting y Raftery (2007): [DOI 10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437)
