# Title screen music

Put your song in this folder and it plays on the title screen and menus.

1. Copy one `.ogg`, `.mp3` or `.wav` file into this folder. Any file name works.
2. Open Godot and wait a moment while it imports the file.
3. Press Play (F5).

The song loops and fades out when you enter a world. If there is more than one song
here, only the first one by name plays. With no song, the menus are silent.

To make it louder or quieter, change `VOLUME_DB` in `scripts/globals/menu_music.gd`.
