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
extends RefCounted

const NOTE := "user://second-launch"


static func ask(path := NOTE) -> void:
	# From the copy that found the app already running.
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f != null:
		f.store_string(str(int(Time.get_unix_time_from_system())))
		f.close()


static func asked(path := NOTE) -> bool:
	# True once for each note: reading it removes it. The copy that takes the
	# lock also calls this at its start, to drop a note nobody answered.
	if not FileAccess.file_exists(path):
		return false
	DirAccess.remove_absolute(path)
	return true
