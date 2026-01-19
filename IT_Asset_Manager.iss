[Setup]
AppName=IT Asset Manager
AppVersion=1.0.0
AppPublisher=Your Organization
AppPublisherURL=https://yourorganization.com
AppSupportURL=https://yourorganization.com/support
DefaultDirName=C:\Program Files\IT Asset Manager
DefaultGroupName=IT Asset Manager
OutputDir=.\setup_output
OutputBaseFilename=IT_Asset_Manager_Setup_1.0.0
Compression=lzma
SolidCompression=yes
SetupIconFile=icon.ico
LicenseFile=LICENSE.txt
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
ArchitecturesAllowed=x64 x86

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
; Main executable (PyInstaller output)
Source: "dist\IT_Asset_Manager.exe"; DestDir: "{app}"; Flags: ignoreversion

; Application files
Source: "app.py"; DestDir: "{app}"; Flags: ignoreversion
Source: "requirements.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion

; Create barcodes directory
Source: "barcodes\.gitkeep"; DestDir: "{app}\barcodes"; Flags: ignoreversion createallsubdirs recursesubdirs

; License file (optional)
Source: "LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Start Menu shortcuts
Name: "{group}\IT Asset Manager"; Filename: "{app}\IT_Asset_Manager.exe"; WorkingDir: "{app}"; IconFilename: "{app}\IT_Asset_Manager.exe"; Comment: "IT Asset Management System"
Name: "{group}\{cm:UninstallProgram,IT Asset Manager}"; Filename: "{uninstallexe}"

; Desktop shortcut
Name: "{commondesktop}\IT Asset Manager"; Filename: "{app}\IT_Asset_Manager.exe"; WorkingDir: "{app}"; IconFilename: "{app}\IT_Asset_Manager.exe"; Comment: "IT Asset Management System"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Run]
Filename: "{app}\IT_Asset_Manager.exe"; Description: "{cm:LaunchProgram,IT Asset Manager}"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    { Create database directory if it doesn't exist }
    if not DirExists(ExpandConstant('{app}\barcodes')) then
      CreateDir(ExpandConstant('{app}\barcodes'));
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usUninstall then
  begin
    { Optional: Ask user if they want to delete their data }
    if MsgBox('Do you want to delete your asset database and barcode files?'#13#13'Click Yes to delete all data, No to keep it.', mbConfirmation, MB_YESNO) = IDYES then
    begin
      DeleteFile(ExpandConstant('{app}\assets.db'));
      DelTree(ExpandConstant('{app}\barcodes'), True, True, True);
    end;
  end;
end;
