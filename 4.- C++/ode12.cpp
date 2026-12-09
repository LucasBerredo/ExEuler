#include "ode12.hpp"

OdeStats ode12_2(OdeFunc odefun,
                 double t0,
                 double tf,
                 const std::array<double, 2>& y0,
                 double* __restrict t_out,
                 std::array<double, 2>* __restrict y_out,
                 std::array<double, 2>* __restrict f_out,
                 const OdeOptions& opt,
                 double* __restrict t_eval_out,
                 std::array<double, 2>* __restrict f_eval_out) noexcept
{
    return ode12<2>(odefun, t0, tf, y0,
                    t_out, y_out, f_out, opt,
                    t_eval_out, f_eval_out);
}
