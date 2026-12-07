"""Motor de puntuación del modelo de triaje de CKD (Fase 6 del proyecto CRISP-DM).

Solo usa numpy y pandas. El modelo se lee de un archivo JSON con los parámetros de la
regresión logística (imputación, estandarización, coeficientes e interceptos), así que
no depende de la versión de scikit-learn con la que se entrenó.
"""
import json
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

RUTA_MODELO = Path(__file__).resolve().parent / 'modelo' / 'modelo_triaje.json'
ESTADOS_PSI = ['Estable', 'Vigilar', 'Alerta']


def cargar_modelo(ruta=RUTA_MODELO):
    """Lee el archivo JSON del modelo."""
    with open(ruta, encoding='utf-8') as f:
        return json.load(f)


def _normalizar(texto):
    """'Presión sistólica' -> 'presion_sistolica' (para aceptar varios nombres de columna)."""
    t = unicodedata.normalize('NFKD', str(texto)).encode('ascii', 'ignore').decode().lower().strip()
    return ''.join(ch if ch.isalnum() else '_' for ch in t).strip('_')


def preparar_entrada(datos, modelo):
    """Ubica las 5 variables del modelo (acepta los nombres del dataset o en español) y las valida.

    Devuelve (X, observaciones, valida):
      X             matriz n x 5 con los valores originales (NaN si falta el dato)
      observaciones lista de textos por paciente (datos faltantes, valores fuera de rango)
      valida        vector booleano: False si algún valor es imposible (fuera del rango plausible)
    """
    alias = {}
    for v in modelo['variables']:
        for a in [v['columna'], v['nombre'], *v.get('alias', [])]:
            alias[_normalizar(a)] = v['columna']
    renombre = {c: alias[_normalizar(c)] for c in datos.columns if _normalizar(c) in alias}
    df = datos.rename(columns=renombre)
    faltan = [v['nombre'] for v in modelo['variables'] if v['columna'] not in df.columns]
    if faltan:
        raise ValueError('Faltan columnas: ' + ', '.join(faltan))

    cols = [v['columna'] for v in modelo['variables']]
    X = df[cols].apply(pd.to_numeric, errors='coerce').to_numpy(dtype=float)
    obs = [[] for _ in range(len(df))]
    valida = np.ones(len(df), dtype=bool)
    for j, v in enumerate(modelo['variables']):
        x = X[:, j]
        lo, hi = v['rango_plausible']
        emin, emax = v['rango_entrenamiento']
        for i in np.where(np.isnan(x))[0]:
            obs[i].append(f"{v['nombre']}: dato faltante, se usó la mediana ({v['mediana']:g})")
        for i in np.where(~np.isnan(x) & ((x < lo) | (x > hi)))[0]:
            obs[i].append(f"{v['nombre']}: {x[i]:g} {v['unidad']} no es un valor posible")
            valida[i] = False
        for i in np.where(~np.isnan(x) & (x >= lo) & (x <= hi) & ((x < emin) | (x > emax)))[0]:
            obs[i].append(f"{v['nombre']}: {x[i]:g} {v['unidad']} está fuera del rango visto en entrenamiento ({emin:g} a {emax:g})")
    return X, ['; '.join(o) for o in obs], valida


def _probabilidades(X, modelo):
    """Imputación con la mediana, estandarización y softmax de la regresión logística."""
    v = modelo['variables']
    mediana = np.array([a['mediana'] for a in v])
    media = np.array([a['media'] for a in v])
    escala = np.array([a['escala'] for a in v])
    Xi = np.where(np.isnan(X), mediana, X)
    Z = (Xi - media) / escala
    logits = Z @ np.array(modelo['coeficientes']).T + np.array(modelo['interceptos'])
    logits -= logits.max(axis=1, keepdims=True)
    P = np.exp(logits)
    return P / P.sum(axis=1, keepdims=True), Z


def puntuar(datos, modelo, usar_zona_de_duda=True):
    """Estima la etapa y la acción de triaje para cada paciente de un DataFrame."""
    X, observaciones, valida = preparar_entrada(datos, modelo)
    P, _ = _probabilidades(X, modelo)
    etapas = [e['nombre'] for e in modelo['etapas']]
    tri = modelo['triaje']
    codigo = P.argmax(axis=1)
    prob = P.max(axis=1)
    grupo = np.array(tri['grupo_por_etapa'])[codigo]
    duda = (codigo == 0) & (prob < tri['umbral_zona_de_duda']) if usar_zona_de_duda else np.zeros(len(codigo), bool)
    grupo_final = np.where(duda, 1, grupo)
    out = pd.DataFrame({
        'etapa_estimada': [etapas[c] for c in codigo],
        'probabilidad': prob.round(4),
        **{f'prob_{_normalizar(e)}': P[:, k].round(4) for k, e in enumerate(etapas)},
        'zona_de_duda': duda,
        'grupo_triaje': grupo_final,
        'accion': [tri['acciones'][g] for g in grupo_final],
        'observaciones': observaciones}, index=datos.index)
    out.loc[~valida, ['etapa_estimada', 'accion']] = 'Revisar los datos: hay un valor imposible'
    out.loc[~valida, 'grupo_triaje'] = -1
    return out


def explicar(datos_paciente, modelo):
    """Aporte de cada variable a la etapa estimada de un paciente (coeficiente x valor estandarizado)."""
    X, _, _ = preparar_entrada(pd.DataFrame([datos_paciente]), modelo)
    P, Z = _probabilidades(X, modelo)
    e = int(P[0].argmax())
    coef = np.array(modelo['coeficientes'])[e]
    v = modelo['variables']
    return pd.DataFrame({'Variable': [a['nombre'] for a in v],
                         'Valor': [X[0, j] for j in range(len(v))],
                         'Unidad': [a['unidad'] for a in v],
                         'Aporte': (coef * Z[0]).round(2)}).sort_values('Aporte', key=np.abs, ascending=False)


def psi(referencia, valores):
    """Índice de estabilidad poblacional (PSI) de una variable frente a su distribución de referencia."""
    cortes = np.array(referencia['cortes'], dtype=float)
    ref = np.array(referencia['proporciones'], dtype=float)
    x = np.asarray(valores, dtype=float)
    x = x[~np.isnan(x)]
    idx = np.searchsorted(cortes, x, side='right')
    nueva = np.bincount(idx, minlength=len(ref)) / max(len(x), 1)
    ref, nueva = np.clip(ref, 1e-4, None), np.clip(nueva, 1e-4, None)
    return float(np.sum((nueva - ref) * np.log(nueva / ref)))


def estado_psi(valor, modelo):
    """Semáforo del PSI: Estable (< 0,10), Vigilar (0,10 a 0,25) o Alerta (> 0,25)."""
    bajo, alto = modelo['monitoreo']['umbrales_psi']
    return ESTADOS_PSI[0] if valor < bajo else ESTADOS_PSI[1] if valor <= alto else ESTADOS_PSI[2]


def monitorear(datos, modelo):
    """Compara un lote de pacientes con los datos de entrenamiento: PSI por variable y de las acciones de triaje."""
    X, _, _ = preparar_entrada(datos, modelo)
    mon = modelo['monitoreo']
    filas = []
    for j, v in enumerate(modelo['variables']):
        valor = psi(mon['variables'][v['columna']], X[:, j])
        filas.append({'Indicador': v['nombre'], 'Tipo': 'Variable de entrada',
                      'Media de referencia': v['media'], 'Media del lote': float(np.nanmean(X[:, j])),
                      'PSI': round(valor, 3), 'Estado': estado_psi(valor, modelo)})
    grupos = puntuar(datos, modelo, usar_zona_de_duda=False)['grupo_triaje']
    grupos = grupos[grupos >= 0].to_numpy()
    prop = np.bincount(grupos, minlength=3) / max(len(grupos), 1)
    ref = np.array(mon['grupos_predichos'])
    p_ref, p_new = np.clip(ref, 1e-4, None), np.clip(prop, 1e-4, None)
    valor = float(np.sum((p_new - p_ref) * np.log(p_new / p_ref)))
    filas.append({'Indicador': 'Acciones de triaje predichas', 'Tipo': 'Salida del modelo',
                  'Media de referencia': float(ref[0]), 'Media del lote': float(prop[0]),
                  'PSI': round(valor, 3), 'Estado': estado_psi(valor, modelo)})
    return pd.DataFrame(filas)
