# Ember – Focus Companion

Open **dist\Ember.exe** on 64-bit Windows. The portable build contains Python, Qt, the artwork and sound files. Keep the executable anywhere you can run applications. No account, browser, internet connection or installer is needed to study.

## First session

Choose a subject, optionally enter a task, then press Start. The menu above the dial selects Focus, Short break, Long break or Stopwatch. Pause preserves your assignment. Reset ends the current attempt and clears the clock. Skip advances without a completion award. Actual study time is retained. Finish closes a stopwatch entry.

A default set uses 25-minute sessions, 5-minute breaks and a 15-minute break after every fourth completed focus session. Settings lets you change durations in whole minutes, save named presets, turn on automatic starts, change the 120-minute daily goal, and choose a room. An active session retains its original duration. Close exits the program. Minimize keeps it running, normally in the tray.

## Floating timer

Click Float timer and drag the time readout. Move the pointer over the circular timer for controls. After 1.6 seconds of inactivity the surround fades and the outlined digits stay fully visible. Double-click the background or use the arrow to restore Ember. Three styles, size, opacity and snapping are in Settings. Position is saved in logical desktop coordinates. Ember checks screen bounds while the widget is visible.

| Default shortcut | Action |
| --- | --- |
| Ctrl + Alt + Space | Start or pause |
| Ctrl + Alt + F | Show or hide the floating timer |
| Ctrl + Alt + M | Show or hide Ember |
| Ctrl + Alt + C | Toggle click-through |

Assign a modifier plus a letter, digit or Space in Settings. Windows may reserve combinations or block global registration. Click-through requires successful registration of its recovery shortcut. You can also turn it off in the tray menu. It starts disabled each launch. Startup is opt-in and uses your Windows user Run key.

## Records and rewards

Time is measured with Windows QueryUnbiasedInterruptTime, which excludes sleep and hibernation. Pauses and breaks do not count. Ember checks in about every five seconds, on pause and on normal exit. After interruption the last committed timer reopens paused. Up to one checkpoint interval of activity may be missing, or longer if the app was blocked. The program does not detect distraction while awake.

Statistics shows local calendar days, Monday-based weeks and calendar months. The date selection applies to the lower breakdown, average, history and CSV. Reopen Statistics for a new snapshot. Partial sessions are included in focus totals and averages. A session spanning dates contributes only the time inside the selected range. Heatmap intensity rises every half hour. Hover over charts for values.

Each cumulative focus minute earns 1 XP, completed Pomodoros add 5, and meeting the daily goal adds 25 once per date. Each seven-day block of consecutive study days adds 50. A study day needs one minute. The previous day's streak remains current until today ends. Level costs begin at 100 and increase by 25. Progress includes badges, quests and unlockable accents. Mochi changes coat at levels 5 and 10.

## Data

Ember stores focus.sqlite and ember.log under %LOCALAPPDATA%\Ember. Data is local and unencrypted. Make a backup in Settings before moving computers or updating. Restore replaces the live data, keeps a dated safety copy in that folder and exits. Reopen Ember to load it. Restore only trusted Ember backups. Updating the executable leaves this folder intact.

## Build and tests

Use Python 3.13 x64. Run build.bat to create a virtual environment, install pinned packages, build with PyInstaller and run a temporary-profile smoke test. Internet is required for dependency installation. run.bat starts the packaged app when available. To run from source after building, use the following commands in the project directory.

    .venv\Scripts\python ember.py
    .venv\Scripts\python test_ember.py
    .venv\Scripts\python integration_test.py
    dist\Ember.exe --smoke-test

Tests use temporary databases. Run them with the production app closed to avoid competing for hotkeys. The packaged smoke test exits automatically, with zero indicating success.

The four-room atlas is original AI-generated artwork. The cat is drawn by Qt. soundcraft.py synthesizes the five looping soundscapes, completion bell. iconcraft.py draws the app icon. Coffee shop uses a filtered murmur and cup sounds, forest uses wind and chirps. To regenerate these assets install numpy, scipy and Pillow separately. They are unnecessary for the application build.

The executable is unsigned. Physical sleep, monitor changes, mixed DPI, startup at login, Windows notification delivery and global hotkeys should be checked on your desktop. The build has not been certified across Windows 10 and 11.

