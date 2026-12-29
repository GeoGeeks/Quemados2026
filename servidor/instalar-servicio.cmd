@echo off
setlocal
REM Solo para el despliegue por puerto: instala el servicio de Windows con NSSM.
REM Se corre UNA vez, como administrador y despues de publicar.cmd
call "%~dp0variables.cmd"

if not exist "%NSSM%" (
    echo ERROR: no se encontro %NSSM%. Defina NSSM en servidor\local.cmd
    exit /b 1
)
if not exist "%SITIO%\index.html" (
    echo ERROR: no hay sitio en %SITIO%. Corra antes publicar.cmd
    exit /b 1
)
set "NodeExe="
if exist "%NODE%" set "NodeExe=%NODE%"
if not defined NodeExe for /f "delims=" %%i in ('where "%NODE%" 2^>nul') do if not defined NodeExe set "NodeExe=%%i"
if not defined NodeExe (
    echo ERROR: no se encontro Node. Defina NODE en servidor\local.cmd
    exit /b 1
)
sc query "%SERVICIO%" >nul 2>&1
if not errorlevel 1 (
    echo ERROR: el servicio %SERVICIO% ya existe. No se cambio nada.
    exit /b 1
)
netstat -ano | findstr /R /C:":%PUERTO% .*LISTENING" >nul
if not errorlevel 1 (
    echo ERROR: el puerto %PUERTO% esta ocupado. Defina otro PUERTO en servidor\local.cmd
    exit /b 1
)

if not exist "%REPO%\servidor\registro" mkdir "%REPO%\servidor\registro"
"%NSSM%" install "%SERVICIO%" "%NodeExe%" servidor.mjs
if errorlevel 1 (
    echo ERROR: NSSM no pudo instalar el servicio. Abra la consola como administrador.
    exit /b 1
)
"%NSSM%" set "%SERVICIO%" AppDirectory "%REPO%\servidor"
"%NSSM%" set "%SERVICIO%" AppEnvironmentExtra "PORT=%PUERTO%" "HOST=127.0.0.1" "SITIO=%SITIO%"
"%NSSM%" set "%SERVICIO%" DisplayName "Quemados - sitio web"
"%NSSM%" set "%SERVICIO%" Start SERVICE_AUTO_START
"%NSSM%" set "%SERVICIO%" AppExit Default Restart
"%NSSM%" set "%SERVICIO%" AppRestartDelay 3000
"%NSSM%" set "%SERVICIO%" AppStdout "%REPO%\servidor\registro\web.out.log"
"%NSSM%" set "%SERVICIO%" AppStderr "%REPO%\servidor\registro\web.err.log"
"%NSSM%" set "%SERVICIO%" AppRotateFiles 1
"%NSSM%" set "%SERVICIO%" AppRotateBytes 10485760
"%NSSM%" start "%SERVICIO%"
ping -n 4 127.0.0.1 >nul
"%PYTHON%" "%REPO%\servidor\comprobar.py" --sitio "%SITIO%" --url "http://127.0.0.1:%PUERTO%/"
exit /b %errorlevel%
