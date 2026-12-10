@echo off
cd /d "%~dp0"
if not exist "data" mkdir "data"
if not exist "data\config" mkdir "data\config"
if not exist "data\cache" mkdir "data\cache"
if not exist "data\saves" mkdir "data\saves"
echo Starting Battle Panic (Chinese) with Ruffle...
start "" "%~dp0ruffle\ruffle.exe" --config "%~dp0data\config" --cache-directory "%~dp0data\cache" --save-directory "%~dp0data\saves" "%~dp0BattlePanic-Hacked-zh.swf"
