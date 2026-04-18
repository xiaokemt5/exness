; Inno Setup 安装脚本
; 需要安装 Inno Setup 6: https://jrsoftware.org/isdl.php

#define AppName "GridBot"
#define AppVersion "1.0"
#define AppPublisher "Your Name"
#define AppExeName "GridBot.exe"

[Setup]
AppId={{8F3A2B1C-4D5E-6F7A-8B9C-0D1E2F3A4B5C}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
OutputDir=installer_output
OutputBaseFilename=GridBot_Setup_v{#AppVersion}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
; 要求管理员权限（MT5 API 需要）
PrivilegesRequired=admin

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加任务:"; Flags: unchecked

[Files]
; PyInstaller 编译后的 exe
Source: "dist\GridBot.exe"; DestDir: "{app}"; Flags: ignoreversion
; 用户配置文件（安装后可编辑）
Source: "config.py"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\GridBot 网格机器人"; Filename: "{app}\{#AppExeName}"
Name: "{group}\卸载 GridBot"; Filename: "{uninstallexe}"
Name: "{commondesktop}\GridBot 网格机器人"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "notepad.exe"; Parameters: "{app}\config.py"; \
  Description: "打开 config.py 填写账号和 License Key"; \
  Flags: postinstall skipifsilent

[Code]
// 安装完成后提示用户填写配置
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    MsgBox(
      '安装完成！' + #13#10 + #13#10 +
      '请在 config.py 中填写：' + #13#10 +
      '  1. MT5 账号 / 密码 / 服务器' + #13#10 +
      '  2. LICENSE_KEY（向管理员获取）' + #13#10 +
      '  3. LICENSE_API_URL（授权服务器地址）' + #13#10 + #13#10 +
      '填写完成后双击桌面图标启动。',
      mbInformation, MB_OK
    );
  end;
end;
