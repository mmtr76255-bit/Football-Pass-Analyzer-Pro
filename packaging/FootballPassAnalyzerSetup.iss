#define AppName "Football Pass Analyzer Pro"
#define AppVersion "26.9"
#define AppPublisher "Coach Evolution"
#define AppExeName "FootballPassAnalyzerPro.exe"

[Setup]
AppId={{B6A6A3E2-26A9-4C7C-9F22-26A9269A0001}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\Football Pass Analyzer Pro
DefaultGroupName={#AppName}
OutputDir=..\dist\installer
OutputBaseFilename=FootballPassAnalyzerPro_Setup_x64_v26.9
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#AppExeName}

[Files]
Source: "..\dist\FootballPassAnalyzerPro\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExeName}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"

[Run]
Filename: "{app}\{#AppExeName}"; Description: "اجرای {#AppName}"; Flags: postinstall nowait skipifsilent
