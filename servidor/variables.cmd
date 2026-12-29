@echo off
REM Valores comunes de los scripts. Para cambiarlos NO edite este archivo:
REM cree servidor\local.cmd (git lo ignora) con lineas como  set "SITIO=D:\sitios\quemados"
if exist "%~dp0local.cmd" call "%~dp0local.cmd"

for %%i in ("%~dp0..") do set "REPO=%%~fi"
REM Carpeta publicada: la que ve IIS o el servicio
if not defined SITIO set "SITIO=C:\inetpub\quemados\sitio"
if "%SITIO:~-1%"=="\" set "SITIO=%SITIO:~0,-1%"
REM DIRECCION es opcional: la direccion publica, para la imagen que sale al compartir el enlace
if not defined PYTHON set "PYTHON=python"
if not defined NODE set "NODE=node"
if not defined NSSM set "NSSM=C:\nssm\nssm.exe"
if not defined SERVICIO set "SERVICIO=QuemadosWeb"
if not defined PUERTO set "PUERTO=3050"
exit /b 0
