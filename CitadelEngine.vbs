' Citadel Engine — localhost launcher (no .exe / no WebView2 required for the UI window)
' Double-click this file. It starts the local Python bridge and opens your browser.
Option Explicit
Dim sh, fso, root, py, cmd, i, port, url, http, ok
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
root = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = root
port = "17614"
url = "http://127.0.0.1:" & port

' Prefer py launcher, then python
py = ""
On Error Resume Next
sh.Run "cmd /c where py >nul 2>&1", 0, True
If Err.Number = 0 And sh.Run("cmd /c where py >nul 2>&1", 0, True) = 0 Then py = "py -3"
Err.Clear
If py = "" Then
  If sh.Run("cmd /c where python >nul 2>&1", 0, True) = 0 Then py = "python"
End If
On Error Goto 0

If py = "" Then
  MsgBox "Citadel Engine needs Python 3.11+ on PATH." & vbCrLf & vbCrLf & "Install Python, check 'Add to PATH', then try again.", 16, "Citadel Engine"
  WScript.Quit 1
End If

' Start local server in background (hidden) with --no-window so UI is browser-only
cmd = "cmd /c " & py & " start_localhost.py"
sh.Run cmd, 0, False

' Wait for local HTTP to answer
ok = False
For i = 1 To 60
  WScript.Sleep 500
  On Error Resume Next
  Set http = CreateObject("MSXML2.ServerXMLHTTP.6.0")
  http.setTimeouts 1000, 1000, 1000, 1000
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
  MsgBox "Local server did not start on " & url & vbCrLf & vbCrLf & "Check logs\app_error.log and that port 17614 is free.", 16, "Citadel Engine"
  WScript.Quit 1
End If

sh.Run url, 1, False
