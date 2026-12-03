
# Evaluación — 047 Métricas, calibración, sesgo y costo de error

## ❓ Preguntas

1. Define métricas, calibración, sesgo y costo de error sin usar una marca o framework como definición.
2. Explica la relación entre métricas, calibración, fairness, costo.
3. Ejecuta `lab.py` dos veces con la misma semilla. ¿Qué debe conservarse?
4. Identifica una afirmación permitida y una afirmación exagerada sobre el resultado.
5. Propón una prueba negativa o un caso límite.

## 🌫️ Predicción bajo incertidumbre

- ¿Por qué un AUROC alto no demuestra alerta temprana? Usa la línea base de inicios.
- Distingue discriminación de calibración con dos métricas del laboratorio.

## 📈 Debt-at-Risk (datos sintéticos)

- Si el DaR de un país es 90 %, ¿cuál es su probabilidad de incumplimiento?
- Ejecuta el código de la ampliación y justifica una conclusión que no exceda los datos.

La solución de referencia está en `notebook_solution.ipynb` y en el README.

## 💱 Predicción de spread (datos sintéticos)

- Si el mercado solo refinancia 50 %, ¿sobre qué monto calculas intereses y qué pasa con el resto?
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
