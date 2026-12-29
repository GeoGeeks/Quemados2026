@echo off
setlocal
REM Trae las cifras del INS. Este es el archivo que corre la tarea programada.
REM Termina con 0 si todo fue bien y con 1 si fallo. Registro: servidor\registro\tarea.log
REM Fuera de diciembre y enero no consulta; para forzarlo: actualizar-cifras.cmd --siempre
call "%~dp0variables.cmd"
"%PYTHON%" "%REPO%\servidor\tarea.py" --sitio "%SITIO%" %*
exit /b %errorlevel%
