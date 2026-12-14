@echo off
rem Memory-corruption diagnosis: RECOMP_WATCH logs whoever changes the watched guest words, and RECOMP_GPU_TRACE_SYNC
rem logs every copy between the GPU and the game's memory.
rem Edit RECOMP_WATCH to the addresses of the block being corrupted. Log: logs\session.log.
setlocal
set "RECOMP_WATCH=1d8de634,1d8de638,1d8de63c"
set "RECOMP_GPU_TRACE_SYNC=1"
start "" "%~dp0..\TalesOfHeartsR.exe"
