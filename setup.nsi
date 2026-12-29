Unicode true
!include "MUI2.nsh"
!define NAME "Влад Диор Армани"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\VladDiorArmani"

Name "${NAME}"
OutFile "..\VladDiorArmani-Setup.exe"
; ставится в профиль пользователя: права администратора не нужны
InstallDir "$LOCALAPPDATA\Programs\VladDiorArmani"
RequestExecutionLevel user
SetCompressor /SOLID lzma

!define MUI_ICON "stage\files\vlad.ico"
!define MUI_UNICON "stage\files\vlad.ico"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Запустить игру"
!define MUI_FINISHPAGE_RUN_FUNCTION Launch
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Russian"

Function Launch
  SetOutPath "$INSTDIR"
  Exec '"$INSTDIR\VladDiorArmani.exe"'
FunctionEnd

Section "Игра"
  SetOutPath "$INSTDIR"
  ; убираем файлы прежней раскладки, если игра уже стояла в этой папке
  IfFileExists "$INSTDIR\app\main.py" 0 fresh
  IfFileExists "$INSTDIR\vlad.ico" 0 fresh
    RMDir /r "$INSTDIR\app"
    RMDir /r "$INSTDIR\Lib"
    RMDir /r "$INSTDIR\DLLs"
    Delete "$INSTDIR\*.dll"
    Delete "$INSTDIR\python.exe"
    Delete "$INSTDIR\pythonw.exe"
    Delete "$INSTDIR\LICENSE_PYTHON.txt"
    Delete "$INSTDIR\vlad.ico"
  fresh:
  File /r "stage\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  ClearErrors
  CreateShortcut "$DESKTOP\${NAME}.lnk" "$INSTDIR\VladDiorArmani.exe"
  CreateDirectory "$SMPROGRAMS\${NAME}"
  CreateShortcut "$SMPROGRAMS\${NAME}\${NAME}.lnk" "$INSTDIR\VladDiorArmani.exe"
  CreateShortcut "$SMPROGRAMS\${NAME}\Удалить игру.lnk" "$INSTDIR\Uninstall.exe"
  IfErrors 0 +2
    MessageBox MB_ICONEXCLAMATION "Windows не дала создать ярлык. Запускайте игру файлом:$\n$INSTDIR\VladDiorArmani.exe" /SD IDOK
  WriteRegStr HKCU "${KEY}" "DisplayName" "${NAME}"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\VladDiorArmani.exe"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "1.9"
SectionEnd

Section "Uninstall"
  Delete "$DESKTOP\${NAME}.lnk"
  RMDir /r "$SMPROGRAMS\${NAME}"
  ; удаляем только то, что сами установили (если выбрана чужая папка, её не трогаем)
  RMDir /r "$INSTDIR\files"
  Delete "$INSTDIR\VladDiorArmani.exe"
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\Lib"
  RMDir /r "$INSTDIR\DLLs"
  Delete "$INSTDIR\*.dll"
  Delete "$INSTDIR\python.exe"
  Delete "$INSTDIR\pythonw.exe"
  Delete "$INSTDIR\LICENSE_PYTHON.txt"
  Delete "$INSTDIR\vlad.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${KEY}"
SectionEnd
