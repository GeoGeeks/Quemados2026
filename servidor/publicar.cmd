@echo off
setlocal
REM Publica el sitio en la carpeta SITIO. Sirve para la primera vez y para cada actualizacion de codigo.
REM Si el codigo viene de git, corra antes: git pull
REM Las cifras del servidor se conservan si son mas nuevas. No hace falta detener el servicio.
call "%~dp0variables.cmd"

"%PYTHON%" -c "import sys; sys.exit(sys.version_info < (3, 9))"
if errorlevel 1 (
    echo ERROR: hace falta Python 3.9 o posterior. Instalelo o defina PYTHON en servidor\local.cmd
    exit /b 1
)

if defined DIRECCION (
    "%PYTHON%" "%REPO%\servidor\publicar.py" --sitio "%SITIO%" --iis --direccion "%DIRECCION%"
) else (
    "%PYTHON%" "%REPO%\servidor\publicar.py" --sitio "%SITIO%" --iis
)
exit /b %errorlevel%
