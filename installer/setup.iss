; PDC Remote Support Installer (Inno Setup)
; Motor propio de escritorio remoto - v2.0.0-dev
; Ejecuta el EXE compilado directamente, no requiere Python ni .venv

#define MyAppName "PDC Remote Support"
#define MyAppVersion "2.0.0-dev"
#define MyAppPublisher "PDC Solutions - ING. Harry Vásquez"
#define MyAppURL "https://github.com/jvasquezraza-maker/PDC-Remote-Support"
#define MyAppExeName "PDC Remote Support.exe"

[Setup]
AppId={{{A1B2C3D4-E5F6-7890-ABCD-1234567890AB}}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=
OutputDir=installer
OutputBaseFilename=PDC_Remote_Support_Setup_2_0_0
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
SetupIconFile=assets\pdc_logo.ico
UninstallIconFile=assets\pdc_logo.ico

[Languages]
Name: "spanish"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "autostart"; Description: "Iniciar automáticamente con Windows"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Cliente principal (EXE compilado, independiente de Python)
Source: "dist\PDC Remote Support.exe"; DestDir: "{app}"; Flags: ignoreversion
; Portable (EXE compilado, independiente de Python)
Source: "dist\PDC_Remote_Support_Portable.exe"; DestDir: "{app}"; Flags: ignoreversion
; Servidor (EXE compilado, independiente de Python)
Source: "dist\PDC Remote Support Server.exe"; DestDir: "{app}"; Flags: ignoreversion
; Recursos gráficos
Source: "assets\pdc_logo.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\pdc_logo.png"; DestDir: "{app}"; Flags: ignoreversion
Source: "pdc_remote_support\ui\assets\*"; DestDir: "{app}\pdc_remote_support\ui\assets"; Flags: ignoreversion recursesubdirs createsubdirs
; Documentación
Source: "README.md"; DestDir: "{app}"; Flags: ignoresversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoresversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, "&", "&&")}}"; Flags: nowait postinstall skipifsilent

[Code]
function CurStepChanged(CurStep: TSetupStep): Boolean;
begin
  Result := True;
end;

procedure CurInstallSuccess(const SerialNumber: String);
var
  S: String;
begin
  if IsTaskSelected("autostart") then
  begin
    S := ExpandConstant("{app}") + "\{#MyAppExeName}";
    RegWriteStringValue(HKCU, "Software\Microsoft\Windows\CurrentVersion\Run", "PDCRemoteSupport", S);
  end;
end;
