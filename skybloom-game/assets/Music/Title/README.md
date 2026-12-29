# Title screen music

Put your song in this folder and it plays on the title screen and menus.

1. Copy one `.ogg`, `.mp3` or `.wav` file into this folder. Any file name works.
2. Open Godot and wait a moment while it imports the file.
3. Press Play (F5).

The song loops and fades out when you enter a world. If there is more than one song
here, only the first one by name plays. With no song, the menus are silent.

Best kind of file: `.ogg`. An `.mp3` has a little silence built into its start and end,
so you may hear a small gap each time it loops.

The song here now is Nick's "8bit Bossa", turned from MP3 into Ogg so it loops without a gap.
To change the song, take this one out first.

To make it louder or quieter, change `VOLUME_DB` in `scripts/globals/menu_music.gd`.
