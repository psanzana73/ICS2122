@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Corridas de cargas G12

echo ============================================
echo  Corridas de tamano de cargas - G12
echo ============================================
echo.

rem --- 1. Buscar Python ---
set "PY="
where py >nul 2>nul && set "PY=py"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo [ERROR] No encuentro Python en este computador.
    echo Instala Python 3.11 o mas nuevo desde python.org
    echo y marca "Add python.exe to PATH" al instalar.
    goto fin
)
echo [1/4] Python encontrado:
%PY% --version
echo.

rem --- 2. Crear el entorno (solo la primera vez) ---
if not exist ".venv\Scripts\python.exe" (
    echo [2/4] Creando el entorno .venv ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno.
        goto fin
    )
) else (
    echo [2/4] El entorno .venv ya existe.
)
set "VPY=.venv\Scripts\python.exe"
echo.

rem --- 3. Instalar librerias ---
echo [3/4] Instalando librerias (puede tardar unos minutos la primera vez) ...
"%VPY%" -m pip install --upgrade pip >nul
"%VPY%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Fallo la instalacion de librerias.
    goto fin
)
rem La licencia de este computador es para Gurobi 13: fijar gurobipy 13
"%VPY%" -m pip install "gurobipy>=13,<14"
if errorlevel 1 (
    echo [ERROR] No se pudo instalar gurobipy 13.
    goto fin
)
echo.

rem --- 4. Revisar Gurobi ---
echo [4/4] Revisando la licencia de Gurobi ...
"%VPY%" -c "import gurobipy; gurobipy.Model().dispose()"
if errorlevel 1 (
    echo.
    echo [ERROR] Gurobi no funciona. Lee el mensaje de arriba.
    echo Pidela en gurobi.com con tu correo UC ^(Academic WLS^),
    echo descarga gurobi.lic y dejala en %USERPROFILE%\gurobi.lic
    echo Despues vuelve a hacer doble clic en CORRER.bat
    goto fin
)
echo Licencia OK.
echo.

echo ============================================
echo  Todo listo. Partiendo las corridas.
echo  Tarda entre 1,5 y 2 horas. NO cierres esta ventana.
echo  Deja el computador enchufado y sin suspender.
echo ============================================
echo.
"%VPY%" correr_cargas.py %*

:fin
echo.
pause
