@echo off
rem Build dist\android-bloatware-remover.exe
python -m pip install -r requirements-build.txt || exit /b 1
python scripts\build_exe.py || exit /b 1
