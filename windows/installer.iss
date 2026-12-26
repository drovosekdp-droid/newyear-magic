[Setup]
AppId={{8E9A4B21-7C3D-4F12-9A8B-5D6E1F2A3B4C}
AppName=NewYear Magic
AppVersion=2.8
AppPublisher=Sasha (drovosekdp-droid)
DefaultDirName={autopf}\NewYear Magic
DefaultGroupName=NewYear Magic
AllowNoIcons=yes
OutputDir=dist
OutputBaseFilename=NewYearMagic_v2.8_Windows_Setup
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=force

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "ukrainian"; MessagesFile: "compiler:Languages\Ukrainian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "autostart"; Description: "Запускать вместе с Windows / Start with Windows"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\NewYearMagic.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Новогодняя магия"; Filename: "{app}\NewYearMagic.exe"
Name: "{group}\Удалить Новогоднюю магию"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Новогодняя магия"; Filename: "{app}\NewYearMagic.exe"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "NewYearMagic"; ValueData: """{app}\NewYearMagic.exe"""; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{app}\NewYearMagic.exe"; Description: "{cm:LaunchProgram,NewYear Magic}"; Flags: nowait postinstall skipifsilent
