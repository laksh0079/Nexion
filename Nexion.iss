
[Setup]
AppId={{B91C2D71-5A84-4E7B-9D13-82C4A6F12031}
AppName=Nexion
AppVersion=0.1.0
AppPublisher=Nexion
DefaultDirName={autopf}\Nexion
DefaultGroupName=Nexion
OutputDir=installer-output
OutputBaseFilename=Nexion-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"

[Files]
Source: "dist\NexionIDE\*"; DestDir: "{app}\IDE"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "dist\nexion\*"; DestDir: "{app}\CLI"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Nexion IDE"; Filename: "{app}\IDE\NexionIDE.exe"
Name: "{autodesktop}\Nexion IDE"; Filename: "{app}\IDE\NexionIDE.exe"; Tasks: desktopicon
