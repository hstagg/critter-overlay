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
; went through or not, so nobody is left without their critters. An update
; also moves the old files aside first and puts them back if it fails part
; way (see PrepareToInstall). A manual install behaves as before. Any
; install first closes a running v2.0, and an uninstall a running copy of
; either (CloseRunning), which nothing else would.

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
; does not replace or delete itself (its _internal folder, below), except
; perhaps a desktop shortcut, which [UninstallDelete] removes.
UninstallLogMode=overwrite

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[UninstallDelete]
; v2.0's optional desktop shortcut, which the new uninstall log no longer lists.
Type: files; Name: "{autodesktop}\{#MyAppName}.lnk"

[InstallDelete]
; v2.0 was a PyInstaller build: its runtime folder is not part of v3.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#BuildDir}\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "..\THIRD-PARTY-NOTICES.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Code]

var
  ShouldDeleteAppData: Boolean;
  Updating: Boolean;       // started by the app (/UPDATE=1)
  Finished: Boolean;       // the install went through
  Moved: TArrayOfString;   // the old files, moved aside

function InitializeSetup(): Boolean;
var
  Waited: Integer;
begin
  // The app's single-instance mutex (main.gd). Restart Manager
  // (CloseApplications) remains the backstop if it is still held.
  Updating := ExpandConstant('{param:UPDATE|0}') = '1';
  if Updating then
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

// Inno does not put back files it replaced when an install fails part way,
// which could leave a new exe beside an old DLL. So an update first moves
// the old files into update-backup (a rename, on the same disk), and puts
// them back if the install does not finish. If they cannot be moved, the
// update stops before anything is touched.

function BackupDir(): String;
begin
  Result := ExpandConstant('{app}\update-backup');
end;

procedure PutBack();
var
  I: Integer;
  Name: String;
begin
  for I := 0 to GetArrayLength(Moved) - 1 do
  begin
    Name := ExpandConstant('{app}\') + Moved[I];
    if FileExists(Name) then
      DeleteFile(Name);
    RenameFile(BackupDir() + '\' + Moved[I], Name);
  end;
  SetArrayLength(Moved, 0);
  DelTree(BackupDir(), True, True, True);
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
// keeps its exe locked until the next restart.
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

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  FindRec: TFindRec;
  Names: TArrayOfString;
  I, N: Integer;
begin
  Result := '';
  CloseRunning('CritterOverlayMutex_v1', 'Critter Overlay v2.0', 3000);
  if not Updating then
    Exit;
  N := 0;
  if FindFirst(ExpandConstant('{app}\*'), FindRec) then
  try
    repeat
      if (FindRec.Attributes and FILE_ATTRIBUTE_DIRECTORY = 0) and (Pos('unins', Lowercase(FindRec.Name)) <> 1) then
      begin
        SetArrayLength(Names, N + 1);
        Names[N] := FindRec.Name;
        N := N + 1;
      end;
    until not FindNext(FindRec);
  finally
    FindClose(FindRec);
  end;
  DelTree(BackupDir(), True, True, True);
  ForceDirectories(BackupDir());
  for I := 0 to N - 1 do
  begin
    if not RenameFile(ExpandConstant('{app}\') + Names[I], BackupDir() + '\' + Names[I]) then
    begin
      Result := 'Could not move ' + Names[I] + ' aside to update it.';
      Log(Result);
      PutBack();
      Exit;
    end;
    SetArrayLength(Moved, GetArrayLength(Moved) + 1);
    Moved[GetArrayLength(Moved) - 1] := Names[I];
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssDone then
  begin
    Finished := True;
    if Updating then
      DelTree(BackupDir(), True, True, True);
  end;
end;

procedure DeinitializeSetup();
var
  Path: String;
  Code: Integer;
begin
  if Updating and not Finished and (GetArrayLength(Moved) > 0) then
  begin
    Log('The update did not finish: putting the old files back.');
    PutBack();
  end;
  // Start the app again, updated or not, so nobody is left without critters.
  Path := ExpandConstant('{param:RELAUNCH|}');
  if (Path <> '') and FileExists(Path) then
    ExecAsOriginalUser(Path, '', '', SW_SHOWNORMAL, ewNoWait, Code);
end;

// The Steam copy (build-v3.ps1 -Steam) has no installer. It can be on the same
// PC, plays on the same saves and uses the same start-up entry, so an uninstall
// here leaves the game, the saves and the entry alone where they are its own.
//
// It leaves this file beside the saves (edition.gd STEAM_MARK). They are then
// its progress too, and stay. Also when it is no longer installed: Steam
// leaves them for a reinstall, as we do.
function SteamPlaysHere(): Boolean;
begin
  Result := FileExists(ExpandConstant('{userappdata}\Critter Overlay\steam-copy.txt'));
end;

// Whether the copy being uninstalled is the one that runs. Only one copy does
// at a time, and Windows lets nobody write to the exe of a running one.
function OwnCopyRuns(): Boolean;
var
  Exe: String;
begin
  Result := False;
  Exe := ExpandConstant('{app}\{#MyAppExeName}');
  if FileExists(Exe) then
  try
    TFileStream.Create(Exe, fmOpenReadWrite or fmShareDenyNone).Free;
  except
    Result := True;
  end;
end;

// The question doesn't name Steam: whoever sees it has no copy from there.
function InitializeUninstall(): Boolean;
begin
  // Suppressible, so a silent uninstall (/SUPPRESSMSGBOXES) keeps the data
  // instead of stopping to ask.
  if SteamPlaysHere() then
    SuppressibleMsgBox(
      'Your critters'' Collection, berries, clothes and settings stay on this PC, because Critter Overlay from Steam uses the same ones.' + #13#10 + #13#10 +
      'Only the copy from itch.io is removed.',
      mbInformation, MB_OK, IDOK)
  else
    ShouldDeleteAppData := SuppressibleMsgBox(
      'Do you also want to delete your critters'' Collection, berries, clothes and settings?' + #13#10 +
      'Every copy of Critter Overlay on this PC shares them.' + #13#10 + #13#10 +
      'YES - remove them for good.' + #13#10 +
      'NO  - keep them, so a reinstall picks up where you left off.' + #13#10 +
      'The full edition, if you have it, and any codes are kept either way.' + #13#10 +
      'The default is NO.',
      mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES;
  if OwnCopyRuns() then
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
  Dir, Command: String;
begin
  // Start with Windows, where the entry starts this copy: the last copy to run
  // takes it over (main.gd _heal_startup).
  if (CurUninstallStep = usUninstall)
    and RegQueryStringValue(HKEY_CURRENT_USER, 'Software\Microsoft\Windows\CurrentVersion\Run', 'CritterOverlay', Command)
    and (Pos(Lowercase(ExpandConstant('{app}\')), Lowercase(Command)) > 0) then
    RegDeleteValue(HKEY_CURRENT_USER, 'Software\Microsoft\Windows\CurrentVersion\Run', 'CritterOverlay');
  // Looked for again: the Steam copy may have started since the question.
  if (CurUninstallStep = usPostUninstall) and ShouldDeleteAppData and not SteamPlaysHere() then
  begin
    // v3's data, then v2.0's
    DeleteData(ExpandConstant('{userappdata}\Critter Overlay'));
    Dir := ExpandConstant('{userappdata}\CritterOverlay');
    if DirExists(Dir) then DelTree(Dir, True, True, True);
  end;
end;
