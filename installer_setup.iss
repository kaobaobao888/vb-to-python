; Inno Setup 脚本：将「VB转Python转换器.exe」打成带安装向导的安装包
; 使用前：先运行 build_exe.bat 生成 dist\VB转Python转换器.exe
; 在 Windows 上安装 Inno Setup 后，用其打开本文件并编译即可得到安装程序

#define MyAppName "VB转Python转换器"
#define MyAppExeName "VB转Python转换器.exe"
#define MyAppVersion "1.0.0"

[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-VB2PY000000}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\VB2Python
DefaultGroupName={#MyAppName}
OutputDir=installer_output
OutputBaseFilename=VB转Python转换器_安装包
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加图标:"

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "运行 {#MyAppName}"; Flags: nowait postinstall skipifsilent
