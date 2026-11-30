@echo off
setlocal
cd /d "%~dp0"
set JFLEX=tools\jflex-full-1.9.1.jar
set CUP=tools\java-cup-11b-20160615-1.jar
set CUP_RUNTIME=tools\java-cup-runtime-11b-20160615-1.jar
if not exist "%JFLEX%" goto missing
if not exist "%CUP%" goto missing
if not exist "%CUP_RUNTIME%" goto missing
if not exist out mkdir out
java -jar "%JFLEX%" -d src\mini\compiler spec\MiniLang.flex
if errorlevel 1 exit /b 1
java -cp "%CUP%;%CUP_RUNTIME%" java_cup.Main -parser parser -symbols sym -destdir src\mini\compiler spec\MiniLang.cup
if errorlevel 1 exit /b 1
del /q out\*.class 2>nul
javac --release 17 -encoding UTF-8 -cp "%CUP_RUNTIME%" -d out src\mini\compiler\MiniCompiler.java src\mini\compiler\GeneratedEntry.java src\mini\compiler\LexerCup.java src\mini\compiler\parser.java src\mini\compiler\sym.java
if errorlevel 1 exit /b 1
java -cp "out;%CUP_RUNTIME%" mini.compiler.GeneratedEntry exemplos\valido.min
goto end
:missing
echo Dependencia ausente. Consulte tools\DEPENDENCIAS.txt e coloque os tres JARs nessa pasta.
exit /b 1
:end
endlocal
