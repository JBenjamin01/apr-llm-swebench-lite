# APR con LLM de pesos abiertos en SWE-bench Lite

Indicaciones del articulo **«Análisis por etapas de la reparación de incidencias reales de SWE-bench Lite con modelos de código abierto cuantizados de 7B y 14B parámetros»**
J. Mamani, A. Ore — Escuela Profesional de Ingeniería de Sistemas, Universidad Nacional de San Agustín (UNSA).

Este repositorio contiene el código, las salidas crudas y los informes del harness necesarios para reproducir todas las cifras del artículo: la generación de parches con modelos de pesos abiertos cuantizados (AWQ, 4 bits), su validación con el harness oficial de SWE-bench y el análisis estadístico.

## Contenido

- [Resumen de resultados](#resumen-de-resultados)
- [Metodología: las cinco etapas](#metodología-las-cinco-etapas)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Requisitos](#requisitos)
- [Cómo reproducir](#cómo-reproducir)
- [Verificación del entorno](#verificación-del-entorno)
- [Resultados detallados](#resultados-detallados)
- [Revisión manual](#revisión-manual)
- [Sensibilidad al formato de edición](#sensibilidad-al-formato-de-edición)
- [Cómo citar y licencia](#cómo-citar-y-licencia)

## Resumen de resultados

Sobre una muestra aleatoria de 50 instancias de test de SWE-bench Lite (semilla 2026), con un solo intento por instancia:

| Modelo (AWQ 4 bits) | Instancias resueltas |
|---|---|
| Qwen2.5-Coder-7B (seleccionado) | **5 / 50 (10 %)** |
| Qwen2.5-Coder-14B (análisis complementario) | **3 / 50 (6 %)** |

De los 10 parches resueltos, tras revisión manual independiente, 7 son equivalentes al parche del desarrollador, 3 son plausibles pero distintos y ninguno es incorrecto.

> Con n = 50 las diferencias entre modelos son pequeñas frente a la incertidumbre. Los intervalos de Wilson y las pruebas pareadas (McNemar, Wilcoxon) están en `resultados/analisis_test50/`.

## Metodología: las cinco etapas

El resultado de cada instancia se descompone en cinco etapas acumulativas, de modo que se puede ver en qué punto falla el modelo y no solo si resuelve o no.

| Etapa | Pregunta que responde | Criterio |
|---|---|---|
| **E1** Formato válido | ¿El modelo respeta el formato pedido? | La salida contiene al menos un bloque SEARCH/REPLACE completo. |
| **E2** Aplicable | ¿El parche se puede aplicar al repositorio? | Ruta existente, fragmento SEARCH único, sin solapes, diff no vacío y `git apply --check` correcto. |
| **E3** Ejecutable | ¿Se pueden evaluar las pruebas? | El harness ejecuta las pruebas y produce resultados interpretables. |
| **E4** Corrige el defecto | ¿Arregla el error? | Todas las pruebas `FAIL_TO_PASS` pasan. |
| **E5** Regresión | ¿Rompe algo que funcionaba? | Alguna prueba `PASS_TO_PASS` falla (confirmado en dos ejecuciones). |
| **Resuelto** | Criterio oficial de SWE-bench | **E4 ∧ ¬E5** |

## Estructura del repositorio

```
kaggle/       gen.py y notebook de generación (vLLM, GPU T4 x2 en Kaggle)
src/
  convert.py    conversión SEARCH/REPLACE -> diff unificado (E1/E2)
  pipeline.py   cálculo de E1-E5 a partir de los informes del harness
  analysis.py   Wilson, McNemar, Wilcoxon, Cliff, Holm y figuras
scripts/      utilidades para WSL
resultados/
  generacion/        salidas crudas de los modelos
  harness/           informes del harness (incluye gold_dev/)
  analisis_dev/      análisis de la prueba de viabilidad
  analisis_test50/   análisis de la muestra de test
  revision_manual/   planillas y material de la revisión manual
  conversor_v1/      resultados con la primera versión del conversor
                     (sin re-indentación relativa), conservados por trazabilidad
```

## Requisitos

| Fase | Entorno |
|---|---|
| Generación | Kaggle con GPU T4 x2 e Internet activado (vLLM) |
| Validación | Linux o WSL2 con Docker, Python 3.11, `swebench==5.0.2` |
| Análisis | Python 3 (ver imports de `src/analysis.py`) |

## Cómo reproducir

### 1. Generación

En Kaggle (GPU T4 x2, Internet activado), importa `kaggle/apr_piloto_generacion.ipynb` y ejecútalo.
Produce `out/<modelo>_<split>.jsonl` con, por instancia: prompt, salida cruda, tokens, tiempo, energía y memoria de GPU.

### 2. Validación

Desde Linux o WSL2 con Docker (`swebench==5.0.2`, Python 3.11). El ejemplo usa Qwen2.5-Coder-7B sobre el split `dev`:

```bash
# a) Convertir SEARCH/REPLACE a parches y comprobar E1/E2
python src/pipeline.py prepare --gen out/qwen7_dev.jsonl --work work/

# b) Ejecutar el harness oficial de SWE-bench
python -m swebench.harness.run_evaluation \
    -d SWE-bench/SWE-bench_Lite -s dev \
    -p work/qwen7_dev_preds.jsonl \
    -id qwen7_dev --max_workers 3

# c) Recolectar E3-E5 desde los informes del harness
python src/pipeline.py collect --gen out/qwen7_dev.jsonl --work work/ --run-id qwen7_dev
```

### 3. Análisis

```bash
python src/analysis.py --results "work/*_results.csv" --meta "out/*_meta.json" --out analisis/
```

## Verificación del entorno

Antes de evaluar a los modelos se comprobó el entorno con los parches de referencia del split `dev`: el harness oficial resuelve **15 de 23** instancias. Las 8 restantes fallan por deriva del entorno (no por el parche) y se excluyen del piloto:

| Instancias | Causa |
|---|---|
| pvlib-python 1072, 1154, 1606, 1707, 1854 | NumPy 2.x en la imagen: `np.Inf` fue eliminado y falla `conftest.py` |
| pyvista 4315 | Falta `libGL.so.1` en la imagen |
| pydicom 1139, 1413 | pytest reciente no ejecuta el `setup` estilo nose (`TestBadValueRead`) |

Informes completos en `resultados/harness/gold_dev/`.
En la muestra de test se verificaron las 50 instancias con el parche gold antes de evaluar a los modelos.

## Resultados detallados

### Prueba de viabilidad

15 instancias `dev` válidas; los criterios de decisión están en la Sección V-A del artículo.

| Modelo (AWQ 4 bits) | E1 | E3 | Mediana de generación | Decisión |
|---|---|---|---|---|
| Qwen2.5-Coder-7B | 13/15 | 9/15 | 20 s | **Seleccionado** |
| Llama-3.1-8B | 2/15 | 1/15 | 43 s | Excluido: usa `>>>>>>> REPLACE` como separador en lugar de `=======` (ver Sensibilidad al formato) |
| Qwen2.5-Coder-14B | 13/15 | 7/15 | 37 s | Excluido (E3 < 50 %); se conserva como análisis complementario |
| Qwen2.5-Coder-32B | — | — | — | No carga: la T4 no admite caché KV en FP8 |

### Muestra de test

50 instancias aleatorias (semilla 2026), todas verificadas con el parche gold. Los valores son recuentos de instancias que alcanzan cada etapa.

| Modelo | E1 | E2 | E3 | E4 | E5 | Resueltas |
|---|---|---|---|---|---|---|
| Qwen2.5-Coder-7B | 43 | 26 | 24 | 5 | 7 | **5 (10 %)** |
| Qwen2.5-Coder-14B (compl.) | 45 | 31 | 30 | 4 | 7 | **3 (6 %)** |

Análisis completo en `resultados/analisis_dev/` y `resultados/analisis_test50/`; salidas crudas en `resultados/generacion/`; informes del harness en `resultados/harness/`.

## Revisión manual

Los 10 parches resueltos fueron revisados por los dos autores de forma independiente, sin LLM como juez.

| Indicador | Valor |
|---|---|
| Acuerdo entre revisores | 8/10 |
| Kappa de Cohen | 0,41 |
| Equivalentes al parche del desarrollador | 7 |
| Plausibles pero distintos | 3 |
| Incorrectos | 0 |

Los recuentos finales aplican la categoría más conservadora en los dos desacuerdos. Planillas y material en `resultados/revision_manual/`.

## Sensibilidad al formato de edición

`src/sensitivity_format.py` reinterpreta las salidas crudas con un analizador tolerante que acepta la variante de Llama-3.1-8B (el marcador de cierre `>>>>>>> REPLACE` usado como separador) y evalúa E1/E2 fuera de línea contra el archivo incluido en el prompt. En modo estricto reproduce las cifras del conversor oficial. E3 en adelante no se validó con el harness.

| Modelo (muestra de test, n = 50) | E1 estricto → tolerante | E2 estricto → tolerante |
|---|---|---|
| Llama-3.1-8B | 14 → 45 | 4 → 23 |
| Qwen2.5-Coder-7B | 43 → 44 | 26 → 27 |
| Qwen2.5-Coder-14B | 45 → 49 | 31 → 34 |

```bash
cd src && python sensitivity_format.py ../resultados/generacion/llama8_test50.jsonl
```

Salida completa (incluido el split dev) en `resultados/sensibilidad_formato.md`.

## Cómo citar y licencia

```bibtex
@article{mamani_ore_apr_swebench,
  title   = {Análisis por etapas de la reparación de incidencias reales de
             SWE-bench Lite con modelos de código abierto cuantizados
             de 7B y 14B parámetros},
  author  = {Mamani, J. and Ore, A.},
  year    = {2026},
  note    = {Escuela Profesional de Ingeniería de Sistemas, UNSA}
}
```
