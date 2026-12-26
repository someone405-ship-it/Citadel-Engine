' Citadel Engine - Run Release Workflow
' Starts the "Build Windows Release" GitHub Actions workflow with the GitHub CLI (gh).
' Double-click this file. It asks which branch or tag to build, then starts the workflow.
Option Explicit

Const REPO = "someone405-ship-it/Citadel-Engine"
Const WORKFLOW = "build-windows.yml"
Const APP_TITLE = "Citadel Engine - Release Workflow"

Dim sh, fso, ref, cmd, rc, logPath, i, ch

Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

ref = Trim(InputBox("Branch or tag to build and release:" & vbCrLf & vbCrLf & "Use main for the current release (VERSION file).", APP_TITLE, "main"))
If ref = "" Then WScript.Quit 0

' Only plain branch and tag names are allowed (letters, digits, dot, underscore, slash, dash).
For i = 1 To Len(ref)
  ch = Mid(ref, i, 1)
  If InStr("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._/-", ch) = 0 Then
    MsgBox "The branch or tag name contains characters that are not allowed: " & ch, vbCritical, APP_TITLE
    WScript.Quit 1
  End If
Next

If sh.Run("cmd /c gh --version >nul 2>&1", 0, True) <> 0 Then
  MsgBox "GitHub CLI (gh) was not found." & vbCrLf & vbCrLf & _
         "Install it from https://cli.github.com, then run: gh auth login", vbCritical, APP_TITLE
  WScript.Quit 1
End If

logPath = fso.BuildPath(sh.ExpandEnvironmentStrings("%TEMP%"), "citadel-release-workflow.log")
cmd = "cmd /c gh workflow run " & WORKFLOW & " --repo " & REPO & " --ref " & ref & " > """ & logPath & """ 2>&1"
rc = sh.Run(cmd, 0, True)

If rc = 0 Then
  MsgBox "Release workflow started for: " & ref & vbCrLf & vbCrLf & _
         "Watch it at: https://github.com/" & REPO & "/actions", vbInformation, APP_TITLE
Else
  MsgBox "The workflow did not start (exit code " & rc & ")." & vbCrLf & _
         "Details: " & logPath, vbCritical, APP_TITLE
End If
WScript.Quit rc
