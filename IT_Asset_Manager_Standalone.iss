[Setup]
AppName=IT Asset Manager
AppVersion=1.0.0
AppPublisher=Your Organization
AppPublisherURL=https://yourorganization.com
AppSupportURL=https://yourorganization.com/support
AppUpdatesURL=https://yourorganization.com
DefaultDirName={pf}\IT Asset Manager
DefaultGroupName=IT Asset Manager
OutputDir=.\setup_output
OutputBaseFilename=IT_Asset_Manager_Standalone_1.0.0
Compression=lzma2
SolidCompression=yes
SetupIconFile=icon.ico
UninstallIconFile=icon.ico
LicenseFile=LICENSE.txt
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64
ArchitecturesAllowed=x64
MinVersion=10.0

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
english.InstallingDependencies=Installing application dependencies...
english.CreatingDatabaseDir=Setting up database directory...

[Files]
; Standalone Python distribution (Optional - if including Python)
; Source: "python-3.13-embedded\*"; DestDir: "{app}\python"; Flags: ignoreversion recursesubdirs createallsubdirs

; Main application files
Source: "dist\IT_Asset_Manager.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "app.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

; Documentation
Source: "DEPLOYMENT.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion

; Create directories
Source: "barcodes\.gitkeep"; DestDir: "{app}\barcodes"; Flags: createallsubdirs recursesubdirs

[Dirs]
Name: "{app}\barcodes"; Permissions: everyone-full
Name: "{app}\logs"; Permissions: everyone-full

[Icons]
; Start Menu
Name: "{group}\IT Asset Manager"; Filename: "{app}\IT_Asset_Manager.exe"; WorkingDir: "{app}"; IconFilename: "{app}\IT_Asset_Manager.exe"
Name: "{group}\Documentation"; Filename: "{app}\README.md"; WorkingDir: "{app}"
Name: "{group}\{cm:UninstallProgram,IT Asset Manager}"; Filename: "{uninstallexe}"

; Desktop
Name: "{commondesktop}\IT Asset Manager"; Filename: "{app}\IT_Asset_Manager.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a &Desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked
Name: "quicklaunch"; Description: "Create a &Quick Launch shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked; OnlyBelowVersion: 10.1

[Run]
Filename: "{app}\IT_Asset_Manager.exe"; Description: "Launch IT Asset Manager"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{app}\*.pyc"

[Code]
{ Simplified Code Section - no custom procedures needed }

