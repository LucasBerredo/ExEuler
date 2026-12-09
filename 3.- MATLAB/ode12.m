% ODE12
% ------------------------------------------------------------------------------
% Resuelve el PVI
%           y' = f(t,y), t0 <= t <= tf
%        y(t0) = y0
% usando el método de Euler explícito con paso variable.
% En cada instante, la elección del paso se realiza estimando el error local
% y asegurando que esa estimación sea inferior a una tolerancia dada.
%
% ------------------------------------------------------------------------------
% SINTAXIS:
%   [t,y] = ode12(odefun,tspan,y0),
%   [t,y] = ode12(odefun,tspan,y0,"Name",Value)
%   [t,y,stats] = ode12(...)
%
% ------------------------------------------------------------------------------
% DESCRIPCIÓN:
%   [t,y] = ode12(odefun,tspan,y0),
%             donde tspan = [t0 tf], integra el sistema de ecuaciones diferenciales
%             y′=f(t,y) de t0 a tf con condiciones iniciales y0. Cada fila de "y"
%             se corresponde con un valor devuelto en el vector columna t.
%
%   [t,y] = ode12(odefun,tspan,y0,"Name",Value)
%             permite modificar el valor de algunos parámetros opcionales, asignando
%             valores nuevos a los establecidos por defecto.
%
%   [t,y,stats] = ode12(...)
%             devuelve una estructura con información sobre los pasos aceptados
%	          ("accepted"), tamaños de paso ("h_steps"), rechazos ("rejected", 
%	          "rejection_instants"), evaluaciones ("odefun_evals") y 
%	          finalización completa ("completed")
%
% ------------------------------------------------------------------------------
% ARGUMENTOS DE ENTRADA
% * odefun: identificador de función
%     La función dydt = odefun(t,y), para un escalar "t" y un vector "y",
%     debe devolver un vector columna "dydt" de tipo de datos single o double
%     que se corresponda con f(t,y).
%     "odefun" debe aceptar tanto argumentos de entrada t como y, aunque uno de
%     los argumentos no se utilice en la función.
%
% * tspan: intervalo de integración
%     Intervalo de integración, especificado como el vector [t0 tf].
%
% * y0: condición inicial
%     Condiciones iniciales, especificadas como vector. "y0" debe tener la misma
%     longitud que el vector de salida de "odefun", de forma que "y0" contenga
%     una condición inicial para cada ecuación definida en "odefun".
%
% * opciones, en forma de pares "Nombre" y "Valor".
%     Las opciones disponibles son (entre corchetes, el valor por defecto)
%     "TolAbs" (Tolerancia de error absoluto)      : [1.e-6], escalar positivo
%     "TolRel" (Tolerancia de error relativo)      : [1.e-3], escalar positivo
%     "NMax"   (Número máximo de pasos)            : [1000], entero positivo
%     "NFrac"  (Número máximo de fracasos por paso): [5], entero positivo
%
% ------------------------------------------------------------------------------
% ARGUMENTOS DE SALIDA
% * t: colección de instantes de la variable independiente
%     Puntos de evaluación (vector columna) donde se ha aproximado la solución
%
% * y: solución aproximada
%     Cada fila en y se corresponde con la solución en el instante devuelto en 
%     la fila correspondiente del vector columna t.
%
% * stats: variable estructura con campos:
%     accepted (pasos aceptados), rejected (rechazos totales), h_steps (vector
%     de pasos aceptados), rejection_instants (instantes de rechazo),
%     odefun_evals (evaluaciones de odefun) y completed (lógico, indica si
%     llegó a tf).


function [t,y,stats] = ode12(odefun,tspan,y0,opciones)
%
arguments
    odefun                 function_handle
    tspan            (1,2) double
    y0                     double {mustBeVector}
    opciones.TolAbs  (1,1) double {mustBePositive} = 1e-6
    opciones.TolRel  (1,1) double {mustBePositive} = 1e-3
    opciones.NMax    (1,1) double {mustBePositive, mustBeInteger} = 1000
    opciones.NFrac   (1,1) double {mustBePositive, mustBeInteger} = 5
end

% ------------------------------------------------------------------------------
% 1. PRELIMINARES

% 1.1 Acceso a los argumentos opcionales
    TolAbs = opciones.TolAbs;
    TolRel = opciones.TolRel;
    NMax   = opciones.NMax;
    NFrac  = opciones.NFrac;

% 1.2 Orden del método:
p = 1;
pow = 1/(p+1);

% 1.3 Tiempo inicial y tiempo final
t0 = tspan(1); tf = tspan(2);
if tf <= t0
    error("ode12:tspan", "Se requiere tspan = [t0 tf] con tf > t0.");
end

% 1.4 Instante inicial (se trabaja con vectores columna)
tn = t0;
yn = y0(:);         % Esto hace que yn sea COLUMNA, incluso aunque y0 sea fila
fn = double(odefun(tn,yn)); % fn también es COLUMNA
fn = fn(:); % Garantiza vector columna en doble precisión
nEval = 1;

% 1.5 Reserva de espacio: como mucho NMax pasos, es decir, NMax+1 puntos
t = zeros(NMax+1,1);
tRech = zeros(NMax+1,1);
y = zeros(NMax+1,numel(yn));
t(1)   = tn;
y(1,:) = yn.';     % En la variable de salida, yn se guarda como FILA


% 2. Estimación de h0
% Partiendo del estimador del error local de Euler se acota ||y''(t0)||_inf 
% mediante max(||f(t0,y0)||_inf, 1), teniendo precaución con división entre 0.
% Se aplica factor de seguridad 0.85.
norma_inf = @(v) norm(v(:), Inf);
tol0 = TolRel * norma_inf(yn) + TolAbs;
norm_fn = norma_inf(fn);
den = max(norm_fn, 1.0);
h_propuesto = 0.85 * sqrt(2.0 * tol0 / den);
h0 = min(tf - t0, max(1e-5 * (tf - t0), h_propuesto));
h = h0;

% Variables de seguimiento y control
step = 1;
nRechTotal = 0;
nFracConsec = 0;
h_out = zeros(NMax, 1);
EPS_MAQUINA = eps;


% 3. Bucle principal
while true
    % Comprobar cercanía al extremo final
    if abs(tf - tn) <= 10.0 * eps(tf)
        break;
    end

    % Ajuste en el último paso para no sobrepasar tf
    if tn + h >= tf
        h = tf - tn;
    end

    % Paso de prueba de Euler
    ye = yn + h * fn;

    % Evaluación extremo
    fe = double(odefun(tn + h, ye));
    fe = fe(:);
    nEval = nEval + 1;

    % Estimador del error local
    est = 0.5 * h * (fe - fn);
    toln = TolRel * norma_inf(yn) + TolAbs;
    errn = norma_inf(est);

    if errn < toln
        % ACEPTADO
        if step <= NMax
            h_out(step) = h;
        else
            h_out(end+1, 1) = h;
        end
        tn = tn + h;
        yn = ye;

        if abs(tf - tn) <= 10.0 * eps(tf)
            % Se ha llegado al extremo del intervalo
            tn = tf;
        end

        fn = fe;
        step = step + 1;
        if step <= NMax + 1
            t(step) = tn;
            y(step, :) = yn.';
        else
            t(end+1, 1) = tn;
            y(end+1, :) = yn.';
        end

        % Factor de adaptación acotado en [0.1, 2.0]
        candidato_err = max(errn, EPS_MAQUINA);
        q = min(2.0, max(0.1, 0.85 * (toln / candidato_err)^pow));
        % Se baja de 5.0 a 2.0, más conservadora, evitando saltos bruscos.
        h = h * q;
        nFracConsec = 0;

        if abs(tf - tn) <= 10.0 * eps(tf)
            break;
        end
        if step > NMax
            warning("ode12:NMaxExceeded", ...
                "Se alcanzó NMax=%d en t=%.6e antes de tf=%.6e. Sol. incompleta", ...
                NMax, tn, tf);
            break;
        end

    else
        % RECHAZADO
        nRechTotal = nRechTotal + 1;
        if nRechTotal <= length(tRech)
            tRech(nRechTotal) = tn;
        else
            tRech(end+1, 1) = tn;
        end
        nFracConsec = nFracConsec + 1;
        if nFracConsec >= NFrac
            warning("ode12:NFracExceeded", ...
                "Superado NFrac=%d rechazos consecutivos en t=%.6e. Sol. inc.", ...
                NFrac, tn);
            break;
        end

        % Factor de contracción acotado en [0.1, 0.9]
        q = min(0.9, max(0.1, 0.85 * (toln / errn)^pow));
        h = h * q;
    end
end

% 4. Recorte de espacio y variables de salida
t = t(1:step);
y = y(1:step, :);
tRech = tRech(1:nRechTotal);
h_out = h_out(1:step-1);

stats = struct();
stats.accepted = step - 1;
stats.rejected = nRechTotal;
stats.h_steps = h_out;
stats.rejection_instants = tRech;
stats.odefun_evals = nEval;
stats.completed = (abs(tf - tn) <= 10.0 * max(eps(tf), eps(tf - t0)));

end % Fin de function
