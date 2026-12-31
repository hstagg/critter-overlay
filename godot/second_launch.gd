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
## The second copy also puts the running copy's log back as it was
## (put_log_back): Godot had cut it short before any of this code ran.
##
## The Steam copy does not leave to a copy from elsewhere (itch's): that one
## goes, and it starts (take_over).
extends RefCounted

const UserFolder := preload("res://user_folder.gd")   # keeps tests and tools out of the player's folder

const NOTE := "user://second-launch"
const LOG := "godot.log"                     # the log's name (project.godot)
const RUN_LINE := "START Critter Overlay"    # main.gd prints it once it is the only copy


static func ask(path := NOTE) -> void:
	# From the copy that found the app already running.
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(str(int(Time.get_unix_time_from_system())))
		f.close()


static func answered(mark: String, path := NOTE, wait_ms := 2000) -> bool:
	# Whether a copy is running, for a start without the native layer and so
	# without its lock (a virus scanner took the file, say). Each start was
	# then a whole new copy, that said the first had crashed, and both wrote
	# the one save (3.5.0, 2026-12-28). Only where the mark of a running copy
	# is there (report.gd): after a crash it is too, and nobody answers.
	if not FileAccess.file_exists(mark):
		return false
	ask(path)
	if not FileAccess.file_exists(path):
		return false   # it could not be left, so its going means nothing
	var until := Time.get_ticks_msec() + wait_ms
	while Time.get_ticks_msec() < until:
		OS.delay_msec(50)
		if not FileAccess.file_exists(path):
			return true
	return false


static func take_over(native: Object, dir: String, wait_ms := 10000) -> int:
	# From the Steam copy, before it has read a save: an itch copy that is
	# running is asked to save and quit, and waited for. Without this, someone
	# who pressed Play on Steam got that copy's Settings: the free edition's,
	# just after paying. One that has not gone in time is never ended by
	# force: the lock then sends this copy away, as it does any second one.
	var closed: int = native.close_other_copies(wait_ms)
	if closed > 0:
		# godot.log is this copy's now, but the other was still writing it,
		# further down (put_log_back): what it wrote as it left lies past a
		# gap of zero bytes, and would end up after this copy's lines.
		var gap := FileAccess.get_file_as_bytes(dir.path_join(LOG)).find(0)
		var f := FileAccess.open(dir.path_join(LOG), FileAccess.READ_WRITE) if gap >= 0 else null
		if f != null:
			f.resize(gap)
			f.close()
	return closed


static func put_log_back(dir: String) -> bool:
	# From the copy that found the app already running, as the last thing it
	# does: whatever it prints after this lands in the middle of the log.
	#
	# As every copy starts, before any of the app's code runs, Godot copies
	# godot.log to godot<date>.log (throwing the oldest of five away), cuts
	# godot.log short and writes from its top. For a second copy that file
	# is the running copy's log, still open there: the running copy goes on
	# writing where it had got to, after a gap. So godot.log began with the
	# second copy's dozen lines, and everything the running copy had written
	# (its START line, what it saw) was only in the dated copy, which the
	# fifth such launch threw away. Report a problem sent that as the app's
	# log, and a crash report as the crashed run's (test VM, 2026-12-06).
	#
	# The dated copy holds exactly what was cut off, so it is written back
	# over the top of godot.log, where it came from, and removed. Only a
	# copy with the running copy's START line: with two second copies at
	# once the newest could be the other's.
	var earlier := Array(DirAccess.get_files_at(dir)).filter(func(n): return n.begins_with("godot") and n.ends_with(".log") and n != LOG)
	if earlier.is_empty():
		return false
	earlier.sort()   # named by date
	var copy: String = dir.path_join(earlier[-1])
	var was := FileAccess.get_file_as_bytes(copy)
	if not was.slice(0, 16384).get_string_from_utf8().contains(RUN_LINE):
		return false
	var f := FileAccess.open(dir.path_join(LOG), FileAccess.READ_WRITE)   # as it stands: not cut short again
	if f == null:
		return false
	f.store_buffer(was)
	f.close()
	DirAccess.remove_absolute(copy)
	return true


static func asked(path := NOTE) -> bool:
	# True once for each note: reading it removes it. The copy that takes the
	# lock also calls this at its start, to drop a note nobody answered.
	if not FileAccess.file_exists(path):
		return false
	DirAccess.remove_absolute(path)
	return true
