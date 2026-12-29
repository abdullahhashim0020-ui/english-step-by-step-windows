; Installs for the current Windows user. No administrator password is needed.
Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
!include "WinVer.nsh"
Name "${APPNAME}"
OutFile "${OUT}"
InstallDir "$LOCALAPPDATA\Programs\EnglishStepByStep"
InstallDirRegKey HKCU "Software\EnglishStepByStep" "InstallDir"
RequestExecutionLevel user
SetCompressor /SOLID lzma
BrandingText "${APPNAME} ${VERSION}"
!define MUI_ICON "${ICO}"
!define MUI_UNICON "${ICO}"
!define MUI_FINISHPAGE_RUN "$INSTDIR\EnglishStepByStep.exe"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Arabic"
!insertmacro MUI_LANGUAGE "English"
VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=1033 "ProductName" "${APPNAME}"
VIAddVersionKey /LANG=1033 "FileDescription" "${APPNAME} Setup"
VIAddVersionKey /LANG=1033 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=1033 "LegalCopyright" "${APPNAME}"
LangString NEED64 1025 "يحتاج البرنامج إلى ويندوز 10 أو 11 بنظام 64 بت."
LangString NEED64 1033 "This app needs 64-bit Windows 10 or 11."
LangString KEEP 1025 "هل تريد الاحتفاظ بتقدمك وكلماتك على هذا الكمبيوتر؟$\r$\n$\r$\nنعم: يبقى تقدمك إذا ثبّت البرنامج مرة أخرى.$\r$\nلا: يُحذف نهائيًا."
LangString KEEP 1033 "Keep your progress and saved words on this computer?$\r$\n$\r$\nYes: your progress is there if you install again.$\r$\nNo: it is deleted for good."

Function .onInit
  ${IfNot} ${RunningX64}
  ${OrIfNot} ${AtLeastWin10}
    MessageBox MB_ICONSTOP "$(NEED64)" /SD IDOK
    Abort
  ${EndIf}
FunctionEnd

Section
  SetOutPath "$INSTDIR"
  ; An update replaces the program only. Progress lives in another folder and is never touched here.
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\runtime"
  File /r "${SRC}\*.*"
  CreateShortCut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\EnglishStepByStep.exe" "" "$INSTDIR\app\app.ico"
  CreateShortCut "$SMPROGRAMS\${APPNAME}.lnk" "$INSTDIR\EnglishStepByStep.exe" "" "$INSTDIR\app\app.ico"
  WriteRegStr HKCU "Software\EnglishStepByStep" "InstallDir" "$INSTDIR"
  !define UNKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\EnglishStepByStep"
  WriteRegStr HKCU "${UNKEY}" "DisplayName" "${APPNAME}"
  WriteRegStr HKCU "${UNKEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNKEY}" "DisplayIcon" "$INSTDIR\app\app.ico"
  WriteRegStr HKCU "${UNKEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegDWORD HKCU "${UNKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNKEY}" "NoRepair" 1
  WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\runtime"
  RMDir /r "$INSTDIR\licences"
  Delete "$INSTDIR\EnglishStepByStep.exe"
  Delete "$INSTDIR\*.txt"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\${APPNAME}.lnk"
  Delete "$SMPROGRAMS\${APPNAME}.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\EnglishStepByStep"
  DeleteRegKey HKCU "Software\EnglishStepByStep"
  MessageBox MB_YESNO|MB_ICONQUESTION "$(KEEP)" /SD IDYES IDYES +2
    RMDir /r "$LOCALAPPDATA\EnglishStepByStep"
SectionEnd
