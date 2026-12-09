#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generar_graficas_tablas.py

Este fichero automatiza las gráficas y tablas para el trabajo de ExEuler.
Orden de generación:
    1. Modelo Lotka-Volterra.
    2. Oscilador Van der Pol.
    3. Atractor de Lorenz.
    4. Prothero-Robinson.
    5. Problema de Kepler.
Además:
    6. Modelo de combustión y prueba de convergencia.
    7. Modelo de Curtiss-Hirschfelder y comparativa de eficiencia.

Genera todas las figuras en formato PNG.    Salida: graficas/*.png
Genera todas las tablas en formato tex.     Salida: tablas/*.tex
"""

# Paquetes básicos
import sys
import os
import math

# Importación graficador_cairo.py / Lienzo
directorio_actual = os.path.dirname(os.path.abspath(__file__))
sys.path.append(directorio_actual)
from graficador_cairo import Lienzo

######## FUNCIONES ########
EPS_MAQUINA = 2.220446049250313e-16


def eps_escalar(x):
    ax = abs(x)
    if ax == 0.0:
        return 4.940656458412465e-324
    exp = math.floor(math.log2(ax))
    return math.ldexp(1.0, int(exp - 52))


def norma_infinito(v):
    if isinstance(v, (int, float)):
        return abs(float(v))
    return max(abs(float(x)) for x in v)


def formato_cientifico(val, decimales=4):
    """Formatea un float en notación científica LaTeX con coma decimal."""
    s = f"{val:.{decimales}e}"
    mantisa, exp = s.split("e")
    mantisa = mantisa.replace(".", ",")
    return f"{mantisa}\\times 10^{{{exp}}}"


def formato_decimal(val, decimales=1):
    """Formatea un float decimal con coma."""
    return f"{val:.{decimales}f}".replace(".", ",")


def ode12(odefun, tspan, y0, tol_abs=1e-6, tol_rel=1e-3, n_max=50000, n_frac=5):
    """
    Implementación de ode12.m en Python con EPP.
    """
    p = 1
    pow_factor = 0.5  # 1 / (p + 1)

    # Inicialización de valores
    t0 = float(tspan[0])
    tf = float(tspan[1])
    tn = t0

    # Verificación inputs
    yn = [float(y0)] if isinstance(y0, (int, float)) else [float(x) for x in y0]
    dim_y = len(yn)

    fn_provisional = odefun(tn, yn if dim_y > 1 else yn[0])
    fn = [float(fn_provisional)] if isinstance(fn_provisional, (int, float)) else [float(x) for x in fn_provisional]
    n_eval = 1

    # Más inicialización
    t_out = [tn]
    y_out = [list(yn)]
    h_out = []
    t_rech = []

    step = 1
    n_rech_total = 0
    n_frac_consec = 0

    # Estimación de h0
    tol0 = tol_rel * norma_infinito(yn) + tol_abs
    norm_fn = norma_infinito(fn)
    den = max(norm_fn, 1.0)
    h_propuesto = 0.85 * math.sqrt(2.0 * tol0 / den)
    h0 = min(tf - t0, max(1e-5 * (tf - t0), h_propuesto))
    h = h0

    while True:
        if abs(tf - tn) <= 10.0 * eps_escalar(tf):
            break

        if tn + h >= tf:
            h = tf - tn

        # Paso de prueba Euler
        ye = [y + h * f for y, f in zip(yn, fn)]

        # Evaluación extremo
        fe_provisional = odefun(tn + h, ye if dim_y > 1 else ye[0])
        fe = [float(fe_provisional)] if isinstance(fe_provisional, (int, float)) else [float(x) for x in fe_provisional]
        n_eval += 1

        # Estimador del error local
        est = [0.5 * h * (fe_i - fn_i) for fe_i, fn_i in zip(fe, fn)]
        toln = tol_rel * norma_infinito(yn) + tol_abs
        errn = norma_infinito(est)

        if errn <= toln:
            # ACEPTADO
            h_out.append(h)
            tn = tn + h
            yn = list(ye)

            if abs(tf - tn) <= 10.0 * eps_escalar(tf):
                # Se ha llegado al extremo del intervalo
                tn = tf

            fn = list(fe)
            step += 1
            t_out.append(tn)
            y_out.append(list(yn))

            # Factor de adaptación acotado en [0.1, 5.0]
            candidato_err = max(errn, EPS_MAQUINA)
            q = min(5.0, max(0.1, 0.85 * math.pow(toln / candidato_err, pow_factor)))
            h = h * q
            n_frac_consec = 0

            if abs(tf - tn) <= 10.0 * eps_escalar(tf) or step > n_max:
                break
        else:
            # RECHAZADO
            n_rech_total += 1
            t_rech.append(tn)
            n_frac_consec += 1
            if n_frac_consec >= n_frac:
                print(f"  [AVISO] Superado NFrac={n_frac} en t={tn:.4e}")
                break

            # Factor de contracción acotado en [0.1, 0.9]
            q = min(0.9, max(0.1, 0.85 * math.pow(toln / errn, pow_factor)))
            h = h * q

    stats = {
        "accepted": step - 1,
        "rejected": n_rech_total,
        "h_steps": h_out,
        "rejection_instants": t_rech,
        "odefun_evals": n_eval
    }
    return t_out, y_out, stats


def euler_cte(odefun, tspan, y0, h):
    """
    Método de Euler explícito con paso constante (h).
    """
    t0, tf = float(tspan[0]), float(tspan[1])
    yn = [float(y0)] if isinstance(y0, (int, float)) else [float(x) for x in y0]
    dim = len(yn)
    t = t0
    t_out = [t]
    y_out = [list(yn)]
    n_eval = 0
    divergencia = False

    while t < tf - 1e-12:
        h_step = min(h, tf - t)
        fn_provisional = odefun(t, yn if dim > 1 else yn[0])
        fn = [float(fn_provisional)] if isinstance(fn_provisional, (int, float)) else [float(x) for x in fn_provisional]
        n_eval += 1
        yn = [y + h_step * f for y, f in zip(yn, fn)]
        t += h_step
        t_out.append(t)
        y_out.append(list(yn))

        # Gestión error máquina
        if max(abs(x) for x in yn) > 1e12 or math.isnan(yn[0]):
            divergencia = True
            break

    return t_out, y_out, n_eval, divergencia


######## EJEMPLOS ########


def generar_ejemplos(directorio_graficas, directorio_tablas):
    print("=" * 86)
    print("  GENERACIÓN DE EJEMPLOS MATEMÁTICOS, ANÁLISIS DE CONVERGENCIA Y TABLAS")
    print("=" * 86)

    # 1. Modelo Lotka-Volterra
    print("\n[1/7] Simulando Modelo Lotka-Volterra...")
    def f_lv(t, y):
        return [1.0 * y[0] - 0.5 * y[0] * y[1],
                0.5 * y[0] * y[1] - 1.0 * y[1]]

    tspan_lv = [0.0, 25.0]
    y0_lv = [1.0, 1.0]

    t_lv, y_lv, stats_lv = ode12(f_lv, tspan_lv, y0_lv, tol_abs=1e-6, tol_rel=1e-3)
    t_lv_eul, y_lv_eul, _, _ = euler_cte(f_lv, tspan_lv, y0_lv, 0.05)

    V0 = 0.5 * y0_lv[0] - math.log(y0_lv[0]) + 0.5 * y0_lv[1] - math.log(y0_lv[1])
    drift_ode12 = [abs((0.5 * y[0] - math.log(max(y[0], 1e-10)) + 0.5 * y[1] - math.log(max(y[1], 1e-10))) - V0) for y in y_lv]
    drift_eul = [abs((0.5 * y[0] - math.log(max(y[0], 1e-10)) + 0.5 * y[1] - math.log(max(y[1], 1e-10))) - V0) for y in y_lv_eul]

    lienzo_lv = Lienzo(1100, 520, "Sistema de Lotka-Volterra: Retrato de fases. Deriva de órbitas.")
    lienzo_lv.dibujar_panel(
        rect=(70, 70, 440, 390),
        datos_series=[
            {'x': [y[0] for y in y_lv], 'y': [y[1] for y in y_lv], 'color': (0.12, 0.47, 0.71), 'grosor': 2.0, 'etiqueta': 'ode12 (órbita cerrada)'},
            {'x': [y[0] for y in y_lv_eul], 'y': [y[1] for y in y_lv_eul], 'color': (0.84, 0.15, 0.16), 'grosor': 1.6, 'estilo': 'discontinua', 'etiqueta': 'Euler fijo h=0.05 (espiral)'}
        ],
        x_label="x(t) (Población presas)", y_label="y(t) (Población depredadores)",
        titulo_panel="Retrato de Fases (x vs y)"
    )
    lienzo_lv.dibujar_panel(
        rect=(590, 70, 440, 390),
        datos_series=[
            {'x': t_lv[1:-1], 'y': drift_ode12[50:-1], 'color': (0.12, 0.47, 0.71), 'grosor': 2.0, 'etiqueta': 'Deriva ode12'},
            {'x': t_lv_eul[1:-1], 'y': drift_eul[50:-1], 'color': (0.84, 0.15, 0.16), 'grosor': 1.6, 'estilo': 'discontinua', 'etiqueta': 'Deriva Euler h=0.05'}
        ],
        x_label="Tiempo t", y_label="|V(x,y) - V_0|",
        titulo_panel="Deriva de la órbita", log_y=True
    )
    lienzo_lv.guardar(os.path.join(directorio_graficas, "fig1_lotka_volterra.png"))

    # 2. Oscilador Van der Pol
    print("\n[2/7] Simulando Oscilador Van der Pol...")
    def f_vdp(t, y):
        return [y[1], 3.0 * (1.0 - y[0]**2) * y[1] - y[0]]

    tspan_vdp = [0.0, 20.0]
    y0_vdp = [2.0, 0.0]
    t_vdp, y_vdp, stats_vdp = ode12(f_vdp, tspan_vdp, y0_vdp, tol_abs=1e-6, tol_rel=1e-3)

    lienzo_vdp = Lienzo(1100, 520, "Oscilador de Van der Pol: Ciclo Límite y Adaptación del Paso")
    lienzo_vdp.dibujar_panel(
        rect=(70, 70, 440, 390),
        datos_series=[
            {'x': [y[0] for y in y_vdp], 'y': [y[1] for y in y_vdp], 'color': (0.17, 0.63, 0.17), 'grosor': 2.0, 'etiqueta': 'Ciclo Límite (x vs dx/dt)'}
        ],
        x_label="x(t) (Posición)", y_label="y(t) (Velocidad)",
        titulo_panel="Retrato de fases"
    )
    lienzo_vdp.dibujar_panel(
        rect=(590, 70, 440, 390),
        datos_series=[
            {'x': t_vdp[:-1], 'y': stats_vdp['h_steps'], 'color': (0.58, 0.40, 0.74), 'grosor': 1.8, 'etiqueta': 'Paso (h)'}
        ],
        x_label="Tiempo t", y_label="Tamaño de paso h",
        titulo_panel="Evolución del paso (h)",
        marcas_rechazo=stats_vdp['rejection_instants']
    )
    lienzo_vdp.guardar(os.path.join(directorio_graficas, "fig2_vanderpol.png"))

    # 3. Atractor de Lorenz
    print("\n[3/7] Simulando Atractor de Lorenz...")
    def f_lorenz(t, y):
        return [10.0 * (y[1] - y[0]),
                y[0] * (28.0 - y[2]) - y[1],
                y[0] * y[1] - (8.0 / 3.0) * y[2]]

    tspan_lor = [0.0, 25.0]
    y0_lor1 = [1.0, 1.0, 1.0]
    y0_lor2 = [1.0001, 1.0, 1.0]

    t_lor1, y_lor1, stats_lor1 = ode12(f_lorenz, tspan_lor, y0_lor1, tol_abs=1e-6, tol_rel=1e-3, n_max=50000)
    t_lor2, y_lor2, _ = ode12(f_lorenz, tspan_lor, y0_lor2, tol_abs=1e-6, tol_rel=1e-3, n_max=50000)

    separacion = []
    t_comun = []
    n_pts = min(len(t_lor1), len(t_lor2))
    for i in range(n_pts):
        d = math.sqrt(sum((a - b)**2 for a, b in zip(y_lor1[i], y_lor2[i])))
        separacion.append(max(d, 1e-6))
        t_comun.append(t_lor1[i])

    lienzo_lor = Lienzo(1100, 520, "Atractor de Lorenz: Retrato de fases y sensibilidad")
    lienzo_lor.dibujar_panel(
        rect=(70, 70, 440, 390),
        datos_series=[
            {'x': [y[0] for y in y_lor1], 'y': [y[2] for y in y_lor1], 'color': (0.89, 0.47, 0.20), 'grosor': 1.2, 'etiqueta': 'Atractor extraño (x vs z)'}
        ],
        x_label="x(t)", y_label="z(t)",
        titulo_panel="Proyección del Atractor (Efecto Mariposa)"
    )
    lienzo_lor.dibujar_panel(
        rect=(590, 70, 440, 390),
        datos_series=[
            {'x': t_comun, 'y': separacion, 'color': (0.84, 0.15, 0.16), 'grosor': 2.0, 'etiqueta': 'Separación ||y1 - y2||'}
        ],
        x_label="t (tiempo)", y_label="||delta y|| (distancia)",
        titulo_panel="Sensibilidad a Condiciones Iniciales", log_y=True
    )
    lienzo_lor.guardar(os.path.join(directorio_graficas, "fig3_lorenz.png"))

    # 4. Prothero-Robinson
    print("\n[4/7] Simulando Prothero-Robinson...")
    def f_pr(t, y):
        y_val = y if isinstance(y, (int, float)) else y[0]
        return [-50.0 * (y_val - math.cos(t)) - math.sin(t)]

    tspan_pr = [0.0, 5.0]
    t_pr, y_pr, stats_pr = ode12(f_pr, tspan_pr, 1.0, tol_abs=1e-6, tol_rel=1e-3)
    t_pr_div, y_pr_div, _, _ = euler_cte(f_pr, [0.0, 5.0], 1.0, 0.043)

    lienzo_pr = Lienzo(1100, 520, "Problema de Prothero-Robinson")
    lienzo_pr.dibujar_panel(
        rect=(70, 70, 440, 390),
        datos_series=[
            {'x': t_pr, 'y': [y[0] for y in y_pr], 'color': (0.12, 0.47, 0.71), 'grosor': 2.0, 'etiqueta': 'ode12 (estable, y=cos(t))'},
            {'x': t_pr_div, 'y': [y[0] for y in y_pr_div[0:50]], 'color': (0.84, 0.15, 0.16), 'grosor': 1.6, 'estilo': 'discontinua', 'etiqueta': 'Euler h=0.043 (inestable)'}
        ],
        x_label="t (tiempo)", y_label="y(t)",
        titulo_panel="Trayectoria de la solución"
    )
    lienzo_pr.dibujar_panel(
        rect=(590, 70, 440, 390),
        datos_series=[
            {'x': t_pr[:-1], 'y': stats_pr['h_steps'], 'color': (0.17, 0.63, 0.17), 'grosor': 1.8, 'etiqueta': 'Paso h'}
        ],
        x_label="t (tiempo)", y_label="Paso h",
        titulo_panel="Paso ode12",
        lineas_h=[{'y': 0.040, 'texto': 'Límite h = 0.040', 'color': (0.84, 0.15, 0.16), 'grosor': 2.0}],
        marcas_rechazo=stats_pr['rejection_instants']
    )
    lienzo_pr.guardar(os.path.join(directorio_graficas, "fig4_prothero_robinson.png"))

    # 5. Problema de Kepler
    print("\n[5/7] Simulando Problema de Kepler...")
    def f_kepler(t, y):
        r = math.sqrt(y[0]**2 + y[1]**2)
        r3 = r**3
        return [y[2], y[3], -y[0] / r3, -y[1] / r3]

    e = 0.6
    y0_kep = [1.0 - e, 0.0, 0.0, math.sqrt((1.0 + e) / (1.0 - e))]
    tspan_kep = [0.0, 2.0 * math.pi]

    t_kep, y_kep, stats_kep = ode12(f_kepler, tspan_kep, y0_kep, tol_abs=1e-6, tol_rel=1e-3)

    lienzo_kep = Lienzo(1100, 520, "Problema de Kepler: Órbita Elíptica y Adaptación Perihelio/Afelio")
    lienzo_kep.dibujar_panel(
        rect=(70, 70, 440, 390),
        datos_series=[
            {'x': [y[0] for y in y_kep], 'y': [y[1] for y in y_kep], 'color': (0.12, 0.47, 0.71), 'grosor': 2.2, 'etiqueta': 'Órbita elíptica (e=0.6)'},
            {'x': [0.0], 'y': [0.0], 'color': (0.9, 0.6, 0.0), 'grosor': 5.0, 'marcadores': True, 'etiqueta': 'Foco gravitatorio (Sol)'}
        ],
        x_label="Coordenada x_1", y_label="Coordenada x_2",
        titulo_panel="Órbita Espacial (Perihelio r=0.4, Afelio r=1.6)"
    )
    lienzo_kep.dibujar_panel(
        rect=(590, 70, 440, 390),
        datos_series=[
            {'x': t_kep[:-1], 'y': stats_kep['h_steps'], 'color': (0.84, 0.15, 0.16), 'grosor': 1.8, 'etiqueta': 'Paso h'}
        ],
        x_label="Tiempo t", y_label="Paso temporal h",
        titulo_panel="Contracción x13 del Paso en Perihelio",
        lineas_h=[{'y': min(stats_kep['h_steps']), 'texto': f"h_min = {min(stats_kep['h_steps']):.4f} (Perihelio)", 'color': (0.2, 0.6, 0.2)}]
    )
    lienzo_kep.guardar(os.path.join(directorio_graficas, "fig5_kepler.png"))

    # 6. Modelo de combustión y análisis de convergencia
    print("\n[6/7] Simulando Modelo de combustión y convergencia...")
    def f_combustion(t, y):
        y_val = y if isinstance(y, (int, float)) else y[0]
        return [y_val**2 - y_val**3]

    _, _, stats_comb = ode12(f_combustion, [0.0, 2000.0], 1e-3, tol_abs=1e-6, tol_rel=1e-3)

    tolerancias = [1e-2, 1e-3, 1e-4, 1e-5, 1e-6]

    def f_gauss(t, y):
        y_val = y if isinstance(y, (int, float)) else y[0]
        return [-t * y_val]

    datos_conv = []
    prev_err = None
    prev_hbar = None

    for tol in tolerancias:
        t_c, y_c, st_c = ode12(f_gauss, [0.0, 2.0], 1.0, tol_abs=tol * 1e-3, tol_rel=tol)
        errs = [abs(y[0] - math.exp(-0.5 * t * t)) for t, y in zip(t_c, y_c)]
        err_max = max(errs)
        hbar = 2.0 / st_c['accepted']

        if prev_err is not None and prev_hbar is not None:
            p_emp = math.log(prev_err / err_max) / math.log(prev_hbar / hbar)
        else:
            p_emp = None

        datos_conv.append({
            'tol': tol,
            'n_acc': st_c['accepted'],
            'n_rej': st_c['rejected'],
            'n_eval': st_c['odefun_evals'],
            'hbar': hbar,
            'err_max': err_max,
            'p_emp': p_emp
        })
        prev_err = err_max
        prev_hbar = hbar

    lienzo_conv = Lienzo(1100, 520, "Análisis de Orden de Convergencia Global: O(h) y O(sqrt(Tol))")
    lienzo_conv.dibujar_panel(
        rect=(70, 70, 440, 390),
        datos_series=[
            {'x': [d['hbar'] for d in datos_conv], 'y': [d['err_max'] for d in datos_conv], 'color': (0.12, 0.47, 0.71), 'grosor': 2.2, 'marcadores': True, 'etiqueta': 'Error global vs h_medio'},
            {'x': [d['hbar'] for d in datos_conv], 'y': [0.24 * d['hbar'] for d in datos_conv], 'color': (0.84, 0.15, 0.16), 'grosor': 1.6, 'estilo': 'discontinua', 'etiqueta': 'Pendiente teórica p = 1.0'}
        ],
        x_label="Paso promedio h_medio", y_label="Error Global Maximo",
        titulo_panel="Convergencia vs Paso h (Escala Log-Log)",
        log_x=True, log_y=True
    )
    lienzo_conv.dibujar_panel(
        rect=(590, 70, 440, 390),
        datos_series=[
            {'x': [d['tol'] for d in datos_conv], 'y': [d['err_max'] for d in datos_conv], 'color': (0.17, 0.63, 0.17), 'grosor': 2.2, 'marcadores': True, 'etiqueta': 'Error vs TolRel'},
            {'x': [d['tol'] for d in datos_conv], 'y': [0.31 * math.sqrt(d['tol']) for d in datos_conv], 'color': (0.58, 0.40, 0.74), 'grosor': 1.6, 'estilo': 'discontinua', 'etiqueta': 'Pendiente O(Tol^{0.5}) (EPP)'}
        ],
        x_label="Tolerancia Relativa TolRel", y_label="Error Global Maximo",
        titulo_panel="Escalado del Error vs Tolerancia",
        log_x=True, log_y=True
    )
    lienzo_conv.guardar(os.path.join(directorio_graficas, "fig6_convergencia_orden.png"))

    # 7. Modelo de Curtiss-Hirschfelder y eficiencia computacional
    print("\n[7/7] Simulando Modelo de Curtiss-Hirschfelder y eficiencia...")
    def f_curtiss_hirschfelder(t, y):
        y_val = y if isinstance(y, (int, float)) else y[0]
        return [-50.0 * (y_val - math.cos(t))]

    _, _, stats_ch = ode12(f_curtiss_hirschfelder, [0.0, 4.0], 2.0, tol_abs=1e-6, tol_rel=1e-3)

    tols_eficiencia = [1e-2, 5e-3, 2e-3, 1e-3, 5e-4, 2e-4, 1e-4]
    evals_ode12 = []
    errs_ode12 = []

    evals_eul_const = []
    errs_eul_const = []

    E0_kep = -0.5
    for tol in tols_eficiencia:
        _, yk, stk = ode12(f_kepler, tspan_kep, y0_kep, tol_abs=tol * 1e-3, tol_rel=tol)
        evals_ode12.append(stk['odefun_evals'])
        drifts = [abs(0.5 * (y[2]**2 + y[3]**2) - 1.0 / math.sqrt(y[0]**2 + y[1]**2) - E0_kep) for y in yk]
        errs_ode12.append(max(drifts))

    for h_paso in [0.05, 0.03, 0.02, 0.015, 0.01, 0.007, 0.005]:
        _, ye, ne, _ = euler_cte(f_kepler, tspan_kep, y0_kep, h_paso)
        evals_eul_const.append(ne)
        drifts = [abs(0.5 * (y[2]**2 + y[3]**2) - 1.0 / math.sqrt(y[0]**2 + y[1]**2) - E0_kep) for y in ye]
        errs_eul_const.append(max(drifts))

    lienzo_efi = Lienzo(1100, 520, "Eficiencia Computacional: ode12 (Paso Variable) vs Euler Constante")
    lienzo_efi.dibujar_panel(
        rect=(100, 70, 900, 390),
        datos_series=[
            {'x': evals_ode12, 'y': errs_ode12, 'color': (0.12, 0.47, 0.71), 'grosor': 2.5, 'marcadores': True, 'etiqueta': 'ode12 (Paso Variable Adaptable)'},
            {'x': evals_eul_const, 'y': errs_eul_const, 'color': (0.84, 0.15, 0.16), 'grosor': 2.0, 'estilo': 'discontinua', 'marcadores': True, 'etiqueta': 'Euler Clásico (Paso Constante)'}
        ],
        x_label="Evaluaciones de la Función (N_eval)", y_label="Deriva Máxima de Energía |E - E_0|",
        titulo_panel="Diagrama Trabajo-Precisión (Problema de Kepler)",
        log_x=True, log_y=True
    )
    lienzo_efi.guardar(os.path.join(directorio_graficas, "fig7_comparativa_eficiencia.png"))

    ######## TABLAS ########

    print("\nExportando Tablas Resumen en LaTeX...")
    os.makedirs(directorio_tablas, exist_ok=True)

    # Tabla 1: Resumen de resultados (7 problemas)
    sistemas_principales = [
        ("Lotka-Volterra", "[0,25]", stats_lv),
        ("Van del Pol", "[0,20]", stats_vdp),
        ("Atractor Lorenz", "[0,25]", stats_lor1),
        ("Prothero-Robinson", "[0,\\phantom{0}5]", stats_pr),
        ("Órbita de Kepler", "[0, 2\\pi]", stats_kep),
    ]
    sistemas_adicionales = [
        ("Combustión", "[0, 2000]", stats_comb),
        ("Curtiss-Hirschfelder", "[0,4]", stats_ch),
    ]

    def formatear_fila_resumen(nombre, span_tex, st):
        h_min = min(st['h_steps'])
        h_max = max(st['h_steps'])
        ratio = h_max / h_min
        return (
            f"    {nombre} & ${span_tex}$ & ${st['accepted']}$ & ${st['rejected']}$ & "
            f"${st['odefun_evals']}$ & ${formato_cientifico(h_min)}$ & "
            f"${formato_cientifico(h_max)}$ & ${formato_decimal(ratio, 1)}$\\\\\n"
        )

    tex_stats = "% Tabla generada automáticamente por generar_graficas_tablas.py\n"
    tex_stats += "\\begin{table}[h]\n"
    tex_stats += "    \\centering\n"
    tex_stats += "    \\resizebox{\\textwidth}{!}{\n"
    tex_stats += "    \\begin{tabular}{|c|ccccccc|}\n"
    tex_stats += "    \\hline\n"
    tex_stats += "    \\textbf{Problema} & $\\mathbf{[t_0, t_f]}$ & \\textbf{Aceptados} & \\textbf{Rechazados} & \\textbf{Evaluaciones} & $\\mathbf{h_{\\min}}$ & $\\mathbf{h_{\\max}} $ & $\\mathbf{h_{\\max}/h_{\\min}}$\\\\\n"
    tex_stats += "    \\hline\\hline\n"
    for nom, span, st in sistemas_principales:
        tex_stats += formatear_fila_resumen(nom, span, st)
    tex_stats += "    \\hline\\hline \n"
    for nom, span, st in sistemas_adicionales:
        tex_stats += formatear_fila_resumen(nom, span, st)
    tex_stats += "    \\hline\n"
    tex_stats += "    \\end{tabular}}\n"
    tex_stats += "    \\caption{Resumen de resultados}\n"
    tex_stats += "\\end{table}\n"

    with open(os.path.join(directorio_tablas, "tabla_estadisticas.tex"), "w", encoding="utf-8") as f:
        f.write(tex_stats)

    # Tabla 2: Orden de convergencia empírico
    tex_conv = "% Tabla generada automáticamente por generar_graficas_tablas.py\n"
    tex_conv += "\\begin{table}[h]\n"
    tex_conv += "    \\centering\n"
    tex_conv += "    \\begin{tabular}{|c|ll|c|c|c|}\n"
    tex_conv += "    \\hline \n"
    tex_conv += "    $\\mbox{\\textbf{TolRel}}$ & \\textbf{Aceptados} & \\textbf{Rechazados} & $\\mathbf{\\mathbb{E}[h]}$ & $\\mathbf{\\max|e_n|}$ & $\\mathbf{p}$\\\\\n"
    tex_conv += "    \\hline\\hline\n"
    for idx, d in enumerate(datos_conv):
        exp_tol = int(round(math.log10(d['tol'])))
        p_str = "--" if idx == 0 else f"${formato_decimal(d['p_emp'], 3)}$"
        tex_conv += (
            f"    $10^{{{exp_tol}}}$ & ${d['n_acc']}$ & ${d['n_eval']}$ & "
            f"${formato_cientifico(d['hbar'])}$ & ${formato_cientifico(d['err_max'])}$ & {p_str} \\\\\n"
        )
    tex_conv += "    \\hline\n"
    tex_conv += "    \\end{tabular}\n"
    tex_conv += "    \\caption{Orden de convergencia empírico de \\texttt{ode12} para \\ref{eq:PruebaConvergencia}}\n"
    tex_conv += "\\end{table}\n"

    with open(os.path.join(directorio_tablas, "tabla_convergencia.tex"), "w", encoding="utf-8") as f:
        f.write(tex_conv)

    print(" [TABLA GUARDADA] ", directorio_tablas)

    print("\nGeneración completada. Fin de programa.")



# Punto de entrada al programa
if __name__ == "__main__":
    dir_graf = os.path.join(directorio_actual, "graficas")
    dir_tab = os.path.join(directorio_actual, "tablas")
    os.makedirs(dir_graf, exist_ok=True)
    os.makedirs(dir_tab, exist_ok=True)
    generar_ejemplos(dir_graf, dir_tab)