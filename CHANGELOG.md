# What's new

## v2.3.0

### New
- **Animated boot screen.** A nozzle prints the Nate's Print Shop logo, then the bottom line shows what the screen is really doing: SD card, Wi-Fi, printer.
- **Flip the screen without Wi-Fi.** Mounted upside down in a case? Press and hold the screen for about a second, on the Wi-Fi setup page or while it starts up. It flips and stays that way.
- **Battery level on the Wi-Fi setup page** (2.8" and 4.0").

### Safer printing
- Moving, homing, tool changes and U1 load / unload are blocked while a print is running.
- "Tap anywhere else to cancel" on the temperature page really cancels. It could set full heat before.
- One press does one thing. Holding a button could also press the pop-up it had just opened.
- **Stop** and **Pause** say **NOT SENT** when the printer didn't get them.
- The pause pop-up can't resume a print that paused itself in the meantime.
- Kobra: a command pressed while the connection is down is no longer sent minutes later.
- U1 print options: a cut-off or damaged copy of a file is never printed (full SD card, dropped connection).
- A print that didn't start says so, with the printer's answer.

### Fixed
- Pulling the SD card out during a copy no longer freezes the screen.
- The screen shows Offline after 20 seconds without Wi-Fi, instead of old temperatures.
- After a power cut it keeps trying the saved Wi-Fi instead of staying on the setup page.
- "Landscape Upside Down" works on the 4.3", 5" and 7".
- Half-finished web uploads are removed from the SD card.
- The web dashboard no longer reloads while you are changing something, and keeps custom filament types.
- Printer names with an apostrophe are saved correctly.
- 2.8" and 4.0" with a Kobra: no more restarts just because the printer is switched off.
- The web flasher always installs the screen that is shown in the list.

### Known limits
- The web dashboard has no login. Use it on a network you trust.
- U1: the Attach / Load buttons don't know the real state after a restart.
- Kobra files with names of 63 characters or more have to be started at the printer.
