#ifndef AppVersion
#define AppVersion "1.3.1"
#endif
[Setup]
AppId=FischPullApp
AppName=Fisch Pull
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\FischPull
DefaultGroupName=Fisch Pull
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=FischPull-Setup-{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
[Files]
Source: "dist\FischPull.exe"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Fisch Pull"; Filename: "{app}\FischPull.exe"
Name: "{autodesktop}\Fisch Pull"; Filename: "{app}\FischPull.exe"
[Run]
Filename: "{app}\FischPull.exe"; Description: "Open Fisch Pull"; Flags: nowait postinstall skipifsilent
