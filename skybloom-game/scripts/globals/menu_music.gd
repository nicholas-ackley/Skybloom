extends AudioStreamPlayer

## Autoload named "MenuMusic" (Project > Project Settings > Globals).
## Plays the song in assets/Music/Title on the title screen and menus.
## Being an autoload, it keeps playing while you move between menus.
## Drop any .ogg, .mp3 or .wav in that folder; no song just means silence.

const MUSIC_FOLDER := "res://assets/Music/Title"
## 0 is the song's own loudness, lower is quieter
const VOLUME_DB := -6.0
const SILENT_DB := -60.0
const FADE_OUT_TIME := 1.0

var fade: Tween


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS # keep playing during scene fades
	stream = _find_song()
	# Ogg and MP3 songs loop by themselves, which leaves no pause at the loop
	if stream is AudioStreamOggVorbis or stream is AudioStreamMP3:
		stream.loop = true
	# A WAV starts over here when it ends
	finished.connect(play)


## Starts the song, or keeps it going if it's already playing.
func start() -> void:
	if stream == null:
		return
	if fade:
		fade.kill()
	volume_db = VOLUME_DB
	if !playing:
		play()


func fade_out() -> void:
	if !playing:
		return
	if fade:
		fade.kill()
	fade = create_tween()
	fade.tween_property(self, "volume_db", SILENT_DB, FADE_OUT_TIME)
	fade.tween_callback(stop)


func _find_song() -> AudioStream:
	for file in ResourceLoader.list_directory(MUSIC_FOLDER):
		if file.get_extension().to_lower() in ["ogg", "mp3", "wav"]:
			return load(MUSIC_FOLDER.path_join(file))
	return null
