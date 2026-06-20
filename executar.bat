@echo off
setlocal

where py >nul 2>nul
if %errorlevel%==0 (
    py main.py %*
    exit /b %errorlevel%
)

where python >nul 2>nul
if %errorlevel%==0 (
    python main.py %*
    exit /b %errorlevel%
)

echo Python nao encontrado. Instale Python 3.10 ou superior, ou execute com o caminho completo do interpretador.
exit /b 1
