; The small program people double-click. It only starts the bundled runtime.
Unicode true
!include "FileFunc.nsh"
Name "${APPNAME}"
OutFile "${OUT}"
Icon "${ICO}"
RequestExecutionLevel user
SilentInstall silent
AutoCloseWindow true
VIProductVersion "${VERSION}.0"
VIAddVersionKey "ProductName" "${APPNAME}"
VIAddVersionKey "FileDescription" "${APPNAME}"
VIAddVersionKey "FileVersion" "${VERSION}"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "LegalCopyright" "${APPNAME}"
Section
  SetOutPath "$EXEDIR\app"
  IfFileExists "$EXEDIR\runtime\pythonw.exe" +3
    MessageBox MB_ICONSTOP "Some program files are missing. Please unzip the whole folder first, or install the app again."
    Quit
  Exec '"$EXEDIR\runtime\pythonw.exe" -I "$EXEDIR\app\start.py"'
SectionEnd
