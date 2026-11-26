#define MyAppName "JABAL Studio"
#ifndef MyAppVersion
  #error Use scripts/build-installer.ps1 to supply the release version.
#endif
#ifndef BundleDir
  #define BundleDir "..\dist\" + MyAppVersion + "\JABAL-Studio"
#endif
[Setup]
AppId={{D05AF09D-F9EB-4DD2-B37B-C6427723DE22}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
#ifdef Prerelease
AppVerName={#MyAppName} {#MyAppVersion} (Beta)
DisableWelcomePage=no
#endif
AppPublisher=JABAL Studio
VersionInfoVersion={#MyAppVersion}.0
DefaultDirName={localappdata}\Programs\JABAL Studio
DefaultGroupName=JABAL Studio
PrivilegesRequired=lowest
OutputDir=..\dist\installer
OutputBaseFilename=JABAL-Studio-Setup-{#MyAppVersion}-x64
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\JABAL-Studio.exe
SetupIconFile=..\src\jabal\assets\jabal.ico
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.22000
WizardStyle=modern
DisableProgramGroupPage=yes
DisableDirPage=no
LicenseFile=..\LICENSE
[Languages]
Name: "ar"; MessagesFile: "compiler:Languages\Arabic.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"
[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\JABAL Studio"; Filename: "{app}\JABAL-Studio.exe"; AppUserModelID: "JABALStudio.Desktop"
Name: "{userdesktop}\JABAL Studio"; Filename: "{app}\JABAL-Studio.exe"; Tasks: desktopicon; AppUserModelID: "JABALStudio.Desktop"
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
[Run]
Filename: "{app}\JABAL-Studio.exe"; Description: "{cm:LaunchProgram,JABAL Studio}"; Flags: nowait postinstall skipifsilent

#ifdef Prerelease
[CustomMessages]
ar.BetaTitle=جبل ستوديو — نسخة تجريبية
en.BetaTitle=JABAL Studio — Beta release
ar.BetaNotice=هذه نسخة تجريبية. ميزة الخلفية الصوتية والخفض التلقائي قيد التجربة؛ استمع إلى النتيجة قبل التصدير.%n%nيحتوي ملف التنصيب متطلبات التشغيل. إذا اخترت مجلد النسخة السابقة، فسيحدّثها مع الاحتفاظ بالإعدادات المحلية والتسجيلات.
en.BetaNotice=This is a beta release. Background audio and automatic ducking are experimental; listen to the result before exporting.%n%nRuntime requirements are included. Installing into the previous version's folder updates it while retaining local settings and recordings.
[Code]
procedure InitializeWizard();
begin
  WizardForm.WelcomeLabel1.Caption := ExpandConstant('{cm:BetaTitle}');
  WizardForm.WelcomeLabel2.Caption := ExpandConstant('{cm:BetaNotice}');
end;
#endif
