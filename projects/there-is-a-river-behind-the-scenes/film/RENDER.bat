@echo off
setlocal
cd /d "%~dp0"
title There Is a River, Behind the Scenes: final render
rem Run "RENDER.bat nopause" from a script. Finished work is kept, so it can be started again at any time.
if not defined BLENDER if exist "D:\Blender\blender-5.3.1-windows-x64\blender.exe" set "BLENDER=D:\Blender\blender-5.3.1-windows-x64\blender.exe"
if not defined BLENDER for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender 5.3*") do set "BLENDER=%%~D\blender.exe"
if not defined BLENDER (
  echo Blender 5.3 was not found. Set BLENDER to the full path of blender.exe and run this again.
  goto bad
)
set "RUN="%BLENDER%" -b --factory-startup --python-exit-code 1 -P scene\film.py --"
echo Using "%BLENDER%"
%RUN% check || goto bad
%RUN% setup || goto bad
%RUN% water || goto bad
set TRY=0
:frames
%RUN% final
set CODE=%ERRORLEVEL%
if "%CODE%"=="0" goto finish
if "%CODE%"=="2" goto bad
if "%CODE%"=="3" goto bad
if "%CODE%"=="5" goto again
if "%CODE%"=="6" goto preview
set /a TRY+=1
echo Blender stopped, attempt %TRY% of 8. Carrying on from the last finished frame.
if %TRY% lss 8 goto frames
goto bad
:preview
rem Every second frame is done: a whole film at half the smoothness, to look at while the rest renders.
%RUN% preview
:again
set TRY=0
goto frames
:finish
%RUN% finish || goto bad
echo DONE: renders\final.mp4
if not "%~1"=="nopause" start "" renders\final.mp4
goto end
:bad
echo FAILED. Copy the lines above into the chat.
if not "%~1"=="nopause" pause
exit /b 1
:end
if not "%~1"=="nopause" pause
