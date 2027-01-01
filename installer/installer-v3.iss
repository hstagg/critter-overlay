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
Type: files; Name: "{app}\is-*.old"
Type: filesandordirs; Name: "{app}\new"
; v2.0's optional desktop shortcut, which the new uninstall log no longer lists.
Type: files; Name: "{autodesktop}\{#MyAppName}.lnk"

[InstallDelete]
; What an install that was cut off leaves behind: this one's folder, and the
; one the installers up to 3.6.0 moved the old files into.
Type: filesandordirs; Name: "{app}\new"
Type: filesandordirs; Name: "{app}\update-backup"
Type: files; Name: "{app}\is-*.tmp"
Type: files; Name: "{app}\is-*.old"

[Files]
; Files only, no folders: TakeOver moves nothing else. Each needs its line under
; [UninstallDelete] too (check-build-folder.ps1 stops a build that breaks either).
; The last entry calls TakeOver, when every new file is there.
Source: "{#BuildDir}\*"; DestDir: "{app}\new"; Flags: ignoreversion
Source: "..\THIRD-PARTY-NOTICES.txt"; DestDir: "{app}\new"; Flags: ignoreversion; AfterInstall: TakeOver
; No file: here the install ends as failed when TakeOver could not do its work.
Source: "{code:TookOver}"; DestDir: "{app}"; Flags: external skipifsourcedoesntexist

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Code]

var
  TakeOverError: String;
  ShouldDeleteAppData: Boolean;

function FlushFileBuffers(Handle: THandle): BOOL;
  external 'FlushFileBuffers@kernel32.dll stdcall';
function MoveFileEx(From, Into: String; Flags: DWORD): BOOL;
  external 'MoveFileExW@kernel32.dll stdcall';
function MoveFileTransacted(From, Into: String; Progress, Data: Longint; Flags: DWORD; Transaction: THandle): BOOL;
  external 'MoveFileTransactedW@kernel32.dll stdcall delayload';
function CreateTransaction(Security, UOW: Longint; Options, IsolationLevel, IsolationFlags, Timeout: DWORD; Description: String): THandle;
  external 'CreateTransaction@ktmw32.dll stdcall delayload';
function CommitTransaction(Transaction: THandle): BOOL;
  external 'CommitTransaction@ktmw32.dll stdcall delayload';
function CloseHandle(Handle: THandle): BOOL;
  external 'CloseHandle@kernel32.dll stdcall';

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
// keeps its exe locked until the next restart. So does TakeOver, below.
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

// Waits until a file is on the disk, not just in Windows' memory of the disk.
// Goes on without it after five seconds: a virus scanner that holds the file, or
// a disk that cannot do this, is no reason to fail. Then only a power cut in the
// next moments could still harm this one install.
procedure ToDisk(Name: String);
var
  Tries: Integer;
  F: TFileStream;
  Done: Boolean;
begin
  for Tries := 1 to 10 do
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
    Sleep(500);
  end;
  Log('Not flushed, going on: ' + Name);
end;

function Move(Name: String; Transaction: THandle; Aside: Boolean): Boolean;
var
  From, Into: String;
begin
  From := ExpandConstant('{app}\new\') + Name;
  Into := ExpandConstant('{app}\') + Name;
  if Transaction <> 0 then
  begin
    Result := MoveFileTransacted(From, Into, 0, 0, 1, Transaction);   // 1: replace
    // Windows replaces no file of a running program, but it does let the old
    // file step aside.
    if Aside and not Result then
      if MoveFileTransacted(Into, GenerateUniqueName(ExpandConstant('{app}'), '.old'), 0, 0, 0, Transaction) then
        Result := MoveFileTransacted(From, Into, 0, 0, 0, Transaction);
  end
  else
    Result := MoveFileEx(From, Into, 1 or 8);                         // 8: write through
  if not Result then
    Log('Could not replace ' + Name + ': ' + SysErrorMessage(DLLGetLastError));
end;

// Puts the new files in the old ones' places, the exe last. In a transaction
// Windows has done all of it or nothing, whenever the power goes. Without one
// even a single file is not safe: Windows first takes the old one's name away
// and then gives it to the new one, in two writes to the disk (seen on a disk
// that recorded every write, 2026-12-31).
//
// Microsoft advises against these transactions (Transactional NTFS) and may take
// them out of a later Windows. Every try with one then fails, and ReplaceOld's
// last tries, one file after the other, do the work: an update still goes through,
// about twelve seconds later. But a power cut in that moment can harm it again, and
// a game another signed-in user has running stops it, since nothing steps aside.
function Swap(Names: TArrayOfString; InTransaction, Aside: Boolean): Boolean;
var
  T: THandle;
  I: Integer;
begin
  Result := False;
  T := 0;
  try
    if InTransaction then
      T := CreateTransaction(0, 0, 0, 0, 0, 0, '');
    Result := True;
    for I := 0 to GetArrayLength(Names) - 1 do
      if Result and (CompareText(Names[I], '{#MyAppExeName}') <> 0) and FileExists(ExpandConstant('{app}\new\') + Names[I]) then
        Result := Move(Names[I], T, Aside);
    Result := Result and Move('{#MyAppExeName}', T, Aside);
    if InTransaction then
    begin
      if Result then
        Result := CommitTransaction(T);
      CloseHandle(T);   // undoes it, if it was not committed
    end;
  except
    Result := False;
    Log('No transactions here: ' + GetExceptionMessage);
  end;
end;

// Whether the copy in {app} is the one that runs: the Steam copy (build-v3.ps1
// -Steam) has the same mutex and the same exe name, and neither an update nor an
// uninstall here is to close it. Only one copy runs at a time, and Windows lets
// nobody write to the exe of a running one.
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

// The new game takes over from the old. Until here nothing of the old one has
// been touched.
procedure ReplaceOld();
var
  FindRec: TFindRec;
  Names: TArrayOfString;
  Tries, N: Integer;
  Done: Boolean;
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
  for N := 0 to GetArrayLength(Names) - 1 do
    ToDisk(ExpandConstant('{app}\new\') + Names[N]);
  // Tried for a while: a virus scanner may hold a file for a moment, and the
  // old game can be started until it is replaced. One that is just starting has
  // no mutex yet and cannot be closed, only waited for. What still runs after
  // ten seconds is the game of another user who is signed in: its files step
  // aside. The last tries go one by one, for a Windows or a disk that has no
  // transactions.
  Done := False;
  Tries := 0;
  while not Done do
  begin
    Tries := Tries + 1;
    if Tries > 30 then
      RaiseException('Could not put the new version in place.');
    if Tries > 1 then
      Sleep(500);
    if OwnCopyRuns() then
      CloseRunning('CritterOverlay.v3', 'Critter Overlay', 5000);
    Done := Swap(Names, Tries <= 25, Tries > 20);
  end;
  RemoveDir(ExpandConstant('{app}\new'));
  // One that still runs stays, and goes with the next install.
  DelTree(ExpandConstant('{app}\is-*.old'), False, True, False);
  // v2.0 was a PyInstaller build: its runtime folder is not part of v3.
  DelTree(ExpandConstant('{app}\_internal'), True, True, True);
end;

// Runs when the new files are all in {app}\new.
procedure TakeOver();
begin
  // From here a Cancel would take back only half of it.
  WizardForm.CancelButton.Enabled := False;
  try
    ReplaceOld();
  except
    TakeOverError := GetExceptionMessage;
  end;
end;

// Inno goes on after an error in an AfterInstall (and in a Check), and would
// call the install done. An error in the source of a [Files] line ends it: Inno
// takes back what it has done and says that it failed. Inno also asks for the
// source before it installs, so this only passes on what TakeOver ran into.
function TookOver(Param: String): String;
begin
  if TakeOverError <> '' then
    RaiseException(TakeOverError);
  Result := ExpandConstant('{tmp}\none');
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
