' ST VHS — GUI sin ventana de consola
Option Explicit
Dim sh, fso, dir, pyw, py, target

Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = dir

pyw = ResolvePython("pythonw.exe")
py = ResolvePython("python.exe")

If pyw <> "" Then
  target = """" & pyw & """ """ & dir & "\vhs_converter.py"""
  sh.Run target, 0, False
ElseIf py <> "" Then
  ' python.exe con ventana oculta (0 = hide)
  target = """" & py & """ """ & dir & "\vhs_converter.py"""
  sh.Run target, 0, False
Else
  MsgBox "No se encontro Python." & vbCrLf & vbCrLf & _
         "Instala Python y marca 'Add to PATH', luego:" & vbCrLf & _
         "pip install -r requirements.txt", vbCritical, "ST VHS"
End If

Function ResolvePython(exeName)
  Dim outFile, execCmd, line, result
  result = ""
  outFile = dir & "\._python_which.txt"
  execCmd = "cmd /c where " & exeName & " > """ & outFile & """ 2>nul"
  sh.Run execCmd, 0, True
  If fso.FileExists(outFile) Then
    If fso.GetFile(outFile).Size > 0 Then
      line = Trim(fso.OpenTextFile(outFile, 1).ReadLine)
      If fso.FileExists(line) Then result = line
    End If
    On Error Resume Next
    fso.DeleteFile outFile, True
    On Error GoTo 0
  End If
  ResolvePython = result
End Function
