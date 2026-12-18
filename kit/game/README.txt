Tales of Hearts R - built with Project Nativ from your own copy of the game
==========================================================================

This folder contains the game. It is for your own use only: do not share or upload it.

PLAY
  Open TalesOfHeartsR.exe. Diagnostic tools are available in the tools folder.
    tools\Debug-Crash.cmd, tools\Debug-FSR.cmd   diagnosis runs (more detail in the log)

KEYS
  Tab toggle fast-forward (set the speed in Performance); Backspace is Vita Select
  F1  menu (Display, Performance, Controls...)
  F2  stats: off, FPS only, full (FPS, frame time graph, GPU, CPU, RAM)
  F3  internal resolution
  F4  FSR on/off (when FSR 3.1 is chosen in Display > Anti-aliasing)
  F9  reload custom textures

60 FPS
  The patch is built in for field and battle gameplay. Menus and movies may retain their original timing.

CUSTOM TEXTURES (Vita3K packs)
  Put them in textures\import\PCSE00429 and enable F1 > Display > Custom textures.
  Export textures (PNG) in the same page writes the game's textures to textures\export\PCSE00429.

FILES
  fs\savedata0    your saves: back up the entire folder. Import Vita3K save pairs with their original filenames.
  settings.ini    your settings
  logs\           session.log (the last run) and session.prev.log: send these when reporting a problem
  fs\app0         the game's data (decrypted from your copy)

The controller's buttons are positional: the bottom face button confirms.
Running the setup again with this folder rebuilds the program and keeps your saves and settings.
