; installer-v3.iss - Inno Setup 6 script for Critter Overlay v3 (the Godot build)
;
; Build with build-v3.ps1, or:  ISCC.exe /DMyAppVersion=3.0.0 installer-v3.iss
; Input:  ..\build\  (CritterOverlay.exe and critter_native DLL from the Godot export),
;         or the folder given by /DBuildDir= (build-v3.ps1 -Admin passes ..\build-admin)
; Output: installer\output\CritterOverlaySetup-<version>.exe
;
; AppId is v2.0's, unchanged: installing v3 upgrades a v2.0 install in place
; (same folder, same Start menu entry), and the startup entry keeps v2.0's
; name (CritterOverlay), so a user's start-with-Windows choice carries over.
;
; One-click updates (godot/updater.gd) run this installer with:
;   /SILENT or /VERYSILENT /SP- /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS
;   /LOG=<file>  /UPDATE=1  [/RELAUNCH=<path to CritterOverlay.exe>]
; /UPDATE=1 waits for the app, which has just been told to quit, to let go of
; its mutex. /RELAUNCH starts the app again afterwards, whether the install
; went through or not, so nobody is left without their critters. Every
; install unpacks the new files into a folder of their own, and they take the
; old ones' places only when all of them are there (TakeOver): one that fails,
; or a PC that is switched off, leaves a game that starts. Any install first
; closes a running v2.0, and an uninstall a running copy of either
; (CloseRunning), which nothing else would.

#define MyAppName "Critter Overlay"
#define MyAppPublisher "Critter Overlay"
#define MyAppExeName "CritterOverlay.exe"
#define MyAppDescription "Small companions for long days."

#ifndef MyAppVersion
  #define MyAppVersion "3.0.0"
#endif
#ifndef BuildDir
  #define BuildDir "..\build"
#endif

[Setup]
; Fixed GUID, shared with v2.0. Never change it.
AppId={{A7D3B2E4-9C1F-4E8A-B5D6-3F7A2C8E4B9D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppCopyright=Copyright (c) 2026 {#MyAppPublisher}
AppPublisherURL=https://critteroverlay.itch.io/critter-overlay
AppSupportURL=https://critteroverlay.itch.io/critter-overlay
AppUpdatesURL=https://critteroverlay.itch.io/critter-overlay
AppComments={#MyAppDescription}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=output
OutputBaseFilename=CritterOverlaySetup-{#MyAppVersion}
SetupIconFile=..\godot\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/ultra
SolidCompression=yes
WizardStyle=modern
LicenseFile=license.txt
CloseApplications=yes
RestartApplications=no
MinVersion=10.0
; A new uninstall log, not v2.0's with v3 added on. v2.0's log ran the app at
; uninstall ([UninstallRun]) and the uninstaller then waited for it to quit:
; critters appeared and the uninstall hung. v2.0 installed nothing that v3
; does not replace or delete itself (its _internal folder, in TakeOver),
; except perhaps a desktop shortcut, which [UninstallDelete] removes.
UninstallLogMode=overwrite

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[UninstallDelete]
; The app's own files: the uninstall log has them in {app}\new, where they were
; unpacked. (Inno skips this section when it undoes a failed install.)
Type: files; Name: "{app}\{#MyAppExeName}"
Type: files; Name: "{app}\critter_native.*.dll"
Type: files; Name: "{app}\THIRD-PARTY-NOTICES.txt"
Type: filesandordirs; Name: "{app}\new"
; v2.0's optional desktop shortcut, which the new uninstall log no longer lists.
Type: files; Name: "{autodesktop}\{#MyAppName}.lnk"

[InstallDelete]
; What an install that was cut off leaves behind: this one's folder, and the
; one the installers up to 3.6.0 moved the old files into.
Type: filesandordirs; Name: "{app}\new"
Type: filesandordirs; Name: "{app}\update-backup"
Type: files; Name: "{app}\is-?????.tmp"

[Files]
; Files only, no folders: TakeOver moves nothing else. The last entry calls it,
; when every new file is there.
Source: "{#BuildDir}\*"; DestDir: "{app}\new"; Flags: ignoreversion
Source: "..\THIRD-PARTY-NOTICES.txt"; DestDir: "{app}\new"; Flags: ignoreversion; AfterInstall: TakeOver

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Code]

var
  ShouldDeleteAppData: Boolean;

function MoveFileEx(From, Into: String; Flags: DWORD): BOOL;
  external 'MoveFileExW@kernel32.dll stdcall';
function FlushFileBuffers(Handle: THandle): BOOL;
  external 'FlushFileBuffers@kernel32.dll stdcall';

function InitializeSetup(): Boolean;
var
  Waited: Integer;
begin
  // The app's single-instance mutex (main.gd). Restart Manager
  // (CloseApplications) remains the backstop if it is still held.
  if ExpandConstant('{param:UPDATE|0}') = '1' then
  begin
    Waited := 0;
    while CheckForMutexes('CritterOverlay.v3') and (Waited < 15000) do
    begin
      Sleep(250);
      Waited := Waited + 250;
    end;
  end;
  Result := True;
end;

// Closes a running copy, found by its single-instance mutex: asked to close
// (taskkill without /F, which v3 answers by saving and quitting), then ended
// if it still holds the mutex after GraceMs. It is asked again each second:
// a request reaches one window, and v3's welcome or report window, when up,
// takes it and closes only itself, so that the next can reach the game.
//
// Installing closes v2.0 (the Python app). Its mutex is not v3's, so nothing
// else waits for it, and it minimises when asked to close, so Restart Manager
// may not shut it either: left running, it keeps its files locked and runs
// beside v3. v2.0 writes its settings as they change; only sightings since
// the last change are at risk, as in any v2.0 exit.
//
// Uninstalling closes v3 too: the uninstaller does not, and a running copy
// keeps its exe locked until the next restart. So does Replace, below.
procedure CloseRunning(Mutex, What: String; GraceMs: Integer);
var
  Code, Waited: Integer;
begin
  if not CheckForMutexes(Mutex) then
    Exit;
  Log(What + ' is running: closing it.');
  Waited := 0;
  while CheckForMutexes(Mutex) and (Waited < GraceMs) do
  begin
    if Waited mod 1000 = 0 then
      Exec(ExpandConstant('{sys}\taskkill.exe'), '/IM CritterOverlay.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
    Sleep(250);
    Waited := Waited + 250;
  end;
  if CheckForMutexes(Mutex) then
  begin
    Log(What + ' did not close: ending it.');
    Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM CritterOverlay.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
    Waited := 0;
    while CheckForMutexes(Mutex) and (Waited < 5000) do
    begin
      Sleep(250);
      Waited := Waited + 250;
    end;
  end;
end;

// Restart Manager looks for a running copy in the files an install replaces,
// and [Files] names the ones in {app}\new.
procedure RegisterExtraCloseApplicationsResources();
begin
  RegisterExtraCloseApplicationsResource(False, ExpandConstant('{app}\{#MyAppExeName}'));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  CloseRunning('CritterOverlayMutex_v1', 'Critter Overlay v2.0', 3000);
end;

// A virus scanner may hold a new file for a moment, so ToDisk and Replace each
// try for about ten seconds before they give up and undo the install.

// Waits until a file is on the disk, not just in Windows' memory of the disk.
procedure ToDisk(Name: String);
var
  Tries: Integer;
  F: TFileStream;
  Done: Boolean;
begin
  for Tries := 1 to 20 do
  begin
    Done := False;
    try
      F := TFileStream.Create(Name, fmOpenReadWrite or fmShareDenyNone);
      Done := FlushFileBuffers(F.Handle);
      F.Free;
    except
      // held by somebody else
    end;
    if Done then
      Exit;
    Log('Not on the disk yet: ' + Name);
    Sleep(500);
  end;
  RaiseException('Could not write ' + Name + ' to the disk.');
end;

// Puts a new file in the old one's place in one step, which NTFS either has
// done or has not, whenever the power goes. The old game can be started until
// then, and would hold its files: it is closed again.
procedure Replace(Name: String);
var
  Tries: Integer;
begin
  for Tries := 1 to 20 do
  begin
    CloseRunning('CritterOverlay.v3', 'Critter Overlay', 5000);
    if MoveFileEx(ExpandConstant('{app}\new\') + Name, ExpandConstant('{app}\') + Name, 1 or 8) then   // replace, write through
      Exit;
    Log('Could not replace ' + Name + ': ' + SysErrorMessage(DLLGetLastError));
    Sleep(500);
  end;
  RaiseException('Could not replace ' + Name + '.');
end;

// The new files are all in {app}\new: the new game takes over from the old.
// Until here nothing of the old one has been touched, and an error raised here
// undoes the install. The exe is last. Cut off just before it, the old game
// runs with the new DLL, which has all the old one had (native/README.md); the
// other way round, the new game would miss what the DLL has gained.
procedure TakeOver();
var
  FindRec: TFindRec;
  Names: TArrayOfString;
  I, N: Integer;
begin
  N := 0;
  if FindFirst(ExpandConstant('{app}\new\*'), FindRec) then
  try
    repeat
      if FindRec.Attributes and FILE_ATTRIBUTE_DIRECTORY = 0 then
      begin
        SetArrayLength(Names, N + 1);
        Names[N] := FindRec.Name;
        N := N + 1;
      end;
    until not FindNext(FindRec);
  finally
    FindClose(FindRec);
  end;
  for I := 0 to N - 1 do
    ToDisk(ExpandConstant('{app}\new\') + Names[I]);
  for I := 0 to N - 1 do
    if CompareText(Names[I], '{#MyAppExeName}') <> 0 then
      Replace(Names[I]);
  Replace('{#MyAppExeName}');
  RemoveDir(ExpandConstant('{app}\new'));
  // v2.0 was a PyInstaller build: its runtime folder is not part of v3.
  DelTree(ExpandConstant('{app}\_internal'), True, True, True);
end;

procedure DeinitializeSetup();
var
  Path: String;
  Code: Integer;
begin
  // Start the app again, updated or not, so nobody is left without critters.
  Path := ExpandConstant('{param:RELAUNCH|}');
  if (Path <> '') and FileExists(Path) then
    ExecAsOriginalUser(Path, '', '', SW_SHOWNORMAL, ewNoWait, Code);
end;

function InitializeUninstall(): Boolean;
begin
  // Suppressible, so a silent uninstall (/SUPPRESSMSGBOXES) keeps the data
  // instead of stopping to ask.
  ShouldDeleteAppData := SuppressibleMsgBox(
    'Do you also want to delete your critters'' Collection, berries, clothes and settings?' + #13#10 +
    'YES - remove them for good.' + #13#10 +
    'NO  - keep them, so a reinstall picks up where you left off.' + #13#10 +
    'The full edition, if you have it, and any codes are kept either way.' + #13#10 +
    'The default is NO.',
    mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES;
  CloseRunning('CritterOverlay.v3', 'Critter Overlay', 5000);
  CloseRunning('CritterOverlayMutex_v1', 'Critter Overlay v2.0', 3000);
  Result := True;
end;

// All the player's data goes but what says they have the full edition: the
// Founder mark (edition.gd) and the codes (codes.gd), each with the .tmp or
// .bak it may be read back from. A Founder has no code to paste in again.
procedure DeleteData(Dir: String);
var
  FindRec: TFindRec;
begin
  if FindFirst(Dir + '\*', FindRec) then
  try
    repeat
      if Pos('|' + Lowercase(FindRec.Name) + '|', '|.|..|edition.json|edition.json.tmp|edition.json.bak|codes.json|codes.json.tmp|codes.json.bak|') = 0 then
        DelTree(Dir + '\' + FindRec.Name, False, True, True);   // False: a file or a folder. True takes only folders
    until not FindNext(FindRec);
  finally
    FindClose(FindRec);
  end;
  RemoveDir(Dir);   // only if nothing was kept
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Dir: String;
begin
  if CurUninstallStep = usUninstall then
    RegDeleteValue(HKEY_CURRENT_USER, 'Software\Microsoft\Windows\CurrentVersion\Run', 'CritterOverlay');
  if (CurUninstallStep = usPostUninstall) and ShouldDeleteAppData then
  begin
    // v3's data, then v2.0's
    DeleteData(ExpandConstant('{userappdata}\Critter Overlay'));
    Dir := ExpandConstant('{userappdata}\CritterOverlay');
    if DirExists(Dir) then DelTree(Dir, True, True, True);
  end;
end;
