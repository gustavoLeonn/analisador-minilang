@echo off
setlocal
cd /d "%~dp0.."
call run.bat exemplos\valido.min > testes\saida_valido.txt
if errorlevel 1 goto failed
findstr /C:"RESULTADO FINAL: ACEITO" testes\saida_valido.txt >nul || goto failed
call run.bat exemplos\escopo.min > testes\saida_escopo.txt
if errorlevel 1 goto failed
findstr /C:"RESULTADO FINAL: ACEITO" testes\saida_escopo.txt >nul || goto failed
call run.bat exemplos\erro_semantico.min > testes\saida_semantico.txt
findstr /C:"RESULTADO FINAL: REJEITADO" testes\saida_semantico.txt >nul || goto failed
findstr /C:"ERRO SEMANTICO" testes\saida_semantico.txt >nul || goto failed
call run.bat exemplos\erro_sintatico.min > testes\saida_sintatico.txt
findstr /C:"ERRO SINTATICO" testes\saida_sintatico.txt >nul || goto failed
call run.bat exemplos\erro_lexico.min > testes\saida_lexico.txt
findstr /C:"ERRO LEXICO" testes\saida_lexico.txt >nul || goto failed
call run.bat exemplos\erro_escopo.min > testes\saida_escopo_invalido.txt
findstr /C:"nao declarada" testes\saida_escopo_invalido.txt >nul || goto failed
echo 6 grupos de testes executados. Todos passaram.
goto end
:failed
echo Falha em um dos grupos de testes.
exit /b 1
:end
endlocal
