@echo off
cd /d "%~dp0"
title Weltuntergang Online Co-op - JOIN (oyuncu 2)
echo ==================================================
echo  Weltuntergang Online Co-op - JOIN (oyuncu 2)
echo ==================================================
echo.
echo Simdi CODE gorunecek: host'a gonder, onunkini buraya yapistir.
echo Bu pencereyi kapatma. Oyunda: ESC menu (ikiniz de durur), Tab harita, Alt+Enter pencere/tam ekran, F10 cikis
splitwolf-welt.exe --join
if errorlevel 1 (
  echo.
  echo Oyun hata ile kapandi. net-log.txt ve net-code.txt dosyalarini Claude'a gonder.
  pause
)
