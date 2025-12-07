function [T, Y, NEval] = ode12(odefun, tspan, Y0, Tol, NMax, NFrac)
    ["ode12: Resolución de EDO con método de Euler explícito con paso variable"

    "Argumentos de entrada:"
    "odefun:    Función source (f) del PC. Puede ser implementada como función anónima, m-archivo ó función simbólica (en el último caso se convertirá en una función MATLAB para poder tratarla). Se supone de clase 2, sin verificación"
    "tspan:     Vector dim 2, intervalo de integración"
    "Y0:        Vector, condiciones iniciales. Si no se proporciona como vector fila, se convierte"
    "Tol:       Escalar, cota para el error del estimador del error local"
    "NMax:      Escalar, número máximo de iteraciones. Si no converge, se devuelve la última evaluación con un warning"
    "NFrac:     Escalar, número máximo de intentos de encontrar paso. Si se pasa, se devuelve la última evaluación con un error"
    
    "Argumentos de salida:"
    "T:         Vector (columna), partición utilizada"
    "Y:         Matriz, solución aproximada. Cada fila es la solución del tiempo del índice de T"
    "NEval:     Escalar, número de evaluaciones llevadas a cabo"

    "Consideraciones:"
    "El programa puede devolver warnings (ver argumento de entrada NMax) ó errors (ver argumento de entrada NFrac, ó argumentos de entrada inválidos), que deben de ser manejados adecuadamente"
    "El programa comprueba los argumentos de entrada, salvo si odefun es de clase C^2"
    "El código está escrito en inglés por preferencia personal. "
    "El parámetro de control c=0.85. No se puede modificar."
    "Puede ser de interés leer los comentarios finales sobre la implementación particular del programa."];

    %% Variable initialization
    % Since we know a priori the maximum sizes for these arrays, we overallocate memory and trim it later
    T = zeros([NMax 1]);
    Y = zeros([NMax length(Y0)]);
    NEval = 1;

    %% Input sanitizing

    InputTypeError = "";

    if ~(isa(odefun, "function_handle"))
        InputTypeError = "odefun";
    end

    if isa(odefun, "symfun")
        InputTypeError = "";
        odefun = matlabFunction(odefun);
    end

    if ~(isvector(tspan) && numel(tspan) == 2 && isnumeric(tspan))
        InputTypeError = "tspan";
    elseif isequal(size(tspan), [1 2])
        tspan = tspan.';
    end

    if ~(isvector(Y0)) && ~isnumeric(Y0)
        InputTypeError = "Y0";
    elseif isequal(size(Y0), [1 length(Y0)])
        Y0 = Y0.';
    end

    if ~isnumeric(NMax) || ~isscalar(NMax) || NMax < 1
        InputTypeError = "NMax";
    end

    if ~isnumeric(NFrac) || ~isscalar(NFrac) || NFrac < 1
        InputTypeError = "NFrac";
    end

    if ~isnumeric(Tol) || ~isscalar(Tol) || Tol <= 0
        InputTypeError = "Tol";
    end

    if InputTypeError ~= ""
        error("Tipo de entrada inválido: %s", InputTypeError)
    end



    %% Main evaluation loop 
    t0 = tspan(1);
    tf = tspan(2);
    t_prev = t0;
    t = t0;
    T(1) = t0;

    y = Y0;
    Y(1,:) = Y0.';

    f0 = odefun(t0, y);
    f_prev = f0;
    fnorm = norm(f0, 2);

    % Control parameters
    c = 0.85;
    somenumber = 100;
    
    % Finding an initial h
    if fnorm <= eps()
        h = diff(tspan) / somenumber;
    else
        h = min(sqrt(Tol)/fnorm, diff(tspan)/somenumber);
    end

    % Loop
    for i = 1:NMax-1

        if t_prev >= tf
            break
        end

        z = y + h * f_prev;
        f = odefun(t + h, z);
        NEval = NEval + 1;
        r = h/2 * norm(f - f_prev, 2);

        % Update h if necessary
        m = 1;
        while r >= Tol && m < NFrac

            h = c * h * sqrt(Tol/r);
            z = y + h * f_prev;
            f = odefun(t+h, z);
            NEval = NEval + 1;
            r = h/2 * norm(f - f_prev, 2);

            m = m + 1;

            if m >= NFrac
                error("NFrac alcanzado")
            end
        end

        % Variable updates
        t_prev = t;
        t = t+h;
        f_prev = f;


        % Storage
        T(i+1) = t;
        Y(i+1,:) = z.';

        y = z; % This update has to go after the storage to avoid creating another variable

        h = min([c*h*sqrt(Tol/r), 2*h, tf-t]);
        
    end % Main loop

    % Memory trimming
    rows = any(Y, 2);
    cols = any(Y, 1);
    Y = Y(rows, cols);

    T = T(T ~= 0);
    if t0 == 0
        T = [t0; T]; % In case we accidentally overtrimmed t0
    end

    % Warning if NMax reached
    if NEval == NMax
            warning("NMax alcanzado")
    end
    
    %% Comentarios finales
    ["Se ha considerado el uso de t_prev, f_prev, etc. a favor de una lectura de array. Corresponde un coste de memoria menor (unos bytes), y a cambio se ahorran muchas lecturas. Esto funciona mejor asintóticamente con NMax"
    "En general, se ha preferido usar el mínimo número de veces posible la lectura de arrays"
    "En el bucle for principal, se reconoce la posibilidad de intercambiar el for+if por un while equivalente. La estructura fue elegida con vistas a una posible compilación o traducción a un lenguaje como FORTRAN. En el caso de un lenguaje C-like, un while sería preferible. En el caso de MATLAB, como no se ha paralelizado el código, son equivalentes."
    "De cara a una implementación en una base de código más amplia, el algoritmo para hallar h podría ser implementado por separado"
    "Se han tomado precauciones especiales a la hora de reutilizar variables para evitar conversiones implícitas"
    "Esta implementación es single-threaded. La paralelización es un concepto relativamente nuevo a MATLAB. Se puede ver una implementación de un método análogo en mi GitHub. sheet3.py/mixedOrder4 construye una matriz, que sería más apropiada para cálculo con GPU."
    "Cómo evolución de este método, se recomienda consultar el archivo TimeStepperRK1.hpp, un archivo header C++ que hace los mismos cálculos más rápidamente."
    "Input Sanitizing sólo devuelve el último error encontrado."];
end % Fin de función