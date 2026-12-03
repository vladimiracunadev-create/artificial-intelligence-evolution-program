# 📜 Changelog

Este proyecto sigue Versionado Semántico y conserva hechos históricos.

## 🏷️ Política de versiones y releases

- **Fuente canónica de la versión:** `pyproject.toml`. Los otros cuatro
  marcadores —`curriculum.yaml`, `src/ai_evolution/__init__.py`,
  `apps/android/package.json` y el badge del README— deben coincidir con él;
  `tests/test_program.py::VersionCoherenceTests` falla en CI si divergen.
- **Cada versión de este changelog tiene su tag** `vX.Y.Z` apuntando al commit
  que la introdujo. Los tags anteriores a 0.4.3 se crearon retroactivamente en
  esa fecha, sobre sus commits reales.
- **No toda versión tiene una release publicada en GitHub.** Las releases marcan
  hitos que valen la pena descargar; los tags marcan todas las versiones.
- **No toda mejora sube versión.** Un cambio que solo toca documentación entra en `main` sin
  bumpear: subir versión obliga a rehacer el About, los conteos de toda la documentación y a
  recompilar los cinco binarios, y eso solo se justifica cuando cambia algo que se distribuye.
- Los conteos que aparecen en cada entrada son los de **esa** versión. Para el
  estado actual, mira el [roadmap](ROADMAP.md) o ejecuta `ai-evolution validate`.

## 0.19.0 — 2026-12-03

### Spread en puntos básicos y refinanciamiento

- Experimento `risk_spread` (módulo `spread_risk.py`) con spreads sintéticos, siete modelos,
  cuatro horizontes, abstención y un escenario de US$6.000 millones que separa predicción,
  supuesto y cálculo. Ampliaciones en las clases 038, 041, 045, 047, 149, 154, 167 y 169.

## 0.18.0 — 2026-12-03

### Debt-at-Risk: predicción distribucional

- Cuarto experimento (`risk_debt`, módulo `debt_risk.py`) con deuda/PIB sintética, seis
  modelos de cuantiles, tres horizontes, cambio de régimen contrafactual y economías no
  vistas. No reproduce la investigación del FMI que lo inspira.
- Ampliaciones en las clases 025, 038, 041, 045, 047, 154, 167 y 169 (README, evaluación y
  tres notebooks) y sección propia en el caso de riesgo.
- Corregidos textos de los notebooks 038 y 047 que describían su laboratorio anterior.
- La verificación del APK espera ahora las 199 páginas de clases (184 clases y 15 índices).

### Predicción, riesgo e incertidumbre

- Tres experimentos reproducibles sobre un panel sintético (predicción puntual, cuantil
  extremo y episodios de tensión) con los motores `risk_point`, `risk_quantile` y
  `risk_tension` en las clases 045, 038 y 047, sin dependencias nuevas.
- Ampliaciones en las clases 025, 041, 044, 149, 154, 167 y 169 y un caso de estudio que
  separa lo usado en la tesis econométrica de referencia de lo añadido por el programa.
- Actualizadas las acciones de GitHub y el rango de `pypdf` propuestos por Dependabot.

### Actualización tecnológica y de privacidad — 2026-10-05

- El programa pasa a **184 clases y 552 notebooks de clase**. La nueva clase 183
  cubre inferencia privada, computación confidencial, TEE, remote attestation y
  liberación condicionada de claves; el capstone final pasa a ser la clase 184.
- Un motor `confidential_inference` contrasta una evidencia aprobada con una imagen
  alterada y falla cerrado, declarando que no ejecuta hardware confidencial real.
- Se amplían identidad y autorización de agentes, presupuestos temporales, agentes
  persistentes, observabilidad de wakeups, fidelidad de preferencias y A2A 1.1.
- Seguridad incorpora destilación adversarial y extracción coordinada de razonamiento;
  gobernanza incorpora el código europeo final de marcado y etiquetado de contenido IA.
- El roadmap separa trabajo entregado de señales que solo deben promoverse cuando
  exista especificación estable, guía final o replicación independiente.

### La frontera de 2026 entra sin deformar el núcleo

- La vigilancia del 22 de septiembre incorpora investigación automatizada
  supervisada, ciencia con verificación formal, interpretabilidad de espacios
  latentes e informes estructurados de desalineación como temas `emerging`.
- Las clases 167, 170, 178 y 181 conectan esos resultados con explicabilidad,
  auditoría, agentes de código e IA para ciencia, dejando explícito que son
  resultados recientes del emisor y no conocimiento consolidado.
- Los lanzamientos de modelos y funciones de voz se registran como ruido
  descartado: cambian productos, no los mecanismos pedagógicos del programa.

## 0.17.0 — 2026-09-10

### Clases sensibles al cambio tecnológico con ingeniería propia

- Las clases 087, 122, 132, 134, 164 y 170 dejan de reutilizar simulaciones
  genéricas: ahora tienen motores específicos para ciclo de vida de servicios LLM,
  evaluación de agentes, MCP, A2A, seguridad agéntica y evidencia de gobernanza.
- Sus notebooks, evaluaciones y prácticas se alinean con el problema explicado en
  cada clase y conservan el contrato reproducible `result`/`evidence`/`limitations`.
- MCP se actualiza a la especificación 2026-07-28; A2A, a 1.0; seguridad, a OWASP
  Agentic 2026; y gobernanza incorpora las fechas de aplicación del AI Act europeo.

### Mantenimiento verificable de la frontera y runtimes

- `frontier/current-topics.yaml` registra versión de especificación, madurez y
  fecha de revisión; `scripts/check_frontier.py` impide que ese conocimiento rápido
  caduque silenciosamente y ahora forma parte de CI y del pre-push.
- CI amplía Python hasta 3.14. Android migra a Capacitor 8, Node 22–26 y builds
  reproducibles con `npm ci`; el lockfile queda libre de vulnerabilidades conocidas.
- La suite ejecuta los 366 notebooks de recorrido y solución, además de comprobar
  que las seis clases rápidas usan sus motores especializados.

### Publicación coherente

- GitHub Pages deriva de la versión canónica tanto la versión visible de la portada
  como la clave de caché de la PWA; una prueba evita publicar portada, catálogo y
  service worker con versiones distintas.
- El tag `v0.17.0` activa un único flujo de release que construye las aplicaciones
  Windows y Android, verifica sus siete entregables y checksums y publica la release
  solo si el conjunto está completo.
- Las Actions de checkout, Node, Java, preparación del SDK Android y Pages quedan
  actualizadas y fijadas por SHA. El SDK 36 ya no depende de que `sdkmanager`
  venga preinstalado incidentalmente en la imagen del runner.
- El workflow y la guía pasan a JDK 21, que exige el compilador de Capacitor 8.5.
  El CLI permanece deliberadamente en 8.4.3 porque 8.5.1 incorpora una cadena
  vulnerable (`xcode` → `uuid`); `npm audit` vuelve a cero vulnerabilidades.

## 0.16.0 — 2026-08-19

### Además del paper, el libro: bibliografía de apoyo en las 183 clases

La 0.15.0 dejó el registro de fuentes montado y verificado, pero lo que llegaba al lector era una
tabla de contadores. Un contador no dice con qué se estudia. Esta versión convierte el registro en
lo que tiene que ser: **la bibliografía que sostiene el contenido**.

**Cada clase muestra su bibliografía de apoyo.** Bloque generado en las 183 clases, entre
marcadores, junto al de papers:

- las **obras que la clase cita**, con autoría, edición, localizador y el capítulo cuando la
  propia cita lo indica;
- la **obra de referencia de su parte**, para que ninguna clase se quede solo con papers;
- las **normas y documentación oficial** que aplica, cuando las hay.

Los papers dicen de dónde salió el mecanismo; estas obras lo desarrollan con el espacio que una
clase no tiene. 103 de las 183 clases ya citaban al menos un libro; las
80 restantes lo reciben de [`sources/support_map.json`](sources/support_map.json).

**El mapa parte → obra.** `support_map.json` es el único fichero curado a mano del directorio, y
no contiene ni un ISBN ni un título: solo identificadores del registro, el alcance y por qué esa
obra sostiene esa parte. El criterio es mapear el manual que las clases de esa parte ya citan;
donde no había ninguno —evaluación, seguridad y gobernanza— se mapea el texto de referencia del
área y la nota dice qué cubre. El verificador rechaza cualquier obra del mapa sin ISBN-13 con
dígito de control válido.

**El README ya no muestra un panel de estadísticas**, sino qué obra sostiene cada una de las 15
partes, con su ISBN enlazado. Las cifras del registro se van a
[`sources/BIBLIOGRAFIA.md`](sources/BIBLIOGRAFIA.md), que es donde una cifra de bibliografía
significa algo, y siguen generándose desde el registro: no se escriben a mano.

**Nuevas obras y datos que aporta el catálogo, no la memoria:**

- se añade Manning, Raghavan y Schütze, *Introduction to Information Retrieval* —que las clases ya
  citaban— como obra de referencia de la parte de recuperación y memoria;
- los ISBN que las editoriales publican **en la ruta de la URL** (MIT Press, O'Reilly) se toman de
  ahí, se les comprueba el dígito de control y se resuelven en Open Library: 6 obras
  ganan localizador por esa vía;
- autoría, editorial y año de los libros se rellenan **desde la ficha de Open Library**, no desde
  la memoria de nadie; para las pocas obras cuya ficha no trae autoría hay una tabla declarada en
  `scripts/build_sources.py`, que nunca toca el localizador;
- dos obras que se citaban con dos títulos distintos —*The Book of Why* y *Probabilistic Reasoning
  in Intelligent Systems*— pasan a ser una sola entrada con las dos formas como alias.

**Verificación.** `scripts/link_sources_to_classes.py` genera el bloque y lo comprueba con
`--check` en CI; `scripts/verify-sources` añade tres controles que bloquean: que toda parte declare
obra de referencia, que esa obra exista en el registro con ISBN-13 válido, y que el bloque de cada
clase coincida con el registro. Ninguna clase puede quedarse sin bibliografía de apoyo sin que CI
lo diga.

Estado del registro: **615 entradas**, 585 verificadas contra su autoridad y
30 pendientes con motivo declarado.

## 0.15.0 — 2026-08-19

### El registro general de fuentes: de qué idea viene cada clase, a qué fuente sostiene cada afirmación

El [eje de papers](papers/README.md) cubría el canon histórico —148 fichas— y sigue intacto: este
cambio **no toca** `papers/catalog/papers.json`. Lo que faltaba era el resto del aparato: las
clases usaban 973 fuentes distintas (608 enlaces + 365 obras en cursiva) y solo el
**15,3 %** estaba declarado en algún registro. La práctica —Anthropic *Building effective agents*,
la documentación de scikit-learn, NIST AI RMF, OWASP LLM Top 10, AIMA, Jurafsky y Martin— se citaba
sin registrar.

**El registro.** [`sources/bibliography.json`](sources/bibliography.json): 617 entradas
(35 libros, 344 artículos, 34 normas, 204 documentación) que **incluyen
por referencia** el catálogo de papers sin modificarlo. Cobertura de lo que las clases usan de
hecho: **15,3 % → 100 %**. Cada entrada exige un localizador resoluble —ISBN-13 con dígito de
control válido, DOI, o URL https de la fuente primaria con fecha de consulta— y lo que no resuelve
queda `pendiente` **con su motivo**, nunca borrado ni completado a ojo.

**Resolución en red, contra las autoridades.** 584 entradas verificadas: DOI contra
`api.crossref.org` y contra el sistema de handles de `doi.org` (los DOI de arXiv son de DataCite y
Crossref no los conoce), ISBN contra `openlibrary.org` comparando título y autor, y un GET a cada
URL de norma y documentación. Cuando Crossref devuelve metadatos, **sustituyen** a los que se habían
derivado del texto de la cita: título, autores, año y revista salen del editor, no de una lectura
del markdown.

**Dos capas separadas a propósito:**

| Herramienta | Qué comprueba | Dónde corre |
|---|---|---|
| `scripts/verify-sources` | esquema, dígito de control, forma canónica del localizador, cobertura, entradas huérfanas, bloques de fuentes repetidos y las cifras del README | **CI, y bloquea**; sin red |
| `scripts/refresh-sources` | resuelve ISBN, DOI y URL contra sus autoridades y actualiza `verified_on` y `accessed` | manual; **nunca en CI** |

Si la red entrara en CI, el CI se volvería inestable y se acabaría ignorando. Por eso `verify-sources`
es offline y determinista, y `refresh-sources` reporta lo que dejó de resolver **sin borrarlo**.

**Las cifras del README las escribe el verificador.** `python scripts/verify-sources --write`
rellena el bloque entre `<!-- sources:inicio -->` y `<!-- sources:fin -->` y la insignia del
registro, que convive con la de 148 papers: son dos cifras distintas y ambas ciertas. Si alguien
las edita a mano, CI falla.

**Cada clase declara el uso de cada fuente.** 896 citas de 172 clases pasan a decir
para qué sirve la fuente ahí, con un vocabulario controlado y derivado del tipo de entrada
(`fuente primaria del mecanismo estudiado`, `marco normativo de referencia`, …). Las 103 citas
que ya traían su propia explicación se dejan **intactas**. El vocabulario es mecánico a propósito:
redactar un motivo distinto para cada par (clase, fuente) exigiría inventarlo.

**Dos defectos de extracción que el registro dejó a la vista:**

- Los DOI antiguos de Elsevier llevan paréntesis —`10.1016/0004-3702(75)90019-3`— y cualquier
  extractor que corte la URL en el primer `)` produce un localizador roto. La extracción ahora
  equilibra paréntesis y deshace los escapes `%NN`, así que `…3702%2875%29…` y `…3702(75)…` son la
  misma fuente.
- Normalizar la URL a minúsculas para comparar está bien; **guardar** el localizador en minúsculas
  no: `torch.nn.Conv2d`, `ElemStatLearn` y `QAI/qai.pdf` viven en servidores sensibles a
  mayúsculas. La clave se compara en minúsculas; el localizador conserva la URL de la cita.

**Lo que queda pendiente y por qué:** 33 entradas de 617 (5,3 %), cada una con su motivo:

| Pendientes | Motivo |
|---:|---|
| 13 | artículo publicado en actas o revista **sin DOI** (JMLR, NeurIPS Proceedings): el localizador existe, pero no en la forma canónica que el registro exige |
| 7 | libro sin edición en Open Library que coincida **en título y autor**: se prefiere el hueco declarado a un ISBN de otra edición |
| 7 | el servidor **rechaza clientes automatizados** (HTTP 403: ISO, MIT Press, O'Reilly, CISA, ACM). Un 403 de un filtro antibot no es prueba de que la fuente no exista, y tampoco es prueba de que exista |
| 3 | la fuente primaria **solo responde sin TLS** (http): `jmc.stanford.edu` y `amd.com` |
| 2 | Open Library no respondió en ninguna de las tandas |
| 1 | HTTP 405 en `dspace.mit.edu` |

Se reintentan con `make sources-refresh`, que **nunca borra**: lo que dejó de resolver se
reporta y se queda.

## 0.14.1 — 2026-08-19

### Revisión integral: lo que la documentación afirmaba y lo que el repositorio hacía

Versión correctiva. No añade contenido: reconcilia lo que el repositorio **dice** con lo que
**es**, y arregla dos defectos de generador que llevaban tiempo produciendo enlaces rotos sin que
nada los detectara.

**Coherencia de conteos.** Once ficheros afirmaban cifras de eras anteriores. El README arrastraba
varias de la época de 52 papers —«60 notebooks», «52 motores», «451 páginas»— y una de cuando el
sitio tenía 67 páginas del eje. También RECRUITER, INSTALL, `docs/ARCHITECTURE.md`,
`papers/ROADMAP.md` y el agente actualizador. Las cifras que aparecen bajo los encabezados
`✅ 0.8.0 / 0.9.0 / 0.10.0 (entregado)` del roadmap narran lo que ocurrió entonces y **se
conservan intactas**.

**Enlaces.** 9 783 internos del repositorio y 6 825 del sitio, todos verificados. Cuatro clases de
defecto:

| Defecto | Alcance |
|---|---|
| Anclas a secciones de anexo **que no existen** —inventadas al escribir el puente matemático— | 14, cuatro de ellas de la tanda 2 |
| DOI con paréntesis **sin escapar en el destino** del enlace: un parser estricto corta la URL en el primer `)` | 20 |
| DOI **incorrectos**, verificados contra Crossref | 2 |
| DOI registrado pero que el editor **no resuelve** (Bloom 1984 en JSTOR) | 1 |

Las anclas inventadas se remapearon a secciones reales y se reescribió el texto del puente para que
declare lo que la sección realmente cubre. Los dos DOI incorrectos eran Piccinini (2004) y
Heckerman y Shortliffe (1992).

**Dos defectos de generador**, que son la causa de que lo anterior pasara desapercibido:

- `scripts/generate_site.py` declaraba en su propio docstring que calcula el ancla «al estilo de
  GitHub» y colapsaba `\s+` a un solo guion, cuando GitHub sustituye **cada** espacio. Un
  encabezado con raya —«Paso 3 — Normalizar»— quedaba con un guion en el sitio y dos en GitHub, y
  el enlace caía al principio de la página en vez de a su sección. Además tenía el número de papers
  **codificado a 52**; ahora se lee del catálogo.
- `site/index.html` es un fichero escrito a mano que el generador nunca reescribe. Llevaba desde la
  0.11.0 anunciando 52 papers y 609 notebooks, y así estaba publicado.

**About de GitHub.** Estaba corrupto además de desactualizado: `ðŸ§ `, `matemÃ¡ticos`, `espaÃ±ol`.
Se corrigió construyendo el JSON en Python y aplicándolo con `gh api --input`, sin pasar el texto
por el shell —que es exactamente como se corrompió— y verificando los bytes releídos de la API. Los
topics incorporan los temas de la tanda 3; como GitHub limita a 20, se retiran cinco redundantes
(`notebooks`, `education`, `learning-path`, `python` y `ai-agents`).

**PDFs.** Regenerados los 148 individuales y el del eje, que tiene **1 230 páginas** — la cifra que
ahora declara `papers/ROADMAP.md`.

Sin mojibake en el repositorio: 1 799 ficheros escaneados, 0 afectados.

## 0.14.0 — 2026-08-18

### El eje de papers pasa de 117 a 148: percepción, medios, agentes operativos y gobernanza

Las dos tandas anteriores cerraron el pasado del campo y su operación. Quedaban **37 clases sin un
solo paper**, y la lectura cómoda —«son todas de proyecto»— era falsa: solo 11 lo eran. Las otras 26
tenían fuente primaria evidente y nadie la había escrito.

Esta versión añade **31 papers (P118–P148)** en cuatro rutas nuevas. Cobertura: de **146 a 171
clases** enlazadas de 183, y de 218 a **251 enlaces**.

| Ruta nueva | Papers | Recorre | Clases que cierra |
|---|---:|---|---|
| `ruta_percepcion` | P118–P126 (9) | BPE 2016 · WaveNet 2016 · GCN 2017 · MobileNets 2017 · Tacotron 2 2018 · SentencePiece 2018 · GAT 2018 · LayoutLM 2020 · Donut 2022 | 056, 063, 068, 071, 073 |
| `ruta_medios` | P127–P133 (7) | Jukebox 2020 · NeRF 2020 · MusicLM 2023 · VALL-E 2023 · marcas de agua 2023 · Gaussian Splatting 2023 · colapso de modelo 2024 | 093, 094, 096, 097, 098 |
| `ruta_agentes_operativos` | P134–P140 (7) | Saltzer-Schroeder 1975 · Hearsay-II 1980 · red de contratos 1980 · metarrazonamiento 1991 · KQML 1994 · niveles de automatización 2000 · MapReduce 2004 | 119–121, 126, 128, 130, 134 |
| `ruta_gobernanza` | P141–P148 (8) | Bloom 1984 · olvido catastrófico 1989 · privacidad diferencial 2006 · Sommer-Paxson 2010 · EWC 2017 · federado 2017 · world models 2018 · auditoría interna 2020 | 165, 169, 170, 174, 176, 177, 179, 180 |

Cada paper trae el contrato completo del eje: entrada en el catálogo con fuente primaria verificada,
**ficha de 18 secciones** escrita a mano, **motor determinista** propio y los derivados generados.
Son **31 motores nuevos** (148 en total) y **31 notebooks nuevos** (156 en total).

Las 31 fuentes se verificaron antes de escribir: 21 contra Crossref por DOI y 10 contra la API de
arXiv. Un candidato cambió por esa verificación —el DOI de AI Magazine de Zilberstein no resuelve,
así que la clase 121 se ancla en Russell y Wefald (1991)—.

### Veintiuna correcciones: que el número sostenga la frase

La disciplina de las dos tandas anteriores se mantiene. Veintiún motores se reescribieron porque su
evidencia afirmaba algo que su propia salida desmentía. Cinco eran **defectos de programación**, no
de redacción:

| Motor | El defecto |
|---|---|
| `olvido_catastrofico` | `[random.Random(s).gauss(0,1) for _ in range(D)]` crea un generador **nuevo por elemento**: las dos «reglas» eran vectores constantes y por tanto **la misma tarea** (coseno 1,000). Además el conjunto de prueba tenía otra regla que el de entrenamiento |
| `mapreduce` | usaba `hash()` de Python, **aleatorizado por proceso**: el motor no habría sido determinista entre ejecuciones |
| `world_models` | argumento por defecto mal enlazado: `TypeError` al ejecutar |
| `bpe` | el vocabulario se construía de las segmentaciones y no de la tabla de fusiones, que es lo que en BPE garantiza cobertura total |
| `niveles_de_automatizacion` | cada nivel sorteaba **su propio** conjunto de errores, así que las detecciones no eran comparables entre niveles |

Y dieciséis afirmaciones que los números no sostenían:

| Motor | Decía | Medía |
|---|---|---|
| `jukebox` | 23,8 s son «la canción entera» | la canción dura **240 s** |
| `musiclm` | la ventana acústica no ve el motivo | **sí lo veía**; y el «motivo visible» era la propia reexposición |
| `marcas_de_agua` | «un tuit no se puede marcar» | 25 tokens → **30/30** detectados |
| `colapso_de_modelo` | las colas desaparecen | **crecían** |
| `gaussian_splatting` | 174 626× más rápido | conteo bruto irreal frente al ~1000× medido |
| `gcn` | con 20 capas la exactitud cae | seguía en **1,0** |
| `tacotron` | la compresión del mel lo hace tratable | solo **3,2×** |
| `gat` | limpio, atención y media «casi lo mismo» | la media era **mejor** |
| `wavenet` | μ-law da más resolución en amplitudes bajas | **empate** (7 y 7) |
| `pizarra` | la pizarra reconstruye la frase | resolvía **2 de 4**; y la «tubería» era idéntica a la pizarra |
| `ewc` | «B no se resiente» y «con λ=60 A se conserva» | B caía 0,975→0,725 y con λ=60 **ambas** al azar |
| `federado` | la heterogeneidad degrada el resultado | **0,993 frente a 0,993** |

En cuatro casos el hallazgo honesto resultó más interesante que la afirmación original y se dejó
como está:

- **`colapso_de_modelo`** tiene **dos** componentes, no uno: la distribución se estrecha (rango 3,2×
  menor) **y deriva** (media −0,087 → −1,447). Ese segundo efecto es el que hace el fenómeno
  indetectable desde dentro, porque cada generación ajusta bien los datos que recibe.
- **`gat`**: con el grafo limpio, promediar uniformemente es **mejor** que atender. Atender cuesta
  algo cuando no hay ruido que filtrar.
- **`ewc`** no conserva las dos tareas gratis: A se recupera de 0,655 a 0,97 y **B paga 0,25
  puntos**. Es un intercambio explícito, que es justamente la aportación del método.
- **`federado`** resistió todos los intentos de romperlo: incluso con cada cliente viendo **una sola
  clase** llega a 0,988, porque veinte clientes simétricos y un modelo lineal promedian limpiamente.
  El motor **declara en su propia evidencia** que no reproduce el fallo por heterogeneidad, y por
  qué.

### Nota sobre alcance

Los 148 papers cubren 171 de las 183 clases. De las 12 restantes, 10 son de proyecto y una es el
capstone: su fuente es el material propio del programa. Las otras —panorama del ecosistema de
cómputo y vigilancia de la frontera— se dejan fuera a propósito: anclarlas en un artículo
fundacional sería forzado, y se declara en vez de fingir cobertura.

## 0.13.0 — 2026-08-17

### El eje de papers pasa de 86 a 117: probabilidad, IA encarnada y operación

La versión anterior cerró el pasado del campo —fundamentos, IA simbólica y aprendizaje clásico—.
Quedaban tres huecos de otra naturaleza: **decidir sin certeza**, **salir de la pantalla** y
**sostener el sistema cuando ya está en producción**. Las partes 11 y 12 completas —23 clases—
no tenían un solo paper asociado, y la parte 02 solo tenía dos.

Esta versión añade **31 papers (P87–P117)** en tres rutas nuevas. Cobertura: de **116 a 146
clases** enlazadas de 183, y de 185 a **218 enlaces**.

| Ruta nueva | Papers | Recorre | Clases que cierra |
|---|---:|---|---|
| `ruta_probabilistica` | P87–P95 (9) | Bayes 1763 · Cox 1946 · Metropolis 1953 · Kalman 1960 · Dempster-Laird-Rubin 1977 · Pearl 1988 · Kirkpatrick 1983 · Blei 2003 · Pearl 2009 | 025–027, 032–036 |
| `ruta_encarnada` | P96–P106 (11) | Denavit-Hartenberg 1955 · Khatib 1986 · Brooks 1986 · LaValle 1998 · Thrun 2005 · Ross 2011 · Levine 2016 · Schulman 2017 · Tobin 2017 · WebArena 2023 · OSWorld 2024 | 136–146 |
| `ruta_operacion` | P107–P117 (11) | Dapper 2010 · Brewer 2012 · Dean-Barroso 2013 · Gama 2014 · Sculley 2015 · Breck 2017 · Henderson 2018 · Mitchell 2019 · Gebru 2021 · Zamfirescu-Pereira 2023 · AgentBench 2023 | 148–156, 158, 159 |

Cada paper trae el contrato completo del eje: entrada en el catálogo con fuente primaria fechada,
**ficha de 18 secciones** escrita a mano, **motor determinista** propio y los derivados generados
—notebook de 17 momentos, evaluación, guía de instructor, guía de estudiante, PDF y página de
sitio—. Son **31 motores nuevos** (117 en total) y **31 notebooks nuevos** (125 en total).

### Los motores dicen lo que sus números sostienen

Trece motores se reescribieron durante la revisión porque su evidencia afirmaba algo que su propia
salida desmentía. La disciplina es la misma que la versión anterior estableció, y deja constancia
porque la distinción entre evidencia y narrativa es materia evaluable del programa:

| Motor | Lo que afirmaba | Lo que decían sus números | Qué se hizo |
|---|---|---|---|
| `algoritmos_geneticos` | el óptimo engañoso atrapa a la población | el «cebo» era el óptimo global | trampa real de 4 y de 10 bits; se reporta que escapa de la primera y no de la segunda |
| `aco` | las hormigas mejoran sobre la heurística voraz | la voraz ya era óptima | instancia donde la voraz falla; se mide la convergencia de feromona |
| `pso` | sin componente cognitivo el enjambre se degrada | la ablación no empeoraba | se barren las dos ablaciones y se reporta cuál sí pesa |
| `subsuncion` | la capa reactiva evita el obstáculo | el salto aterrizaba encima | geometría corregida y verificación de la trayectoria completa |
| `slam` | SLAM mejora sobre la odometría sola | SLAM salía peor | signos del filtro de Kalman corregidos |
| `dagger` | el experto corrige hacia el centro del carril | **el experto estaba invertido** | corregido; ahora la política aprendida converge |
| `ppo` | el recorte satura la actualización | no se mostraba ninguna saturación | se barre el cociente de probabilidad y se exhibe la meseta |
| `seguridad_fisica` | la distancia de frenado acota la velocidad | 1 cm de frenado: todo lo superaba | distancias realistas; ahora la restricción muerde |
| `resiliencia` | AP diverge y CP no | se medía **después** de reconciliar: cero en ambas | se mide durante la partición |
| `cola_larga` | la cobertura baja el p99 | bajaba el p50, no el p99 | se reporta el efecto real y por qué la cola sobrevive |
| `hojas_de_datos` | — | faltaba el prefijo `f`: imprimía la expresión literal | corregido |
| `trazabilidad` | con más semillas la diferencia se hace pequeña | no se medía la magnitud | se mide diferencia media y máxima por número de semillas |
| `agentops` | la longitud distingue éxito de fallo | los pasos se sorteaban al azar | la longitud depende del modo de fallo, y se reporta el contraste con el bucle repetitivo |

### Correcciones de infraestructura

- `generate_papers.py` escribía la tabla de conteos de `papers/README.md` **antes** de generar los
  notebooks, con lo que el conteo quedaba una ejecución por detrás.
- `generate_site.py` asumía identificadores de dos dígitos (`P\d{2}`) y no reconocía los enlaces a
  `P100`–`P117`.
- `generate_pdfs.py` fallaba al escribir en consolas cp1252; ahora reconfigura la salida a UTF-8.
- Cuatro enlaces internos apuntaban a directorios inexistentes, deducidos del identificador en vez
  de leídos del catálogo.

### Nota sobre alcance

Los 117 papers cubren 146 de las 183 clases. Las 37 restantes son de proyecto, de laboratorio
guiado o de síntesis, donde el material propio del programa es la fuente y no hay un artículo
fundacional que anclarlas.

## 0.12.0 — 2026-08-17

### El eje de papers pasa de 52 a 86: fundamentos, IA simbólica y ML clásico

El eje cubría bien la cadena que lleva al Transformer y a los agentes. Todo lo que queda **antes**
—de dónde sale el campo y con qué método se juzga— y las dos tradiciones que el aprendizaje
profundo dejó atrás estaban sin una sola fuente primaria. Se cerraban así **97 de las 183 clases
sin ningún paper asociado**, y tres partes enteras del temario sin ninguno.

Esta versión añade **34 papers (P53–P86)** en tres rutas nuevas y cierra por completo las partes
00, 01 y 03. Cobertura: de **86 a 116 clases** enlazadas de 183, y de 145 a **185 enlaces**.

| Ruta nueva | Papers | Recorre | Clases que cierra |
|---|---:|---|---|
| `ruta_fundamentos` | P53–P63 (11) | Pearson 1901 · McCulloch-Pitts 1943 · Shannon 1948 · Turing 1950 · Dartmouth 1955 · Newell-Simon 1976 · Wooldridge-Jennings 1995 · Ioannidis 2005 · Bender 2021 · Raji 2021 · Pineau 2021 | 001–011 |
| `ruta_simbolica` | P64–P72 (9) | GPS 1959 · DPLL 1962 · Robinson 1965 · A* 1968 · STRIPS 1971 · MYCIN 1975 · Mackworth 1977 · Gruber 1993 · Garcez-Lamb 2020 | 013, 015, 018–024 |
| `ruta_clasica` | P73–P86 (14) | Lloyd 1982 · Quinlan 1986 · SVM 1995 · Kohavi 1995 · Lasso 1996 · AdaBoost 1997 · Random Forests 2001 · Two Cultures 2001 · Guyon 2003 · calibración 2005 · t-SNE 2008 · Isolation Forest 2008 · Koren 2009 · M4 2018 | 037–047 |

Cada paper trae el contrato completo del eje: entrada en el catálogo con fuente primaria fechada,
**ficha de 18 secciones** escrita a mano, **motor determinista** propio y los derivados generados
—notebook de 17 momentos, evaluación, guía de instructor, guía de estudiante, PDF y página de
sitio—. Son **34 motores nuevos** (86 en total) y **34 notebooks nuevos** (94 en total).

### Los motores dicen lo que sus números sostienen

Ocho motores se reescribieron durante la revisión porque su evidencia afirmaba algo que su propia
salida desmentía. Queda constancia de cada caso porque la distinción entre evidencia y narrativa es
materia evaluable del programa:

- **`arco_consistencia`** comparaba dos búsquedas que expandían los mismos 6 nodos. Ahora usa una
  red en cadena, donde la propiedad es fuerte y verificable: **233 nodos y 226 retrocesos sin poda
  frente a 7 nodos y 0 retrocesos** con AC-3.
- **`strips`** afirmaba que el resultado «depende del orden» de las submetas cuando los dos órdenes
  daban 1/2. La anomalía de Sussman es que **ningún** orden lineal resuelve, y existe un plan
  intercalado de 3 pasos que sí: eso es lo que ahora se mide.
- **`id3`** decía que la razón de ganancia desbanca al identificador de fila. No lo hace. Se añadió
  un atributo realista de siete valores —donde la corrección **sí** funciona— y se declara que con
  un identificador dentro no la salva ningún criterio: la solución es no incluirlo.
- **`random_forest`** afirmaba que descorrelacionar gana, y en los datos ganaba lo contrario. Ahora
  barre el número de variables por árbol y reporta las dos relaciones que **sí** son monótonas —el
  acuerdo baja, el árbol individual empeora— y que por eso existe un óptimo que hay que buscar.
- **`neurosimbolico`**, **`adaboost`**, **`validacion_cruzada`**, **`factorizacion_matricial`**:
  mismo tipo de corrección, cada uno con su rediseño de datos o de líneas base.

### Corregido

- **La tabla de conteos del eje se escribía antes de generar los notebooks**, así que en cada tanda
  nueva contaba de menos (marcaba 80 cuando había 94). Ahora se escribe después.
- **Cuatro enlaces internos rotos** en fichas nuevas por nombres de directorio supuestos
  (`P19_chinchilla`, `P17_ddpm`, `P42_adversarial_examples`); corregidos a los reales.
- El pie de navegación de **P52** apuntaba al índice; ahora encadena con P53.

### Verificación

Las **11 fuentes primarias con DOI** del bloque simbólico y las **11** del clásico se comprobaron
una a una contra la API de Crossref antes de escribirlas. Tanda de CI completa en verde: 39 tests,
`validate_repository --strict`, `generate_papers --check`, `link_papers_to_classes --check` y
`compileall`.

## 0.11.0 — 2026-08-17

### Documentación y protección de la rama

- **Especializaciones conectadas, reescrita.** Listaba 4 repositorios con una línea de rol cada
  uno. Ahora son **20**, agrupados por para qué sirven —completan el eje de IA, operación e
  infraestructura, IA aplicada a un dominio, herramientas de mantenimiento—, cada uno con icono,
  qué aporta y **qué parte concreta de este programa extiende**. Los enlaces que faltaban incluían
  matemática computacional (que desarrolla lo que los anexos comprimen), multi-cloud, MCP + Ollama
  local, ChofyAI Studio, Human Genome Labs y los laboratorios de contenedores. Cierra con cuatro
  rutas de combinación según de dónde vengas. Los 20 enlaces verificados con HTTP 200.
- **Rama `main` protegida**: prohibido el force-push y el borrado de la rama. Se descartaron los
  checks obligatorios y el flujo por pull request para no bloquear el trabajo directo sobre `main`,
  que es como se mantiene este repositorio.

### Aplicaciones publicadas

Primera release con **binarios adjuntos**, todos versionados desde `pyproject.toml` y con su
`SHA256SUMS`:

| Formato | Qué es |
|---|---|
| `setup-windows-x64.exe` | Instalador (Inno Setup): menú de inicio y desinstalador |
| `portable-windows-x64.zip` | Carpeta portable: descomprimir y ejecutar |
| `windows-x64.msi` | MSI para implantación gestionada: `msiexec /qn`, GPO, Intune |
| `windows-x64.exe` | Ejecutable único |
| `android.apk` | Android, firmado con clave de depuración |

El workflow de Windows producía **un** ejecutable; ahora produce los cuatro, con icono propio,
verificación de tamaño mínimo y —lo importante— **regenerando el sitio antes de empaquetarlo**: el
sitio viaja dentro del ejecutable y podía quedarse viejo.

### Diagramas ilegibles fuera del sitio

Las 30 directivas de estilo de los diagramas mermaid fijaban relleno oscuro **sin declarar color de
texto**. En el sitio se veían —tema oscuro—, pero en **GitHub en modo claro y en los PDF** el texto
salía oscuro sobre fondo oscuro. Ahora fijan relleno **y** texto: contraste mínimo **5,59:1**,
verificado con el cálculo de luminancia relativa de WCAG.

### Capturas en la documentación

Nuevo `scripts/generate_screenshots.py`, con dos cuidados que costaron encontrar:

- **La captura de la app nativa se acota a su ventana**, nunca a la pantalla completa: una captura
  de pantalla entera arrastra lo que haya abierto en el escritorio de quien la genera, y estas
  imágenes se publican.
- **`--window-size` de Chrome headless solo recorta la imagen**, no cambia el viewport de
  maquetación. Las capturas «de móvil» salían con el texto cortado y parecía un fallo del sitio;
  el sitio estaba bien. Ahora se renderiza dentro de un `iframe` del tamaño exacto, que sí crea
  un viewport real.

### Integridad

- **La versión 0.1.0 no tenía tag**, y el propio CHANGELOG afirma que todas lo tienen. Creado sobre
  su commit real.
- **La app de escritorio cortaba los títulos** del árbol de partes y clases: ahora la columna tiene
  ancho propio, barras de desplazamiento y la ventana arranca más ancha.
- Conteos corregidos en prosa, que el auditor de cifras no cazaba: «16 hitos» en la portada del
  sitio, «22 hitos» en la ruta del eje, «195 páginas» en el README de Android.

## 0.10.0 — 2026-08-16

### Matriz de vinculación clase ↔ paper

La relación existía en las dos direcciones —el enlace en cada ficha, el bloque de vuelta en cada
clase— pero **no había ningún sitio donde verla entera** ni comprobar su cobertura. Nueva página
generada, [`papers/catalog/MATRIZ_CLASES_PAPERS.md`](papers/catalog/MATRIZ_CLASES_PAPERS.md), con:

- **De paper a clase**: los 52, por año, con las clases que fundamenta cada uno.
- **De clase a paper**: las 86 clases enlazadas, con sus papers.
- **Cobertura por parte**, con barra visual y una nota explícita sobre por qué hay partes en cero.

Se genera desde `papers.json`, entra en el sitio (`papers/matriz.html`) y en el PDF del eje, y
`generate_papers.py --check` la vigila en CI.

### Cobertura ampliada: 86 clases

**15 enlaces nuevos** sobre los 13 papers que tenían una sola clase cuando su contexto daba para
más: el perceptrón también fundamenta la clasificación logística, Seq2Seq el reconocimiento del
habla, Voyager las capacidades portables de agente, AlphaFold el descubrimiento científico, LoRA la
transferencia y el ajuste fino.

Resultado: **52 de 52 papers con al menos una clase**, 51 con dos o más, y un máximo de 8 (RAG).
El único con una sola es DPO, cuya clase se llama literalmente «RLHF, RLAIF y DPO».

El PDF del eje pasa a **451 páginas** y el sitio a **67 páginas** del eje.

## 0.9.1 — 2026-08-16

Dos defectos del renderizador del sitio, visibles al revisar las páginas ya publicadas.

- **Ningún encabezado del sitio llevaba `id`.** Cada enlace a un apartado —los 78 puentes
  matemáticos de las fichas, el índice temático del catálogo— caía al principio de la página en
  vez de a su sección. El renderizador genera ahora anclas con el mismo algoritmo que GitHub, así
  que un `#enlace` escrito para el repositorio funciona igual en el sitio. Comprobadas las
  **264 anclas**: 0 rotas.
- **Los avisos de GitHub salían como texto literal.** `> [!TIP]`, `> [!NOTE]` y compañía se
  imprimían con los corchetes a la vista en 57 páginas. Ahora se convierten en recuadros con
  título y color por tipo.

## 0.9.0 — 2026-08-16

Dos huecos que se veían al revisar el sitio publicado: los papers no llegaban a las clases que
los necesitaban, y la línea matemática del eje no estaba conectada con las fichas.

### Enlaces rotos en el sitio publicado

**Cada enlace de una clase a su paper apuntaba a un blob de GitHub inexistente.** El catch-all de
`generate_site.py` que manda las referencias del repo a GitHub volvía a capturar los enlaces que
las reglas anteriores ya habían reescrito como páginas del sitio, porque seguían empezando por
`../papers/`. Ahora excluye lo que termina en `.html`. Comprobados los **3 628** enlaces relativos
del sitio: **0 rotos**.

### El puente matemático, en las 52 fichas

Los cinco anexos existían desde 0.4.x, pero **ninguna** ficha los enlazaba desde su sección de
matemática y 22 no los mencionaban siquiera. Cada ficha lleva ahora, al final de la sección 5, un
bloque que nombra los **apartados concretos** del anexo que da por sabidos y por qué hacen falta
—`A03 §4` en ResNet porque explica por qué un producto de derivadas colapsa, `A01 §4` en LoRA
porque el rango de una matriz es toda la hipótesis del método—. Las 78 anclas resuelven.

### Cobertura clase → paper: de 50 a 81

Faltaban asociaciones evidentes: refuerzo profundo sin DQN ni AlphaGo, leyes de escalado sin
Chinchilla, razonamiento en tiempo de inferencia sin *Chain-of-Thought*, IA para programación sin
SWE-bench, memoria y continuidad sin MemGPT. **45 enlaces nuevos** sobre 31 clases. La parte 08
(recuperación, contexto y memoria) queda al 12/12 y la 06 al 12/15.

Las partes que siguen sin papers —ML clásico, MLOps, robótica— lo están porque el eje no las
cubre, no por olvido: son 52 papers de la línea de aprendizaje profundo y modelos de lenguaje.

- **La clase 010, «Cómo leer papers, benchmarks y claims de IA», no enlazaba el eje de papers.**
  Ahora apunta a las guías de lectura, al índice y a una ficha corta para practicar el contraste.
- El PDF del eje pasa a **442 páginas** y el del programa completo a **1 157**.

## 0.8.1 — 2026-08-16

Correcciones de coherencia encontradas con una auditoría **exhaustiva**: en vez de buscar los
valores que uno ya sospecha, se extrajo cada par (número, sustantivo) de los **903 ficheros**
`.md` y `.html` del repositorio y se contrastó contra los conteos reales.

- **El PDF del eje no contenía los anexos matemáticos** que su propia descripción prometía. Ahora
  los incluye, entre las guías y las fichas: 434 páginas frente a las 413 anteriores.
- **La sección de rutas de `papers/README.md` pasa a ser generada.** Estaba escrita a mano,
  anunciaba «seis rutas» cuando ya había siete y sus tablas paraban en P33: faltaban 19 papers.
  Ahora se genera desde `papers.json` entre marcadores, y `generate_papers.py --check` la vigila
  en CI, así que no puede volver a quedarse atrás.
- **El roadmap listaba como pendiente lo que ya se había entregado.** La sección «0.7 — Camino a
  50 papers» tenía sin marcar memoria y contexto, arquitectura y entrenamiento, y evaluación y
  seguridad, entregados en 0.7.0 y 0.8.0. Se sustituye por las secciones reales de esas dos
  versiones, y los planes que siguen pendientes dejan de llevar un número de versión que ya se
  usó para otra cosa.
- **Conteos corregidos**: el PDF del eje decía «201 páginas · 22 fichas · 22 evaluaciones»
  (`README.md`, `papers/ROADMAP.md`), los anexos hablaban de «22 fichas», los enlaces de vuelta
  de «27 clases», la clase 182 de «178» y «180 clases», y el total de PDFs imprimibles omitía los
  52 individuales.

## 0.8.0 — 2026-08-16

- **Las 14 fichas que faltaban (P39–P52)**, con lo que el eje queda **completo en 52 papers** y sin
  ninguna entrada pendiente en el catálogo. Cada una con sus 18 secciones, diagrama, fuentes
  primarias verificadas con fecha de consulta y una sección honesta de límites:
  - **Arquitectura y entrenamiento**: GAN (2014), Dropout (2014), Adam (2014), ejemplos adversarios
    (2014), BatchNorm (2015), ResNet (2015), destilación (2015), Vision Transformer (2020),
    AlphaFold 2 (2021), LoRA (2021) y QLoRA (2023).
  - **Evaluación y seguridad**: IA constitucional (2022), SWE-bench (2023) y superposición con
    autoencoders dispersos (2022–2023).
- **Dos rutas nuevas** en el catálogo: `ruta_arquitectura` (P38–P49) y `ruta_evaluacion`
  (P50–P52), ambas en orden cronológico y validadas por el mismo contrato que las anteriores.
- **Dos afirmaciones de motor corregidas** porque su propia salida las contradecía:
  - `constitutional_ai` evaluaba cada principio contra un texto que la revisión anterior ya había
    cambiado, así que la traza decía «un principio violado» mientras la evidencia decía dos. Ahora
    la crítica se hace contra la respuesta **original** y ambas coinciden.
  - `superposition` presentaba el solape **medio** como prueba de interferencia, pero ese valor
    depende de la dimensión y no del número de conceptos. Ahora cita el solape **máximo**, que sí
    crece: de 0,734 con 8 conceptos a 0,925 con 80.
- **Barrido de coherencia de toda la documentación**: se sincronizaron los conteos de papers,
  notebooks, motores, páginas del sitio y clases enlazadas en `README.md`, `ROADMAP.md`,
  `INSTALL.md`, `RECRUITER.md`, `papers/README.md`, `papers/ROADMAP.md`, `docs/ARCHITECTURE.md`,
  `docs/STUDENT_GUIDE.md`, `site/index.html`, los badges y el About de GitHub. Las referencias
  históricas del changelog y del roadmap por versión se conservan intactas.
- **52 PDFs individuales** regenerados (uno por paper) y el PDF completo del eje.
- **66 páginas del eje** en el sitio, con enlaces de vuelta en **50 clases**.

## 0.7.0 — 2026-08-16

- **Bloque de memoria y contexto (P34–P37)**, que faltaba por completo: RoPE (2021),
  FlashAttention (2022), *Lost in the Middle* (2023) y MemGPT (2023). Cubre cómo se codifica la
  posición, por qué el contexto largo es viable, por qué tenerlo **no basta** —la curva en U— y
  cómo se gestiona como memoria jerárquica. Los cuatro verificados contra su fuente primaria.
- **P38 VAE** abre el bloque de arquitectura y entrenamiento con el truco de reparametrización.
- **Índice unificado y ordenado por año.** La documentación mostraba una tabla por bloque, lo que
  se leía como un listado de «lo nuevo». Ahora `PAPERS_INDEX.md` tiene **una tabla maestra
  cronológica** con todos los papers y una columna de bloque, más una vista temática aparte. Se
  documenta explícitamente que los identificadores `PXX` son **estables** y su orden es de
  incorporación, no de lectura.
- **Un PDF por paper**: `python scripts/generate_pdfs.py --por-paper` genera 38 PDFs en
  `docs/pdf/papers/`, cada uno con la ficha completa y su evaluación, y una portada que deja
  claro que **no es el paper original** sino la ficha pedagógica en español que enlaza a la fuente.
- **19 motores deterministas nuevos** ya implementados y probados (RoPE, FlashAttention, curva en
  U, paginación de memoria, VAE, GAN, dropout, Adam, adversarios, batch norm, ResNet, destilación,
  ViT, AlphaFold, LoRA, cuantización, IA constitucional, SWE-bench y superposición), con sus 19
  notebooks generados y ejecutados sin error.
- **14 papers en construcción** (P39–P52). Sus motores y notebooks están listos y probados; les
  falta la ficha de 18 secciones. Se declaran en `pendientes_de_ficha` dentro del catálogo y
  aparecen como «en construcción» en el índice, **fuera** de la tabla maestra, para que el
  contrato del eje siga siendo verificable en todo momento.

## 0.6.0 — 2026-08-16

- **El eje pasa de 22 a 33 papers, con dos bloques nuevos.** El detonante fue una observación
  correcta: el eje tenía ReAct y Toolformer, pero Reflexion, Generative Agents, Voyager y AutoGen
  vivían **dentro** de P16 como cluster, sin ficha propia, y multiagente no tenía ninguna. Al
  revisarlo apareció un hueco mayor todavía: **no había un solo paper de aprendizaje por
  refuerzo**, que es de donde viene la idea de agente.
  - **Ruta de representación (P23–P25)**: GloVe (2014), ELMo (2018) y T5 (2019). Completa la
    historia de cómo el lenguaje pasó de vectores estáticos a representaciones contextuales y de
    ahí a un formato único texto → texto.
  - **Ruta de agentes (P26–P33)**: DQN (2015), AlphaGo (2016), Chain-of-Thought (2022),
    Tree of Thoughts (2023), Reflexion (2023), Generative Agents (2023), Voyager (2023) y
    AutoGen (2023). Empieza en el refuerzo profundo y la búsqueda guiada, y llega al multiagente.
  - Los identificadores P01–P22 **no se tocan**. El catálogo pasa a declarar cuatro rutas y la
    validación comprueba que cada bloque esté en orden cronológico y que ningún paper quede fuera.
- **11 motores deterministas nuevos**, todos en Python estándar: factorización de co-ocurrencias,
  representación contextual, formato texto → texto, Q-learning con repetición de experiencia y
  red objetivo, búsqueda guiada por prior, aritmética de la cadena de pensamiento, búsqueda en
  árbol con poda, bucle de reflexión, recuperación de memoria puntuada, biblioteca de habilidades
  y conversación multiagente con crítico.
- **Tres afirmaciones corregidas antes de publicar**, porque no se sostenían contra su propia
  salida: el motor de cadena de pensamiento anunciaba un cruce en el número de pasos que con sus
  constantes no existía (el cruce real está en la fiabilidad **por paso**); el de AlphaGo
  insinuaba que el prior fallaba cuando también acertaba; y el de ELMo daba una separación de
  sentidos demasiado débil para la afirmación que hacía.
- **Frontera**: se documenta explícitamente que el criterio de ascenso (12 meses) es lo que fija
  el final del eje en 2025, y que lo posterior vive en `frontier/` con fecha.

## 0.5.0 — 2026-08-16

- **El eje de papers se amplía de 16 a 22 hitos y llega hasta 2025.** El eje se cortaba en 2023
  sin que ninguna regla lo justificara: el propio criterio de ascenso admite hasta 12 meses
  antes de la fecha de revisión. Se añaden dos cosas distintas —cobertura que faltaba y
  continuación temporal— organizadas en **dos rutas**:
  - **Ruta mínima (P01–P16)**, sin cambios: la cadena canónica donde cada paper resuelve lo que
    el anterior dejó abierto. Se estudia en orden. **No se renumeró nada**, para no romper
    enlaces, notebooks ni evaluaciones existentes.
  - **Ruta ampliada (P17–P22)**, nueva y ordenada por año:
    **P17 Difusión/DDPM** (Ho, Jain y Abbeel, 2020) cubre generativa, que el eje no tocaba;
    **P18 CLIP** (Radford et al., 2021) cubre multimodal;
    **P19 Leyes de escalado/Chinchilla** (Hoffmann et al., 2022) cubre la economía del cómputo;
    **P20 Mamba** (Gu y Dao, 2023 · COLM 2024) ataca el O(n²) que dejó abierto el Transformer;
    **P21 Mixtral** (Jiang et al., 2024) desacopla capacidad de cómputo;
    **P22 DeepSeek-R1** (DeepSeek-AI, 2025 · **Nature** 645, 633–638) cierra en el primer LLM de
    pesos abiertos publicado tras revisión por pares.
  - Los seis papers se verificaron **contra sus fuentes primarias** antes de escribir las fichas:
    título exacto, autoría, fecha de la v1 y afirmación central del resumen. Donde el resumen no
    nombraba un detalle —el algoritmo de refuerzo de P22, por ejemplo— la ficha dice «verificar
    en el cuerpo del artículo» en lugar de rellenarlo de memoria.
- **6 motores deterministas nuevos** (`diffusion`, `clip`, `scaling_laws`, `ssm`, `moe`,
  `rl_reasoning`), todos en Python estándar, y 6 notebooks con el contrato de 17 momentos.
  Cada afirmación pedagógica de sus salidas está comprobada por un test: que el SSM selectivo
  separe más que el invariante, que el balanceo baje el CV del router, que la política de RL
  suba exactitud **y** coste, que la difusión reconstruya con error < 1e-9.
- **5 anexos matemáticos** en [`papers/annexes/`](papers/annexes/README.md): álgebra y geometría,
  probabilidad y verosimilitud, cálculo y gradientes, la atención paso a paso con números, y
  complejidad/coste/escalado. Cada uno explica **qué es**, **por qué aparece**, **dónde se usa**,
  trae un **ejemplo resuelto a mano** y termina en el **error común**. Existen porque la sección 5
  de cada ficha es deliberadamente corta y las mismas herramientas reaparecen en todos los papers.
- **Ida y vuelta con las clases.** Las fichas ya enlazaban hacia las clases; ahora
  [`scripts/link_papers_to_classes.py`](scripts/link_papers_to_classes.py) inserta en las **27
  clases enlazadas** un bloque generado con sus papers, el año, qué desbloqueó cada uno y su
  notebook. Es idempotente, se regenera desde `papers.json` y `--check` lo verifica en CI, así
  que no puede desincronizarse.
- **Diagramas mermaid** en las seis fichas nuevas (proceso directo/inverso de difusión, el
  contraste imagen-texto de CLIP, el reparto de presupuesto de Chinchilla, puerta fija frente a
  selectiva en Mamba, el router top-2 de Mixtral, el bucle de recompensa verificable de
  DeepSeek-R1), en el hub del eje y en el anexo de gradientes.
- **Sitio**: 36 páginas del eje (antes 24), incluidas las de los anexos, y los enlaces de vuelta
  de las clases resueltos a sus páginas correspondientes. 235 páginas totales, 0 enlaces rotos.
- **Frontera**: tres entradas de investigación nuevas y fechadas —híbridos atención+SSM, escalar
  cómputo en inferencia y recompensas verificables fuera de código— que documentan explícitamente
  por qué **no** están en `foundational/`.

## 0.4.3 — 2026-08-16

- **Reparación de coherencia**: la versión se declaraba en cinco sitios y decían
  tres cosas distintas. `src/ai_evolution/__init__.py` y `apps/android/package.json`
  seguían en `0.3.0` mientras `pyproject.toml` iba por `0.4.2`, y el «About» de
  GitHub anunciaba `v0.3.0` con la última release publicada en `v0.2.0`. Todos
  sincronizados a `0.4.3`, y `VersionCoherenceTests` convierte la próxima
  divergencia en un fallo de CI en vez de en un hallazgo casual.
- **Corregidas afirmaciones falsas de la documentación:**
  - `ROADMAP.md` atribuía a 0.1.0 «15 partes y 183 clases · 549 notebooks»,
    cuando 0.1.0 entregó **180 clases y 540 notebooks** —las 183 y los 549
    llegaron en 0.3.0—. Reescrito con los conteos reales de cada versión.
  - El mismo roadmap planificaba «0.3 — track agéntico» y «0.4 — distribución»
    como futuro **no empezado**, cuando 0.3.0 y 0.4.x ya estaban publicadas con
    otro contenido. El trabajo pendiente se renumeró a 0.5, 0.6 y 0.7.
  - `docs/STUDENT_GUIDE.md` mandaba «leer README y theory», pero `theory.md` se
    eliminó del contrato en 0.2.0 y no existe en ninguna de las 183 clases.
  - `RECRUITER.md` y `docs/ARCHITECTURE.md` afirmaban «20 motores didácticos»:
    son **36** desde 0.4.0 (20 de clases + 16 de papers).
  - README y sitio decían «16 PDFs» y «549 notebooks»: son **17 PDFs** y
    **573 notebooks** (549 de clase + 24 de papers).
- **Documentación que faltaba**: ninguno de los ficheros de `docs/` mencionaba el
  eje de papers pese a llevar tres versiones en el repositorio.
  - `docs/ARCHITECTURE.md` documenta ahora las **dos** fuentes de verdad
    (`curriculum.yaml` y `papers/catalog/papers.json`), los módulos `papers.py` y
    `papers_lab.py`, la tabla de generadores y la regla de que lo generado no se
    edita a mano.
  - `docs/STUDENT_GUIDE.md` y `docs/INSTRUCTOR_GUIDE.md` incorporan la ruta de
    trabajo de un paper y la sesión de 90 minutos del eje.
  - `INSTALL.md` documenta los comandos del eje y cómo regenerar los PDFs;
    `CONTRIBUTING.md`, los criterios para proponer un paper nuevo.
  - `Makefile`: nuevos objetivos `papers`, `papers-check`, `pdf`, `pdf-papers` y
    `all-checks`; `site` ahora regenera antes de servir.

## 0.4.2 — 2026-08-16

- **Corrige el manifiesto del eje de papers, que dependía del sistema operativo.**
  El CI de 0.4.1 falló en los nueve trabajos de la matriz —Linux, macOS y Windows, tres
  versiones de Python— con 79 fallos, todos del mismo origen: los generadores escribían
  los artefactos con el salto de línea por defecto (CRLF en Windows), git los versionaba
  con LF y el hash del fichero crudo daba dos valores distintos para el mismo contenido.
  El contrato pasaba en la máquina donde se generó y fallaba en todas las demás.
  - `sha256_of()` normaliza CRLF a LF antes de hashear: el manifiesto certifica el
    **contenido**, no el fichero en un sistema operativo concreto. La clave pasa de
    `sha256` a **`sha256_lf`** para que nadie espere que `sha256sum` coincida sobre un
    fichero en CRLF, y el propio manifiesto lo documenta en el campo `hash`.
  - `scripts/generate_papers.py` y `scripts/generate_site.py` escriben siempre con LF
    (`newline="\n"`), de modo que el mismo comando produce el mismo artefacto en
    cualquier sistema.
  - Nuevo `.gitattributes` que fija LF en el repositorio y marca los binarios para que no
    se conviertan nunca.
  - Dos pruebas nuevas que habrían atrapado el fallo antes del push:
    `test_hash_does_not_depend_on_the_operating_system` comprueba que el mismo contenido
    en CRLF y en LF da el mismo hash, y `test_generated_artefacts_use_lf` verifica que
    ningún artefacto generado se versiona con CRLF.

## 0.4.1 — 2026-08-16

- **El eje de papers se publica**, no solo se versiona:
  - `scripts/generate_site.py` genera **24 páginas HTML** en `site/papers/` (hub, ruta,
    índice, 5 guías y 16 fichas) reescribiendo cada enlace relativo del repositorio a su
    equivalente del sitio; lo que no tiene página propia —notebooks, evaluaciones,
    `frontier/`— apunta al repositorio en lugar de romperse. Verificado: 0 enlaces locales
    rotos en las 24 páginas.
  - Nueva sección **📜 Papers fundacionales** en la portada del sitio, con 16 tarjetas
    generadas desde `site/data/papers.json` y alcanzables por el buscador existente.
  - `scripts/generate_pdfs.py --papers` produce
    **`docs/pdf/papers-fundacionales.pdf`** (155 páginas): portada con la ruta completa,
    las 5 guías, las 16 fichas y sus 16 evaluaciones, con los enlaces relativos convertidos
    a texto porque en papel no funcionan.
  - `pages.yml` comprueba `site/data/papers.json`, el hub, la ficha de P08 y una guía antes
    de desplegar; `service-worker.js` sube a `v4` y cachea `papers.json`.

## 0.4.0 — 2026-08-16

- **Eje de papers fundacionales** (`papers/`), la pieza que faltaba para que el mapa
  evolutivo se apoyara en fuentes primarias y no en narrativa retrospectiva. 16 hitos,
  de Rosenblatt (1958) a los sistemas agentic, cada uno con la misma secuencia:
  problema histórico → propuesta → intuición → matemática mínima → implementación →
  experimento → interpretación → limitaciones → siguiente hito.
  - **16 fichas** de 18 secciones obligatorias en `papers/foundational/`, con
    identificación completa (autoría, año, venue, URL y fecha de consulta), qué observar
    en el paper original con número de tabla o sección, límites que el paper admite y
    límites que no admite, errores comunes —incluidas las atribuciones anacrónicas—,
    actividades Bloom, autoevaluación y respuestas esperadas.
  - **24 notebooks ejecutables** en `notebooks/papers/`: uno por hito más **ocho
    miniaturas que desmontan *Attention Is All You Need*** pieza por pieza (recurrencia
    vs paralelismo, Q/K/V y producto escalar escalado, softmax y saturación,
    self-attention y máscara causal, multi-head, codificación posicional, residual +
    layer norm + feed-forward, y encoder–decoder con sus límites). Cada notebook cumple
    un contrato de 17 momentos que incluye **predicción antes de ejecutar**, anti-patrón
    deliberado y su corrección.
  - **16 motores deterministas** en `src/ai_evolution/papers_lab.py`: perceptrón,
    backpropagation con verificación numérica del gradiente, carrusel de error constante
    de la LSTM, convolución y equivarianza, skip-gram con muestreo negativo, cuello de
    botella del vector fijo, atención aditiva entrenada, atención escalada multi-cabeza,
    MLM bidireccional, aprendizaje en contexto, recuperación con citas, modelo de
    recompensa Bradley-Terry, bucle ReAct, filtrado por reducción de pérdida, pérdida
    DPO y bucle agentic con presupuesto. Python estándar: sin GPU, sin dependencias
    nuevas, sin APIs pagadas.
  - **5 guías** en `papers/guides/`: cómo leer un paper de IA, método de lectura en 5
    pasadas, plantilla de ficha, glosario del eje y **dónde vive la investigación**
    (arXiv y sus categorías, NeurIPS, ICML, ICLR, ACL Anthology, OpenReview, Semantic
    Scholar y Google Scholar), con la distinción explícita entre dónde se publica y
    dónde se busca.
  - **Aula completa generada**: guía docente con sesión de 90 minutos, ficha de estudio
    con checklist y bitácora, y evaluación con rúbrica A/B/C por paper, en
    `instructor/papers/`, `student/papers/` y `assessments/papers/`.
  - **4 prompts reutilizables** en `prompts/`: prompt maestro del eje, lectura crítica de
    un paper, verificación de claims y vigilancia de frontera.
- **Contrato verificado, no declarado**: `ai_evolution.papers.validate_papers()` comprueba
  las 18 secciones de cada ficha y su orden, los 17 momentos de cada notebook, `nbformat`,
  la existencia del motor, que cada paper tenga fuente primaria con URL, que las clases
  enlazadas existan y que los SHA-256 de `papers/manifest.json` estén al día. Se integra en
  `scripts/validate_repository.py --strict`.
- **Nuevos comandos**: `ai-evolution papers`, `ai-evolution paper <id>` y
  `ai-evolution paper-lab <id> --seed`.
- **Nuevo generador**: `scripts/generate_papers.py` (con `--check` para CI) produce índice,
  notebooks, artefactos de aula y manifiesto con SHA-256 a partir de `papers/catalog/papers.json`.
- **Tests**: `tests/test_papers.py` añade 24 pruebas, entre ellas un smoke test que **ejecuta
  todas las celdas de código de los 24 notebooks** y comprobaciones de que las afirmaciones
  pedagógicas se sostienen (la analogía `rey − hombre + mujer → reina` es estable en tres
  semillas; la atención escalada tiene más entropía que la no escalada; la máscara causal deja
  masa 0 sobre el futuro; el agente escala en vez de responder ante un fallo de herramienta).

## 0.3.0 — 2026-08-14

- **Tres clases nuevas de hardware en la parte 06**, el hueco que el programa
  arrastraba desde el inicio: se enseñaba a elegir y servir modelos sin explicar
  la máquina que fija el techo.
  - `081 Aceleradores, memoria y el límite real del cómputo`: jerarquía de
    memoria, intensidad aritmética y modelo roofline; por qué el decode con lote
    1 usa el 0,34 % del pico de cómputo de una H100; densa vs dispersa; MFU/MBU.
  - `082 Dimensionar hardware: de la laptop al clúster`: la ecuación
    `pesos + KV cache + activaciones + overhead`, bytes por parámetro por
    formato, coste real del fine-tuning frente a QLoRA, y los tres escalones de
    máquina — con IA local (llama.cpp, Ollama, LM Studio, MLX) como opción de
    primera clase.
  - `083 El ecosistema del cómputo: fabricantes, nubes y laboratorios`: las
    cuatro capas de la cadena de valor, CUDA como foso de software, apuestas
    alternativas (TPU, Trainium, MTIA, Maia, Groq, Cerebras), controles de
    exportación y residencia de datos, y el protocolo de cinco preguntas para
    leer una cifra de rendimiento.
- **Renumeración**: las clases 081–180 pasaron a 084–183 para abrir los tres
  huecos en su lugar pedagógico (antes de serving y cuantización). Las
  referencias de las versiones anteriores de este changelog conservan la
  numeración vigente entonces: para traducirlas, súmales 3 si son ≥ 081.
- Programa: **183 clases · 549 notebooks · 15 partes**; la parte 06 pasa de 12 a
  15 clases.
- Glosario ampliado con 8 términos de hardware (ancho de banda de memoria,
  cadena de valor del cómputo, CUDA/ROCm, HBM, intensidad aritmética, MFU/MBU,
  memoria unificada, presupuesto de memoria, roofline).
- Sitio, PDFs, catálogo JSON y app Android regenerados sobre la numeración nueva.

## 0.2.1 — 2026-08-13

- Actualización al vocabulario 2026 de ingenierías de IA: mapa de disciplinas
  (harness, loop, context, graph/flow, memory, eval engineering, SDD, AgentOps)
  en la clase 109 con correspondencia clase a clase.
- Harness engineering y la ecuación Agente = Modelo + Harness (clase 110);
  loop engineering con la arquitectura de cinco partes (clase 111).
- Context engineering como disciplina, context rot medible y LOCA-bench
  (clases 106 y 115); memory engineering y benchmarks de memoria (clase 105).
- Graph engineering (grafo explícito de estados) y catálogo canónico de
  patrones agénticos Ng/Anthropic (clase 121).
- Spec-driven development como contrato humano-agente (clase 175);
  evaluation-driven development nombrado (clase 119); AI gateways, registros
  y agent personas (clase 150).
- Glosario del programa reescrito: ~120 términos organizados por parte con
  enlace a la clase donde se desarrollan, enlazado desde el README raíz.
- Versión unificada en 0.2.1 (curriculum.yaml y ai_evolution.__version__
  arrastraban 0.1.0 frente a pyproject/README en 0.2.0).

## 0.2.0 — 2026-08-01

- Materia completa en las 180 clases: fundamentos, ejemplo trabajado a mano,
  tabla comparativa, diagrama mermaid del tema, errores conceptuales y
  referencias primarias verificables (libros canónicos, papers con DOI/arXiv
  y documentación oficial) integrados en el README de cada clase.
- 540 notebooks didácticos: resumen de materia, ejercicios concretos por tema
  y soluciones explicadas verificadas por ejecución.
- La teoría vive en el README de la clase (theory.md eliminado del contrato).
- GitHub Pages publica las 180 clases y 15 partes como páginas HTML con
  navegación anterior/siguiente, mermaid renderizado y evaluación integrada.
- PDFs imprimibles en docs/pdf/: uno por parte (15) y el programa completo
  (~1 100 páginas), generados desde la misma fuente markdown.
- Navegación anterior/siguiente con títulos completos en las 180 clases e
  iconos y diagramas en toda la documentación.

## 0.1.0 — 2026-07-29

- Programa maestro inicial con 15 partes y 180 clases.
- 540 notebooks diferenciados: recorrido, estudiante y solución.
- 180 entrypoints de laboratorios sobre 20 motores didácticos comprobables.
- PWA de estudio con búsqueda, filtros y progreso local.
- CLI, visor de escritorio, Docker, CI, seguridad y validación estructural.
- Catálogo de datasets públicos, especializaciones y frontera revisada por fecha.
- Trayectoria completa de agentes: fundamentos, tools, skills, MCP, A2A,
  multiagente, human-in-the-loop, evaluación, seguridad y AgentOps.
