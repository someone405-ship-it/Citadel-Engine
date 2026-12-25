' Citadel Engine.vbs — open the desktop app with no console window.
' Same launch contract as ZeroScript.vbs: pythonw, window style 0 (no console).
Option Explicit

Dim fso, sh, appDir, appPy, pyw, envLocal, envProg, envProg86

Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")

appDir = fso.GetParentFolderName(WScript.ScriptFullName)
appPy = fso.BuildPath(appDir, "launch_desktop.py")

If Not fso.FileExists(appPy) Or Not fso.FileExists(fso.BuildPath(appDir, "app.py")) Then
  MsgBox "The Citadel Engine app files were not found next to CitadelEngine.vbs." & vbCrLf & vbCrLf & _
         "If you opened this from inside a ZIP file, extract the whole folder first.", _
         vbCritical, "Citadel Engine"
  WScript.Quit 1
End If

Function FindPythonWInRoot(rootPath)
  FindPythonWInRoot = ""
  If rootPath = "" Or Not fso.FolderExists(rootPath) Then Exit Function
  Dim rootFolder, subFolder, candidate
  Set rootFolder = fso.GetFolder(rootPath)
  For Each subFolder In rootFolder.SubFolders
    If Left(LCase(subFolder.Name), 7) = "python3" Then
      candidate = fso.BuildPath(subFolder.Path, "pythonw.exe")
      If fso.FileExists(candidate) Then
        FindPythonWInRoot = candidate
        Exit Function
      End If
    End If
  Next
End Function

Function CanRun(cmd)
  On Error Resume Next
  Dim rc
  rc = sh.Run(cmd, 0, True)
  CanRun = (Err.Number = 0 And rc = 0)
  Err.Clear
  On Error GoTo 0
End Function

Function LaunchPyw(pywPath)
  sh.CurrentDirectory = appDir
  sh.Run """" & pywPath & """ """ & appPy & """", 0, False
  LaunchPyw = True
End Function

pyw = ""
envLocal = sh.ExpandEnvironmentStrings("%LOCALAPPDATA%") & "\Programs\Python"
envProg = sh.ExpandEnvironmentStrings("%ProgramFiles%")
envProg86 = sh.ExpandEnvironmentStrings("%ProgramFiles(x86)%")

pyw = FindPythonWInRoot(envLocal)
If pyw = "" Then pyw = FindPythonWInRoot(envProg)
If pyw = "" Then pyw = FindPythonWInRoot(envProg86)

' Prefer a real pythonw path. Nothing has to be installed first: the bridge
' ships its own websockets copy and the desktop window needs neither
' pywebview nor the Microsoft Edge WebView2 Runtime.
If pyw <> "" Then
  Dim pyExe
  pyExe = fso.BuildPath(fso.GetParentFolderName(pyw), "python.exe")
  If fso.FileExists(pyExe) Then
    If CanRun("""" & pyExe & """ -c ""import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)""") Then
      LaunchPyw pyw
      WScript.Quit 0
    End If
  End If
End If

If CanRun("py -3 -c ""import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)""") Then
  sh.CurrentDirectory = appDir
  sh.Run "pyw -3 """ & appPy & """", 0, False
  WScript.Quit 0
End If

If CanRun("python -c ""import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)""") Then
  sh.CurrentDirectory = appDir
  sh.Run "pythonw """ & appPy & """", 0, False
  WScript.Quit 0
End If

' Visible fallback installs deps and launches launch_desktop.py
If fso.FileExists(fso.BuildPath(appDir, "start_app.bat")) Then
  sh.CurrentDirectory = appDir
  sh.Run """" & fso.BuildPath(appDir, "start_app.bat") & """", 1, False
  WScript.Quit 0
End If

MsgBox "Python 3.9+ was not found. Install from python.org and tick Add to PATH, then run CitadelEngine.vbs again.", vbCritical, "Citadel Engine"
WScript.Quit 1
