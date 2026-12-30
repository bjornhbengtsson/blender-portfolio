@echo off
setlocal
cd /d "%~dp0"
title Paths of Righteousness: final render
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
rem The colour grade and the verse go on here, over the frames, so both can change without a new render. The verse fades in at 27.8 s.
ffmpeg -y -v error -framerate 30 -i renders\final\%%05d.png -framerate 30 -loop 1 -t 32 -i assets\verse.png -i assets\sound.m4a -filter_complex "[0:v]format=gbrp,lut3d=file=assets/grade.cube:interp=tetrahedral[g];[1:v]format=rgba,fade=t=in:st=27.8:d=1.6:alpha=1[v];[g][v]overlay=shortest=1:format=gbrp,format=yuv420p[out]" -map "[out]" -map 2:a -c:a copy -c:v libx264 -crf 15 -preset slow -movflags +faststart renders\final.mp4 || goto bad
start "" renders\final.mp4
goto end
:bad
echo Something went wrong. Copy the lines above into the chat.
:end
pause
