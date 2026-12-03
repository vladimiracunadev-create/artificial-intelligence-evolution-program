# 🗃️ Política de datasets

- No se guardan datasets grandes en Git.
- No se generan datos sintéticos para ocultar una descarga fallida.
- Cada fuente tiene URL, uso y estado de licencia.
- La licencia debe revisarse nuevamente para la versión descargada.
- Los splits oficiales se respetan cuando existen.
- Ajustes, vocabularios y transformaciones se aprenden solo con train.
- Datos sensibles requieren base legal, minimización y controles.

Consulta `datasets/catalog.yaml`.

## Datos sintéticos por diseño

La política anterior prohíbe sustituir en silencio una descarga fallida. Otra cosa es un
panel sintético **declarado**: `ai_evolution.risk.synthetic_panel(semilla)` genera el del
[caso de riesgo e incertidumbre](case-studies/RIESGO_SOBERANO_E_INCERTIDUMBRE.md). `ai_evolution.debt_risk.debt_panel(semilla)` genera, aparte, deuda/PIB sintética en
% del PIB para el experimento Debt-at-Risk. `ai_evolution.spread_risk.spread_panel(semilla)` genera spreads sintéticos en puntos
básicos. No se
guarda ningún archivo: la semilla y el código lo reproducen.
