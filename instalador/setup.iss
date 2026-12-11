#define MyAppName "Fábrica de Regras"
#ifndef MyAppVersion
#define MyAppVersion "31.6.0"
#endif
#define MyAppExe "FabricaDeRegras.exe"
[Setup]
AppId={{F15C0EEA-CE43-4C83-A212-7BF5728E3110}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=Douglas Corrêa Cavasso
AppPublisherURL=https://github.com/douglascorreacavasso
DefaultDirName={localappdata}\Programs\FabricaDeRegras
DefaultGroupName=Fábrica de Regras
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\releases
OutputBaseFilename=FabricaDeRegras-Setup-x64
SetupIconFile=..\assets\icone.ico
UninstallDisplayIcon={app}\{#MyAppExe}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked
[Files]
Source: "..\dist\FabricaDeRegras\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\README.md"; DestDir: "{app}\documentacao"; Flags: ignoreversion
Source: "..\docs\BETA_TESTER.md"; DestDir: "{app}\documentacao"; Flags: ignoreversion
Source: "..\docs\USO.md"; DestDir: "{app}\documentacao"; Flags: ignoreversion
[Icons]
Name: "{group}\Fábrica de Regras"; Filename: "{app}\{#MyAppExe}"; WorkingDir: "{app}"; IconFilename: "{app}\{#MyAppExe}"; AppUserModelID: "DouglasCavasso.FabricaDeRegras.Desktop"
Name: "{group}\Desinstalar Fábrica de Regras"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Fábrica de Regras"; Filename: "{app}\{#MyAppExe}"; Tasks: desktopicon; WorkingDir: "{app}"; IconFilename: "{app}\{#MyAppExe}"; AppUserModelID: "DouglasCavasso.FabricaDeRegras.Desktop"
[Run]
Filename: "{app}\{#MyAppExe}"; Description: "{cm:LaunchProgram,Fábrica de Regras}"; Flags: nowait postinstall skipifsilent
