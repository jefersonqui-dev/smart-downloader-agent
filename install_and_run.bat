@echo off
setlocal
title Instalador Agente de Descargas Inteligente AI

echo ========================================================
echo      AGENTE DE DESCARGAS E INGESTA DE MEDIA (AI)
echo ========================================================
echo.

:: 1. Verificacion de Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python no esta instalado o no esta en el PATH.
    echo Por favor instala Python 3.10+ desde python.org
    pause
    exit /b
)

:: 2. Creacion de Entorno Virtual
if not exist "venv" (
    echo [INFO] Creando entorno virtual aislado (venv)...
    python -m venv venv
)

:: 3. Activacion y Dependencias
echo [INFO] Activando entorno y actualizando dependencias...
call venv\Scripts\activate
python -m pip install --upgrade pip
if exist requirements.txt (
    pip install -r requirements.txt
) else (
    echo [ERROR] No se encontro requirements.txt
    pause
    exit /b
)

:: 4. Instalacion de binarios de Playwright
echo [INFO] Instalando navegadores de Playwright...
playwright install chromium

:: 5. Verificacion de FFmpeg (Crucial para audio)
where ffmpeg >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo [ADVERTENCIA] FFmpeg no detectado en el sistema.
    echo Para la conversion a MP3, este agente necesita FFmpeg.
    echo 1. Descarga FFmpeg de https://ffmpeg.org/download.html
    echo 2. Agrega la carpeta /bin de ffmpeg a tus Variables de Entorno.
    echo.
    echo El script intentara correr, pero la conversion podria fallar.
    pause
)

echo.
echo ========================================================
echo           INSTALACION COMPLETADA CON EXITO
echo ========================================================
echo.
echo Iniciando el Agente...
echo.

python agente_descargas.py

pause