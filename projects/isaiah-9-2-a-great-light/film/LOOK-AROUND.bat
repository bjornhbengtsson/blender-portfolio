@echo off
rem Opens the film in Blender to look around in. Use the Film tab in the sidebar (N) to move through time.
cd /d "%~dp0"
set "BLENDER_USER_RESOURCES=D:\Blender\user"
if not defined BLENDER set "BLENDER=D:\Blender\blender-5.3.1-windows-x64\blender.exe"
start "" "%BLENDER%" -P scene\open.py
