## A second launch while the app is running: the running copy opens Settings.
##
## Starting the app again used to do nothing anyone could see: the second copy
## found the one-copy lock taken and left. To a player whose critters were
## hidden, paused or simply not out yet, the app looked dead.
##
## The second copy cannot reach the first one's windows, and the lock only
## says "taken", so it leaves a note in the app's data folder and goes. The
## running copy looks for the note twice a second (main.gd _process) and opens
## Settings. A file, not a window message, keeps this out of the native layer.
##
## The second copy also gives the running copy its log file back
## (put_log_back): Godot had set it aside before any of this code ran.
extends RefCounted

const NOTE := "user://second-launch"
const LOG := "godot.log"                     # the log's name (project.godot)
const RUN_LINE := "START Critter Overlay"    # main.gd prints it once it is the only copy


static func ask(path := NOTE) -> void:
	# From the copy that found the app already running.
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(str(int(Time.get_unix_time_from_system())))
		f.close()


static func put_log_back(dir: String) -> bool:
	# From the copy that found the app already running, before it goes.
	#
	# As every copy starts, Godot sets the log aside (godot.log becomes
	# godot<date>.log, and the oldest of five is thrown away) and begins a
	# new godot.log. For a second copy the log set aside is the running
	# copy's, which goes on writing to it under its new name. Left so:
	# Report a problem sent this copy's dozen lines in place of the app's
	# log, a crash report the wrong run's, and the fifth such launch threw
	# the running copy's log away (seen on the test VM, 2026-12-06).
	#
	# So this copy's own lines are moved out of the way and the log set
	# aside gets its name back. Only a log with the running copy's START
	# line: with two second copies at once the newest could be the other's.
	var earlier := Array(DirAccess.get_files_at(dir)).filter(func(n): return n.begins_with("godot") and n.ends_with(".log") and n != LOG)
	if earlier.is_empty():
		return false
	earlier.sort()   # named by date
	var theirs: String = dir.path_join(earlier[-1])
	var f := FileAccess.open(theirs, FileAccess.READ)
	if f == null or not f.get_buffer(16384).get_string_from_utf8().contains(RUN_LINE):
		return false
	f.close()
	var mine := dir.path_join(LOG)
	var aside := mine + ".second"   # not a .log: nothing takes it for one
	DirAccess.remove_absolute(aside)
	if FileAccess.file_exists(mine) and DirAccess.rename_absolute(mine, aside) != OK:
		return false
	if DirAccess.rename_absolute(theirs, mine) != OK:
		DirAccess.rename_absolute(aside, mine)   # as it was
		return false
	DirAccess.remove_absolute(aside)   # open in this copy: it goes when this copy does
	return true


static func asked(path := NOTE) -> bool:
	# True once for each note: reading it removes it. The copy that takes the
	# lock also calls this at its start, to drop a note nobody answered.
	if not FileAccess.file_exists(path):
		return false
	DirAccess.remove_absolute(path)
	return true
