@echo off
setlocal
cd /d "%~dp0"
title Final render
rem This PC: Blender and ffmpeg are unpacked on D, and Blender keeps its settings there too.
if exist "D:\Blender\blender-5.3.1-windows-x64\blender.exe" if not defined BLENDER set "BLENDER=D:\Blender\blender-5.3.1-windows-x64\blender.exe"
if exist "D:\Blender\user" set "BLENDER_USER_RESOURCES=D:\Blender\user"
if exist "D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe" set "PATH=D:\ffmpeg\ffmpeg-9.1-essentials_build\bin;%PATH%"
if not defined BLENDER for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender 5*") do set "BLENDER=%%~D\blender.exe"
if not defined BLENDER (
  echo Blender 5 was not found. Type its full path, ending in blender.exe:
  set /p BLENDER=
)
echo Rendering with "%BLENDER%"
echo You can close this window at any time and start it again: finished frames are kept.
echo.
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- final --engine cycles || goto bad
rem Anything drawn over the frames, such as a verse, goes here in place of this line.
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- video final || goto bad
start "" renders\final.mp4
goto end
:bad
echo Something went wrong. Copy the lines above into the chat.
:end
pause
