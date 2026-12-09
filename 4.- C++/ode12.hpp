#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <limits>

struct OdeOptions {
    double tol_abs = 1e-6;
    double tol_rel = 1e-3;
    std::size_t n_max = 1000;
    std::size_t n_frac = 5;
};

struct OdeStats {
    std::size_t n_points = 0;   
    std::size_t n_evals  = 0;  
    std::size_t n_rejected = 0; 
};


// Punto de entrada. Con algo de ofuscacion para que no pueda ser precompilado.
using OdeFunc = void (*)(double, const double* __restrict, double* __restrict) noexcept;

OdeStats ode12_2(OdeFunc odefun,
                 double t0,
                 double tf,
                 const std::array<double, 2>& y0,
                 double* __restrict t_out,
                 std::array<double, 2>* __restrict y_out,
                 std::array<double, 2>* __restrict f_out,
                 const OdeOptions& opt,
                 double* __restrict t_eval_out = nullptr,
                 std::array<double, 2>* __restrict f_eval_out = nullptr) noexcept;

// D: Dimensión del sistema
// Contiene:
//   - Tiempos intermedios, estados, evaluaciones
//   - Evaluaciones rechazadas
template <std::size_t D, typename OdeFun>
OdeStats ode12(OdeFun&& odefun,
               double t0,
               double tf,
               const std::array<double, D>& y0,
               double* __restrict t_out,                  // No. max: n_max + 1
               std::array<double, D>* __restrict y_out,   // No. max: n_max + 1
               std::array<double, D>* __restrict f_out,   // No. max: n_max + 1 
               const OdeOptions& opt = {},
               double* __restrict t_eval_out = nullptr,                // No. max: n_max * n_frac + 2
               std::array<double, D>* __restrict f_eval_out = nullptr) noexcept 
{
    OdeStats stats{};
    if (tf <= t0) return stats;

    double tn = t0;
    t_out[0] = tn;
    y_out[0] = y0;

    // Evaluar directamente (sin copiar, ahorra 1 instrucción)
    double* __restrict fn = f_out[0].data();
    odefun(tn, y_out[0].data(), fn);
    stats.n_evals = 1;

    if (t_eval_out && f_eval_out) {
        t_eval_out[0] = tn;
        f_eval_out[0] = f_out[0];
    }

    // Norma infinito en una única pasada
    double norm_yn = 0.0;
    double norm_fn = 1.0;
    for (std::size_t i = 0; i < D; ++i) {
        norm_yn = std::max(norm_yn, std::abs(y_out[0][i]));
        norm_fn = std::max(norm_fn, std::abs(fn[i]));
    }

    double toln = std::fma(opt.tol_rel, norm_yn, opt.tol_abs);
    const double dt_total = tf - t0;
    double h = std::min(dt_total, 
                        std::max(1e-5 * dt_total, 0.85 * std::sqrt((2.0 * toln) / norm_fn)));

    const double tf_eps_tol = 10.0 * std::abs(tf) * std::numeric_limits<double>::epsilon();
    const double t_stop = tf - tf_eps_tol;

    std::size_t step = 0;
    std::size_t n_frac_consec = 0;

    while (tn < t_stop && step < opt.n_max) {
        if (tn + h >= tf) {
            h = tf - tn;
        }

        const double t_trial = tn + h;
        const double* __restrict yn_ptr = y_out[step].data();
        const double* __restrict fn_ptr = f_out[step].data();
        double* __restrict ye_ptr = y_out[step + 1].data();
        double* __restrict fe_ptr = f_out[step + 1].data();

        // 'ye'-> y_out[step + 1] directamente, y calcular su norma
        double norm_ye = 0.0;
        for (std::size_t i = 0; i < D; ++i) {
            double val = std::fma(h, fn_ptr[i], yn_ptr[i]);
            ye_ptr[i] = val;
            norm_ye = std::max(norm_ye, std::abs(val));
        }

        // Evaluar odefun y almacenar directamente en f_out[step + 1]
        odefun(t_trial, ye_ptr, fe_ptr);

        if (t_eval_out && f_eval_out) {
            t_eval_out[stats.n_evals] = t_trial;
            f_eval_out[stats.n_evals] = f_out[step + 1];
        }
        ++stats.n_evals;

        // Calculo max |fe[i] - fn[i]|
        double max_df = 0.0;
        for (std::size_t i = 0; i < D; ++i) {
            max_df = std::max(max_df, std::abs(fe_ptr[i] - fn_ptr[i]));
        }
        const double errn = 0.5 * h * max_df;

        if (errn <= toln) {
            // Paso aceptado: y_out[step + 1] y f_out[step + 1] estan en su sitio
            tn = t_trial;
            if (tf - tn <= tf_eps_tol) {
                tn = tf;
            }

            ++step;
            t_out[step] = tn;

            toln = std::fma(opt.tol_rel, norm_ye, opt.tol_abs);
            n_frac_consec = 0;

            if (tn >= t_stop) break;

            double err_safe = std::max(errn, std::numeric_limits<double>::epsilon());
            double q = std::min(5.0, 0.85 * std::sqrt(toln / err_safe));
            h *= q;
        } else {
            // Paso rechazado: se sobreescriben
            ++stats.n_rejected;
            if (++n_frac_consec >= opt.n_frac) {
                break;
            }

            double q = std::max(0.1, 0.85 * std::sqrt(toln / errn));
            h *= q;
        }
    }

    stats.n_points = step + 1;
    return stats;
}
