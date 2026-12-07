# Triaje temprano de la Enfermedad Renal Crónica (CKD)

**Sistema de soporte a la decisión clínica** que estima la etapa de la enfermedad renal crónica con 5 datos de la consulta y del laboratorio básico, *antes* de pedir el panel de función renal, y sugiere la acción de triaje. Proyecto de minería de datos desarrollado con la metodología **CRISP-DM** (Universidad del Cauca).

**Autores:** Sofía Moreno Trullo · Juan Felipe Ramírez Salazar

> [!WARNING]
> **Prototipo académico.** El modelo se entrenó con un dataset sintético y no debe usarse para decisiones clínicas.

## Aplicación

La aplicación web (Streamlit) tiene cuatro páginas:

| Página | Para qué sirve |
|---|---|
| **Predicción** | Un paciente en consulta: etapa estimada, probabilidad de cada etapa, acción de triaje y aporte de cada dato |
| **Predicción por lote** | Un archivo CSV con la agenda; devuelve la acción de cada paciente y, si trae la etapa real, el desempeño |
| **Monitoreo** | Compara un lote nuevo con los datos de entrenamiento (PSI) y aplica el plan de mantenimiento |
| **Acerca del modelo** | Ficha del modelo: datos, variables, coeficientes, métricas y limitaciones |

### Regla de triaje

| Etapa estimada | Acción |
|---|---|
| Sano | No se solicita el panel de función renal |
| Leve o moderada | Panel de función renal programado |
| Severa o falla renal | Derivación prioritaria a nefrología y panel inmediato |

**Zona de duda:** si el modelo dice "sano" con probabilidad menor que 0,90, se pide el panel programado.

### Resultados (conjunto de prueba con ±10 % de error de medición)

| Métrica | Valor | Meta (Fase 1) |
|---|---|---|
| F1-macro | 0,968 | ≥ 0,90 |
| Sensibilidad etapa 4 (severa) / etapa 5 (falla renal) | 0,962 / 1,000 | ≥ 0,90 |
| Pacientes con CKD clasificados como sanos | 0,7 % | ≤ 5 % |
| Etapas 4 y 5 con derivación prioritaria | 99,1 % | ≥ 90 % |
| Paneles evitados frente a pedirlo a todos | 74,4 % | ≥ 60 % |

**Limitación:** 3 de las 5 variables (proteína en orina y presiones arteriales) separan las etapas de forma artificial en el dataset sintético. Sin ellas, el mejor modelo llega a un F1-macro de 0,789.

## Ejecutar la aplicación

En línea: Streamlit Community Cloud (enlace en la descripción del repositorio).

En un computador:

```bash
pip install -r requirements.txt
streamlit run Inicio.py
```

El modelo está en `modelo/modelo_triaje.json` (parámetros de la regresión logística, rangos válidos y referencia de monitoreo). El motor de puntuación `triaje.py` solo usa numpy y pandas.

## Estructura del repositorio

```
├── Inicio.py                  Punto de entrada de la aplicación (menú de páginas)
├── paginas/                   Inicio, predicción, predicción por lote, monitoreo y ficha del modelo
├── triaje.py                  Motor de puntuación, explicación y monitoreo (PSI)
├── comun.py                   Estilo, encabezados y elementos compartidos de la interfaz
├── .streamlit/config.toml     Tema de la aplicación (colores y tipografías)
├── static/fonts/              Tipografías Poppins e Inter (licencia SIL OFL)
├── modelo/modelo_triaje.json  Modelo exportado por el notebook de la Fase 6
├── ejemplos/                  Plantilla y lotes de ejemplo para la aplicación
├── notebooks/                 Un notebook por fase de CRISP-DM (2 a 6)
├── datos/                     Dataset original (raw_CKD_dataset.csv)
├── docs/                      Informes de cada fase y el informe final
└── requirements.txt
```

## Reproducir el proyecto (Google Colab)

Cada notebook guarda sus resultados en una carpeta de Google Drive y el siguiente los lee de ahí:

| Fase | Notebook | Lee de | Guarda en |
|---|---|---|---|
| 1. Entendimiento del negocio | (informe) | — | `docs/` |
| 2. Entendimiento de los datos | `Fase2_Entendimiento_de_los_Datos_CKD.ipynb` | `CKD/salidas_fase2/raw_CKD_dataset.csv` | `CKD/salidas_fase2/salidas_fase2/` (tablas, figuras y reporte de calidad) |
| 3. Preparación de los datos | `Fase3_Preparacion_de_los_Datos_CKD.ipynb` | `CKD/salidas_fase2/raw_CKD_dataset.csv` | `CKD/fase3_preparacion/v1.0.0/` (datos, artefactos y manifiesto SHA-256); su contenido se copia en `CKD/Fase 3/` |
| 4. Modelado | `Fase4_Modelado_CKD.ipynb` | `CKD/Fase 3/` | `CKD/Fase 4/` (modelos, resultados y figuras) |
| 5. Evaluación | `Fase5_Evaluacion_CKD.ipynb` | `CKD/Fase 3/`, `CKD/Fase 4/` | `CKD/Fase 5/` |
| 6. Despliegue | `Fase6_Despliegue_CKD.ipynb` | `CKD/Fase 3/` a `CKD/Fase 5/` | `CKD/Fase 6/` (modelo JSON, `triaje.py`, ejemplos y monitoreo) |

1. Copie `datos/raw_CKD_dataset.csv` en la carpeta `CKD/salidas_fase2` de su Google Drive.
2. Abra los notebooks en orden en Colab y ejecute *Entorno de ejecución → Ejecutar todas*. Cada notebook busca la carpeta de la fase anterior y verifica con huellas SHA-256 que los datos no cambiaron.
3. Las Fases 2 y 3 dan resultados idénticos byte a byte. En las Fases 4 y 5, Optuna y el optimizador de scikit-learn pueden variar en los últimos decimales según la versión de las librerías, y algunas cifras pueden cambiar en 1 o 2 pacientes; por eso la Fase 6 parte de las decisiones aprobadas (C = 4,571 y umbral 0,90) y verifica que el modelo desplegado reproduce el F1-macro documentado (0,968).
4. Para publicar una nueva versión del modelo, copie `CKD/Fase 6/modelo/modelo_triaje.json` en `modelo/` de este repositorio; Streamlit Community Cloud actualiza la aplicación sola.

**Datos:** *Chronic Kidney Disease (CKD) Dataset* de Kaggle, 25.800 pacientes sintéticos. La semilla es 42 en todas las fases.
