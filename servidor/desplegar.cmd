@echo off
setlocal
REM UNICO script que hay que correr para desplegar o actualizar. Consola como administrador.
REM   desplegar.cmd          deja el sitio listo en la carpeta SITIO, para una aplicacion de IIS
REM   desplegar.cmd puerto   ademas lo deja corriendo como servicio en el puerto PUERTO
REM Despues solo queda programar actualizar-cifras.cmd. Valores: servidor\variables.cmd
call "%~dp0variables.cmd"
if not "%~1"=="" if /i not "%~1"=="puerto" (
    echo ERROR: la unica opcion es: puerto
    exit /b 1
)

echo [1/3] Publicando el sitio en %SITIO%
call "%~dp0publicar.cmd"
if errorlevel 1 (
    echo ERROR: no se pudo publicar. Revise el mensaje de arriba.
    exit /b 1
)

echo [2/3] Trayendo las cifras del INS
set "CIFRAS=0"
call "%~dp0actualizar-cifras.cmd" --siempre
if errorlevel 1 set "CIFRAS=1"

if /i not "%~1"=="puerto" (
    echo [3/3] Falta apuntar la aplicacion de IIS a %SITIO%
    goto fin
)
echo [3/3] Servicio %SERVICIO% en el puerto %PUERTO%
sc query "%SERVICIO%" >nul 2>&1
if errorlevel 1 (
    call "%~dp0instalar-servicio.cmd"
) else (
    "%NSSM%" restart "%SERVICIO%"
)
if errorlevel 1 (
    echo ERROR: el servicio no quedo funcionando. Revise servidor\registro\web.err.log
    exit /b 1
)

:fin
echo.
if "%CIFRAS%"=="1" (
    echo AVISO: el sitio quedo publicado, pero no se pudieron traer las cifras del INS.
    echo Revise la salida a internet y servidor\registro\tarea.log
)
echo Programe esta tarea, tres veces al dia: %REPO%\servidor\actualizar-cifras.cmd
exit /b %CIFRAS%
