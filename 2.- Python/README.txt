Se recomienda usar el entorno uv para correr este programa, pero se puede ejecutar con una instalación de Python 
normal. Se ha probado con Python 3.15 en macOS y Arch Linux. 

Como único requisito, deben hallarse generar_graficas_tablas.py y graficador_cairo.py en el mismo directorio.

Las instrucciones pueden variar ligeramente en Windows.


** Con uv **

uv venv
source .venv/bin/activate
uv pip install pycairo
uv run generar_graficas_tablas.py

** Sin uv **

python -m venv .venv
source .venv/bin/activate
pip install pycairo
python3 generar_graficas_tablas.py
