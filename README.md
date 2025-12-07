# ExEuler

Implementación versátil del método de Euler explícito usando MATLAB. 

El programa y los documentos asociados han sido escritos para la asignatura de Resolución Numérica de Ecuaciones Diferenciales Ordinarias en la Universidad de Oviedo.

## Ejecutar el código

El archivo ```ode12.m``` está escrito como sustituto _drop-in_ para el programa ```ode23``` de MATLAB. Más información sobre su uso está disponible más abajo y en el propio programa.

El archivo Live Script ```pruebas.mlx``` (también convertido a texto simple como ```pruebas_run.m``` para MATLAB >= 2025a u otros editores de texto) contiene una serie de funciones para demostrar la utilidad del método.

## Comentarios generales (disponibles también en la propia función)

**Argumentos de entrada:**

```odefun:```    Función source (f) del PC. Puede ser implementada como función anónima, m-archivo ó función simbólica (en el último caso se convertirá en una función MATLAB para poder tratarla). Se supone de clase 2, sin verificación.

```tspan:```     Vector dim 2, intervalo de integración.

```Y0:```        Vector, condiciones iniciales. Si no se proporciona como vector fila, se convierte.

```Tol:```       Escalar, cota para el error del estimador del error local.

```NMax:```      Escalar, número máximo de iteraciones. Si no converge, se devuelve la última evaluación con un warning.

```NFrac:```     Escalar, número máximo de intentos de encontrar paso. Si se pasa, se devuelve la última evaluación con un error.

**Argumentos de salida:**

```T:```         Vector (columna), partición utilizada.

```Y:```         Matriz, solución aproximada. Cada fila es la solución del tiempo del índice de T.

```NEval:```     Escalar, número de evaluaciones llevadas a cabo.

**Consideraciones:**
- El programa puede devolver warnings (ver argumento de entrada NMax) ó errors (ver argumento de entrada NFrac, ó argumentos de entrada inválidos), que deben de ser manejados adecuadamente.
- El programa comprueba los argumentos de entrada, salvo si odefun es de clase C^2.
- El código está escrito en inglés por preferencia personal.
- El parámetro de control c=0.85. No se puede modificar.
- Puede ser de interés leer los comentarios finales sobre la implementación particular del programa.

## Comentarios particulares (disponibles también en la propia función)

- Se ha considerado el uso de t_prev, f_prev, etc. a favor de una lectura de array. Corresponde un coste de memoria menor (unos bytes), y a cambio se ahorran muchas lecturas. Esto funciona mejor asintóticamente con NMax.
- En general, se ha preferido usar el mínimo número de veces posible la lectura de arrays.
- En el bucle for principal, se reconoce la posibilidad de intercambiar el for+if por un while equivalente. La estructura fue elegida con vistas a una posible compilación o traducción a un lenguaje como FORTRAN. En el caso de un lenguaje C-like, un while sería preferible. En el caso de MATLAB, como no se ha paralelizado el código, son equivalentes.
- De cara a una implementación en una base de código más amplia, el algoritmo para hallar h podría ser implementado por separado.
- Se han tomado precauciones especiales a la hora de reutilizar variables para evitar conversiones implícitas.
- Esta implementación es single-threaded. La paralelización es un concepto relativamente nuevo a MATLAB. Se puede ver una implementación de un método análogo en mi GitHub. sheet3.py/mixedOrder4 construye una matriz, que sería más apropiada para cálculo con GPU.
- Cómo evolución de este método, se recomienda consultar el archivo ```TimeStepperRK1.hpp```, un archivo header C++ que hace los mismos cálculos más rápidamente.
- Input Sanitizing sólo devuelve el último error encontrado.