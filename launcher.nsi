; VladDiorArmani.exe: маленький запускатель, открывает игру без консоли
Unicode true
Name "Влад Диор Армани"
OutFile "stage\VladDiorArmani.exe"
Icon "stage\files\vlad.ico"
RequestExecutionLevel user
SilentInstall silent

Section
  IfFileExists "$EXEDIR\files\pythonw.exe" +3
    MessageBox MB_ICONSTOP "Рядом нет папки files.$\nРаспакуйте архив целиком и запустите VladDiorArmani.exe из распакованной папки."
    Quit
  SetOutPath "$EXEDIR\files\app"
  Exec '"$EXEDIR\files\pythonw.exe" -I -B "$EXEDIR\files\app\main.py"'
SectionEnd
