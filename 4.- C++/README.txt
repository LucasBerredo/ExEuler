1. Cómo ejecutar

*NOTA:* Verifique que tiene un compilador de C++ instalado en su máquina (como clang).

El archivo Makefile debería detectar su SO y arquitectura de procesador, para compilar adecuadamente.

En el caso de que la compilación no se ejecute correctamente, verifique que su editor de texto no haya reemplazado las tabulaciones de Makefile por espacios.

Para compilar, ejecute:

make run

El software sólo ha sido compilado en macOS con un procesador x86_64. 

2. Medición de tiempo

Debido al bajo tiempo de ejecución del programa, se propone el siguiente recorte de Python para su medición. Asegúrese de haber compilado antes.


python3 -c '
    import time, subprocess
    start = time.perf_counter_ns()
    for _ in range(1000):
        subprocess.run(["./ode12_solver"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    end = time.perf_counter_ns()
    total_us = (end - start) / 1_000.0
    print(f"Total time (1000 runs): {total_us:,.2f} µs")
    print(f"Average time per run:   {total_us / 1000:,.3f} µs")
'


3. Explicación de los archivos

Se proponen cuatro archivos:

- Makefile: el archivo de compilación.
- main.cpp: archivo para modificación del PVI.
- ode12.cpp: archivo suplementario.
- ode12.hpp: fichero header, conteniendo la implementación del método de Euler explícito con paso variable.

La estructura ortodoxa de este programa sirve para evitar que el compilador sea demasiado ambicioso y precompile el método.

