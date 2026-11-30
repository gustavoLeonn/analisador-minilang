@echo off
setlocal
cd /d "%~dp0"
if not exist out mkdir out
del /q out\*.class 2>nul
javac --release 17 -encoding UTF-8 -d out src\mini\compiler\MiniCompiler.java
if errorlevel 1 exit /b 1
java -cp out mini.compiler.MiniCompiler %*
endlocal
