@echo off
setlocal
cd /d "%~dp0"
rem This PC: Blender and ffmpeg are unpacked on D, and Blender keeps its settings there too.
if exist "D:\Blender\blender-5.3.1-windows-x64\blender.exe" if not defined BLENDER set "BLENDER=D:\Blender\blender-5.3.1-windows-x64\blender.exe"
if exist "D:\Blender\user" set "BLENDER_USER_RESOURCES=D:\Blender\user"
if exist "D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe" set "PATH=D:\ffmpeg\ffmpeg-9.1-essentials_build\bin;%PATH%"
rem Finds the newest Blender 5 installed in the usual places. To use another, set BLENDER before running this.
if not defined BLENDER for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender 5*") do set "BLENDER=%%~D\blender.exe"
if not defined BLENDER if exist "%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe" set "BLENDER=%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe"
if not defined BLENDER (
  echo Blender 5 was not found. Type its full path, ending in blender.exe:
  set /p BLENDER=
)
echo Using "%BLENDER%"
echo.
echo   1  Rough film, to judge the camera and timing
echo   2  Three final-quality stills, to check the look and see how long a frame takes
echo   3  The final film. You can close this window and start it again: finished frames are kept
echo.
choice /c 123 /m "Which one"
if errorlevel 3 goto final
if errorlevel 2 goto test
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- motion --engine cycles || goto bad
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- video motion && start "" renders\motion.mp4
goto end
:test
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- final --test || goto bad
start "" renders\final-test
goto end
:final
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- final || goto bad
"%BLENDER%" -b --python-exit-code 1 -P scene\film.py -- video final && start "" renders\final.mp4
goto end
:bad
echo Something went wrong. Copy the lines above into the chat.
:end
pause
