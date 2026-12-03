
# Evaluación — 038 Regresión lineal, regularización y diagnóstico

## ❓ Preguntas

1. Define regresión lineal, regularización y diagnóstico sin usar una marca o framework como definición.
2. Explica la relación entre regresión, L1, L2, residuos.
3. Ejecuta `lab.py` dos veces con la misma semilla. ¿Qué debe conservarse?
4. Identifica una afirmación permitida y una afirmación exagerada sobre el resultado.
5. Propón una prueba negativa o un caso límite.

## 🌫️ Predicción bajo incertidumbre

- ¿Qué minimiza la pérdida pinball y por qué no se compara con el RMSE de otra tarea?
- Un modelo tiene menor pinball y peor cobertura. ¿Qué concluyes y qué pedirías?

## 📈 Debt-at-Risk (datos sintéticos)

- ¿Por qué corregir el cruce no demuestra que el P95 esté bien estimado?
- Ejecuta el código de la ampliación y justifica una conclusión que no exceda los datos.

La solución de referencia está en `notebook_solution.ipynb` y en el README.

## 💱 Predicción de spread (datos sintéticos)

- ¿Por qué el índice `spread` del experimento A no sirve como spread en pb?
- Ejecuta el código de la ampliación y justifica una conclusión que no exceda los datos.

La solución de referencia está en `notebook_solution.ipynb` y en el README.

## 🏆 Reto verificable

Amplía el resultado del laboratorio con una clave `student_extension` que incluya:

- el supuesto que estás probando;
- una medición o comprobación;
- la conclusión;
- una limitación.

## ✅ Criterio de aceptación

- [ ] `lab.py` termina con código 0.
- [ ] El resultado contiene `kind`, `seed`, `evidence` y `limitations`.
- [ ] La extensión no modifica el comportamiento de otras clases.
- [ ] La interpretación referencia datos impresos por el laboratorio.
- [ ] Se declara al menos un riesgo o condición de no uso.

---

> [⬅️ Volver a la clase](README.md) · [📚 Índice de la parte](../README.md)
