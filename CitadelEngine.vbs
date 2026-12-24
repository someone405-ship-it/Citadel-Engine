' Citadel Engine launcher — modeled after ZeroScript start.bat reliability
' Double-click after extracting the whole zip. Starts localhost UI in your browser.
Option Explicit
Dim sh, fso, root, py, cmd, i, port, url, http, ok, logDir, logFile, ts

Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
root = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = root
port = "17614"
url = "http://127.0.0.1:" & port

logDir = root & "\logs"
If Not fso.FolderExists(logDir) Then fso.CreateFolder logDir
logFile = logDir & "\start.log"
Call LogLine("===== CitadelEngine.vbs launched =====")

' Refuse ZIP-preview launches (same class of bug as ZeroScript start.bat)
If Not fso.FileExists(root & "\start_localhost.py") Then
  MsgBox "start_localhost.py not found next to CitadelEngine.vbs." & vbCrLf & vbCrLf &
    "If you opened this from inside the ZIP, extract the WHOLE archive first" & vbCrLf &
    "(right-click → Extract All), then run CitadelEngine.vbs from the folder.", 16, "Citadel Engine"
  Call LogLine("FATAL: start_localhost.py missing (ran from ZIP?)")
  WScript.Quit 1
End If
If Not fso.FileExists(root & "\app.py") Then
  MsgBox "app.py is missing. Extract the full Citadel Engine package.", 16, "Citadel Engine"
  Call LogLine("FATAL: app.py missing")
  WScript.Quit 1
End If
If Not fso.FolderExists(root & "\app_ui") Then
  MsgBox "app_ui folder is missing. Extract the full package.", 16, "Citadel Engine"
  Call LogLine("FATAL: app_ui missing")
  WScript.Quit 1
End If

' Find a real Python 3.9+ (prefer py -3, skip Store stubs when possible)
py = FindPython()
If py = "" Then
  MsgBox "Citadel Engine needs Python 3.11+ (3.9 minimum)." & vbCrLf & vbCrLf &
    "Install from https://www.python.org/downloads/" & vbCrLf &
    "IMPORTANT: tick 'Add python.exe to PATH', then run this again." & vbCrLf & vbCrLf &
    "Log: logs\start.log", 16, "Citadel Engine"
  Call LogLine("FATAL: no usable Python")
  WScript.Quit 1
End If
Call LogLine("Python: " & py)

' Ensure websockets (bridge dependency)
sh.Run "cmd /c " & py & " -c ""import websockets"" >nul 2>&1", 0, True
If sh.Run("cmd /c " & py & " -c ""import websockets"" >nul 2>&1", 0, True) <> 0 Then
  Call LogLine("Installing websockets…")
  sh.Run "cmd /c " & py & " -m pip install --user websockets", 0, True
End If

' Free port 17614 if a previous Citadel instance is stuck
Call FreePort(port)

' Start server hidden (browser UI mode)
cmd = "cmd /c cd /d """ & root & """ && " & py & " start_localhost.py"
Call LogLine("Launch: " & cmd)
sh.Run cmd, 0, False

' Wait for HTTP
ok = False
For i = 1 To 90
  WScript.Sleep 500
  On Error Resume Next
  Set http = CreateObject("MSXML2.ServerXMLHTTP.6.0")
  http.setTimeouts 1500, 1500, 1500, 1500
  http.Open "GET", url & "/", False
  http.Send
  If Err.Number = 0 Then
    If http.Status >= 200 And http.Status < 500 Then
      ok = True
      Exit For
    End If
  End If
  Err.Clear
  On Error Goto 0
Next

If Not ok Then
  MsgBox "Local server did not start on " & url & vbCrLf & vbCrLf &
    "Check logs\start.log and logs\app_error.log" & vbCrLf &
    "Make sure port " & port & " is free and Python can import required packages.", 16, "Citadel Engine"
  Call LogLine("FATAL: server not ready on " & url)
  WScript.Quit 1
End If

Call LogLine("OK — opening browser")
sh.Run url, 1, False
WScript.Quit 0

Function FindPython()
  Dim candidates, c, rc
  candidates = Array("py -3", "python", "python3")
  For Each c In candidates
    On Error Resume Next
    rc = sh.Run("cmd /c " & c & " -c ""import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)"" >nul 2>&1", 0, True)
    On Error Goto 0
    If rc = 0 Then
      FindPython = c
      Exit Function
    End If
  Next
  FindPython = ""
End Function

Sub FreePort(p)
  On Error Resume Next
  sh.Run "cmd /c for /f ""tokens=5"" %a in ('netstat -aon ^| findstr :" & p & " ^| findstr LISTENING') do taskkill /F /PID %a >nul 2>&1", 0, True
  WScript.Sleep 800
  On Error Goto 0
End Sub

Sub LogLine(msg)
  Dim ts, f
  On Error Resume Next
  ts = Now
  Set f = fso.OpenTextFile(logFile, 8, True)
  f.WriteLine ts & "  " & msg
  f.Close
  On Error Goto 0
End Sub
