#include "ode12.hpp"
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <vector>

// La función es un void para que no se pueda precompilar.
void oscillator(double /*t*/, const double* __restrict y, double* __restrict dydt) noexcept {
    dydt[0] = y[1];
    dydt[1] = -y[0];
}

int main(int argc, char* argv[]) {
    // 1. Dimensión del sistema de ecuaciones
    constexpr std::size_t D = 2;

    // 2. Opciones: {TolAbs, TolRel, NMax, NFrac}
    OdeOptions opt{1e-6, 1e-3, 1000, 5};

    // 3. Reserva de espacio
    std::vector<double> t(opt.n_max + 1);
    std::vector<std::array<double, D>> y(opt.n_max + 1);
    std::vector<std::array<double, D>> f(opt.n_max + 1);

    // (Opcional) Reserva de espacio para rechazos
    const std::size_t max_possible_evals = opt.n_max * opt.n_frac + 2;
    std::vector<double> t_eval(max_possible_evals);
    std::vector<std::array<double, D>> f_eval(max_possible_evals);

    // 4. Intervalo de integración, condiciones iniciales. También para evitar precompilación.
    double t0 = (argc > 1) ? std::atof(argv[1]) : 0.0;
    double tf = (argc > 2) ? std::atof(argv[2]) : 10.0;
    std::array<double, D> y0 = {1.0, 0.0};
    if (argc > 4) {
        y0[0] = std::atof(argv[3]);
        y0[1] = std::atof(argv[4]);
    }

    // 5. Ejecución (llamada a ode12.o)
    OdeStats stats = ode12_2(
        &oscillator, t0, tf, y0,
        t.data(), y.data(), f.data(),
        opt,
        t_eval.data(), f_eval.data()
    );

    // Recorte de espacio
    t.resize(stats.n_points);
    y.resize(stats.n_points);
    f.resize(stats.n_points);
    t_eval.resize(stats.n_evals);
    f_eval.resize(stats.n_evals);

    // 6. Salida. Curiosamente, representa un 95% del tiempo de ejecución.
    std::cout << std::fixed << std::setprecision(6);
    std::cout << "Step |     t      |          y(t)          |       f(t, y) = dy/dt\n";
    std::cout << "----------------------------------------------------------------------\n";
    for (std::size_t i = 0; i < stats.n_points; ++i) {
        std::cout << std::setw(4) << i << " | "
                  << std::setw(10) << t[i] << " | ["
                  << std::setw(9) << y[i][0] << ", " << std::setw(9) << y[i][1] << "] | ["
                  << std::setw(9) << f[i][0] << ", " << std::setw(9) << f[i][1] << "]\n";
    }

    std::cout << "\nAccepted steps : " << (stats.n_points - 1)
              << "\nRejected steps : " << stats.n_rejected
              << "\nTotal fevals   : " << stats.n_evals << "\n";

    return 0;
}
