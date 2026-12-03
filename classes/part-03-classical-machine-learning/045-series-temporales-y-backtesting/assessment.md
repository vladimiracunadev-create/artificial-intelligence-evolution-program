
# Evaluación — 045 Series temporales y backtesting

## ❓ Preguntas

1. Define series temporales y backtesting sin usar una marca o framework como definición.
2. Explica la relación entre series, ventana, backtesting, forecasting.
3. Ejecuta `lab.py` dos veces con la misma semilla. ¿Qué debe conservarse?
4. Identifica una afirmación permitida y una afirmación exagerada sobre el resultado.
5. Propón una prueba negativa o un caso límite.

## 🌫️ Predicción bajo incertidumbre

- Señala la fuga de información del experimento y cómo la detectarías sin ver el código.
- ¿Por qué un modelo con poco error dentro de muestra falla tras un cambio de régimen?

## 📈 Debt-at-Risk (datos sintéticos)

- ¿Por qué un backtest con la deuda del año t parecería mejor de lo que sería en uso real?
- Ejecuta el código de la ampliación y justifica una conclusión que no exceda los datos.

La solución de referencia está en `notebook_solution.ipynb` y en el README.

## 💱 Predicción de spread (datos sintéticos)

- ¿Por qué el ejemplo de US$6.000 millones no da spreads predichos para los años 4 y 5?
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
