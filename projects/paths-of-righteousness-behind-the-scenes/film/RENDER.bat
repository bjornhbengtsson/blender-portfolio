@echo off
setlocal
cd /d "%~dp0"
title Paths of Righteousness, Behind the Scenes: final render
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
rem The first 144 frames are the painting alone (assets\opening.mp4), so the render starts at frame 144.
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- part final 144 1656 || goto bad
rem Colour, the painting opening into the world, the words and the sound go on here, so they can change without a new render. All are made by: python scene\words.py assets
ffmpeg -y -v error -i assets\opening.mp4 -framerate 24 -start_number 144 -i renders\final\%%05d.png -framerate 24 -loop 1 -t 63 -i assets\canvas.png -framerate 24 -loop 1 -t 63 -i assets\words-1.png -framerate 24 -loop 1 -t 63 -i assets\words-2.png -i assets\sound.m4a -filter_complex "[1:v]format=gbrp,lut3d=file=assets/grade.cube:interp=tetrahedral,fade=t=in:st=0:d=1.4:color=0x090807[g];[2:v]format=rgba,fade=t=out:st=0.3:d=1.7:alpha=1[c];[3:v]format=rgba,fade=t=in:st=50.1:d=0.8:alpha=1,fade=t=out:st=53.5:d=0.6:alpha=1[a];[4:v]format=rgba,fade=t=in:st=54.4:d=0.8:alpha=1[b];[g][c]overlay=format=gbrp:shortest=1[x];[x][a]overlay=format=gbrp:shortest=1[y];[y][b]overlay=format=gbrp:shortest=1,format=yuv420p,setsar=1[film];[0:v]format=yuv420p,setsar=1[o];[o][film]concat=n=2:v=1:a=0[out]" -map "[out]" -map 5:a -c:a copy -c:v libx264 -crf 15 -preset slow -movflags +faststart renders\final.mp4 || goto bad
start "" renders\final.mp4
goto end
:bad
echo Something went wrong. Copy the lines above into the chat.
:end
pause
