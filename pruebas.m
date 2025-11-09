%[text] # pruebas.mlx
%[text] 
%[text] Este archivo contiene una serie de comprobaciones para validar el correcto funcionamiento de `ode12.mlx`. Se recomienda consultar la bibliografía del trabajo principal.
%[text] ### Tabla de contenidos
%[text] - Resolución de EDOs sencillas
%[text] - Comportamiento con problemas *stiff*
%[text] - Análisis de tiempo de ejecución
%[text] - Verificación de entradas
%[text] - Comentarios finales \
%[text] 
%[text] ## Resolución de EDOs sencillas
%[text] 
%[text] **Problema 1.**
%[text] $\\left \\{\n\\begin{array}{lcl}\nf'(t)=-f^2(t)+f(t)+1, & t\>0,\\\\\nf(0)=1.\n\\end{array}\n\\right.$
%[text] 
%[text] Resolución numérica:
f1_prime = @(t, f1) -f1^2 + f1 + 1;
tspan = [0 5];
Y0 = 1;
Tol = 1e-4;
NMax = 1e3;
NFrac = 1e3;

[T, Y, NEval] = ode12(f1_prime, tspan, Y0, Tol, NMax, NFrac) %[output:928849c2] %[output:13c3aa61] %[output:3735f734]
%[text] Representación gráfica
% Solución analítica

% Representación de la función y su aproximación

%[appendix]{"version":"1.0"}
%---
%[metadata:view]
%   data: {"layout":"onright","rightPanelPercent":40}
%---
%[output:928849c2]
%   data: {"dataType":"matrix","outputData":{"columns":127,"name":"T","rows":1,"type":"double","value":[["0.0100","0.0220","0.0339","0.0457","0.0575","0.0692","0.0809","0.0926","0.1042","0.1158","0.1274","0.1389","0.1505","0.1620","0.1736","0.1851","0.1967","0.2083","0.2198","0.2314","0.2430","0.2547","0.2663","0.2780","0.2897","0.3015","0.3132","0.3251","0.3370","0.3489"]]}}
%---
%[output:13c3aa61]
%   data: {"dataType":"matrix","outputData":{"columns":1,"name":"Y","rows":128,"type":"double","value":[["1.0000"],["1.0100"],["1.0218"],["1.0335"],["1.0449"],["1.0561"],["1.0672"],["1.0780"],["1.0887"],["1.0992"],["1.1095"],["1.1197"],["1.1297"],["1.1396"],["1.1493"]]}}
%---
%[output:3735f734]
%   data: {"dataType":"textualVariable","outputData":{"name":"NEval","value":"128"}}
%---
