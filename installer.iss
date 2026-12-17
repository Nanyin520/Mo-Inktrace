#define MyAppName "墨隐 Mo-Inktrace"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "By Nanyin"
#define MyAppExeName "Mo-Inktrace.exe"

[Setup]
AppId={{8B0B8B6D-4B7E-4E3B-9C2F-1D6A5C3E7A10}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion} By Nanyin
AppPublisher={#MyAppPublisher}
AppCopyright=Copyright (c) 2026 By Nanyin
AppSupportURL=https://github.com/Nanyin520
AppUpdatesURL=https://github.com/Nanyin520
VersionInfoCompany=By Nanyin
VersionInfoDescription=Mo-Inktrace - Invisible Watermark & Traceability Tool
VersionInfoProductName=Mo-Inktrace
VersionInfoProductVersion={#MyAppVersion}
VersionInfoVersion={#MyAppVersion}
DefaultDirName={autopf}\Mo-Inktrace
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=Mo-Inktrace-Setup-{#MyAppVersion}
SetupIconFile=assets\icon.ico
WizardImageFile=installer\wizard.bmp
WizardSmallImageFile=installer\wizard_small.bmp
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
LicenseFile=LICENSE
; Chinese first (default for Chinese Windows), English as fallback choice
[Languages]
Name: "chinesesimplified"; MessagesFile: "installer\ChineseSimplified.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\Mo-Inktrace\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[Code]
procedure InitializeWizard;
begin
  WizardForm.WelcomeLabel2.Caption := WizardForm.WelcomeLabel2.Caption + #13#10#13#10 + 'By Nanyin  ·  GitHub: https://github.com/Nanyin520';
  WizardForm.FinishedLabel.Caption := WizardForm.FinishedLabel.Caption + #13#10#13#10 + 'By Nanyin  ·  GitHub: https://github.com/Nanyin520';
end;