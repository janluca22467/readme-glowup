# Visuals

## Which visual for which project

| Project | First image | More |
|---|---|---|
| Mac app | Main window, captured alone | GIF of the core flow, Settings window, menu bar menu |
| Menu bar app | The menu or popover open under its icon, cropped | GIF of the flow it saves |
| iPhone or iPad app | 2 to 4 Simulator screenshots side by side (`showcase.py gallery`) | GIF of one flow |
| Web app | The main page at 1440×900, light and dark | GIF of the key interaction |
| CLI | `term_svg.py` of the most useful command | One SVG per main subcommand |
| Library | A short code example, then its result as an image if it draws something | Before/after if it changes something visible |
| Agent skill or plugin | Before/after of what it produces (`showcase.py compare`) | Terminal SVG of it running |
| Anything that fixes or improves something | `showcase.py compare` with labels Before and After | |

## Clean demo data

- Start the app in English with a neutral locale, so dates and numbers look the same for every reader: `open -n MyApp.app --args -AppleLanguages '(en)' -AppleLocale en_US`.
- Run the app against a fresh profile, a demo account or seed data. For macOS apps, back up the app's preferences with `defaults export <bundle id> backup.plist` first, set neutral values, and restore afterwards with `defaults import`. Keys that did not exist before need `defaults delete`, because import merges.
- Use plausible, neutral content: "Monstera", "Quarterly report", "Alex". No real names, addresses, emails or company names.
- Hide other windows before capturing: `osascript -e 'tell application "System Events" to set visible of every process whose visible is true and name is not "<App>" to false'`.
- Move the mouse out of the frame, close notifications, and turn on Do Not Disturb during recordings.

## macOS

```bash
osascript -e 'tell application "System Events" to tell process "<App>"
set position of window 1 to {120, 80}
set size of window 1 to {1000, 640}
end tell'
swift <skill>/scripts/capture_window.swift <App> docs/assets/main-light.png
```

- Pick a size that the content fills. A list with six rows in a 1000×640 window leaves half of it empty; make the window shorter or add demo rows. Windows have minimum sizes, so read the real size from `capture_window.swift --list`.
- Position {120, 80} is on the main display. With several displays, a window can land on another one; check the coordinates in `--list`.
- Close other windows of the same app (Settings, sheets) before capturing the main window, or it is captured inactive. The script stops with exit code 3 when the app does not become active; hide other apps and try again.

- `capture_window.swift --list` shows every window with its owner and title. `--title` picks one window; `--shadow` keeps the macOS window shadow, which looks good on a plain background but adds a transparent border.
- Capture light and dark: switch with `osascript -e 'tell application "System Events" to tell appearance preferences to set dark mode to true'` and back. Restore the user's setting afterwards.
- A Swift package executable has no app bundle, so its window may not become active and the traffic lights stay gray. Wrap it with `python3 <skill>/scripts/wrap_app.py .build/debug/<App>`, which writes `.build/<App>.app`, keeps the preferences domain the bare executable uses, and signs it ad hoc. Start it with `open -n`, and remove the .app when you are done.

### Recording a flow

Drive the app with the keyboard or AppleScript, not the mouse, so nothing wanders through the frame. Start the recording in the background, wait a moment, run the steps with pauses, then wait for the recording to finish:

```bash
screencapture -v -V 9 -R 126,86,988,620 rec.mov &
sleep 1.5
osascript -e 'tell application "System Events" to tell process "<App>" to keystroke "f" using command down'
sleep 1
osascript -e 'tell application "System Events" to keystroke "basil"'
sleep 2
wait
python3 <skill>/scripts/make_gif.py rec.mov docs/assets/search.gif --start 0.8 --width 800
```

- Record a rectangle a few points inside the window frame, so the rounded corners and the desktop behind a translucent sidebar stay out; or crop afterwards with `make_gif.py --crop w:h:x:y` (in pixels, which are twice the points on a Retina display).
- The recording may stop a little before `-V` seconds; give the last step a second of slack.
- Select table rows with AppleScript (`set selected of row 2 of table 1 of scroll area 1 of group 1 of window 1 to true`) or with the arrow keys after focusing the table.
- For the GIF, start on a meaningful frame, keep under 20 seconds, and end on the result.
- The first capture asks for Screen Recording permission for the terminal app. The user has to grant it in System Settings; you cannot.

## iOS Simulator

```bash
xcrun simctl boot "iPhone 17 Pro"
xcrun simctl status_bar booted override --time 9:41 --batteryState charged --batteryLevel 100 --cellularBars 4 --wifiBars 3
xcrun simctl ui booted appearance light
xcrun simctl io booted screenshot --mask alpha docs/assets/ios-home-light.png
xcrun simctl io booted recordVideo --codec h264 rec.mov
```

- `--mask alpha` gives the screen's real rounded corners on a transparent background.
- The status bar override gives the familiar 9:41 and full bars. Clear it with `xcrun simctl status_bar booted clear`.
- Put 2 to 4 screenshots next to each other with `showcase.py gallery`, with short labels.

## Web

```bash
python3 <skill>/scripts/render.py http://localhost:3000 docs/assets/web-light.png --width 1440 --height 900
python3 <skill>/scripts/render.py http://localhost:3000 docs/assets/web-dark.png --width 1440 --height 900 --dark
```

Start the dev server first. For a page that needs a login, use a demo account and the browser tools, then take a screenshot of the content area.

## Terminal

```bash
python3 <skill>/scripts/term_svg.py docs/assets/cli.svg --cmd "mytool scan ./examples" --show-command "mytool scan ." --title "mytool" --theme dark
```

- Run the command in a clean directory or on example files, so the output has no local paths or user names. `--show-command` shows a shorter command than the one actually run.
- Keep it under about 25 lines. Use `--max-lines` and `--max-cols`.
- Make a light and a dark version and use `<picture>`, or pick dark, which reads well in both GitHub themes.

## Composing

```bash
python3 <skill>/scripts/showcase.py hero docs/assets/hero.png docs/assets/main-light.png --title "Plantly" --tagline "Never forget to water again." --theme both
python3 <skill>/scripts/showcase.py compare docs/assets/before-after.png before.png after.png --labels Before After
python3 <skill>/scripts/showcase.py gallery docs/assets/screens.png a.png b.png c.png --labels Today Plants Settings
python3 <skill>/scripts/showcase.py banner docs/assets/banner.png --title "Plantly" --tagline "Never forget to water again." --logo icon.png --theme both
python3 <skill>/scripts/showcase.py social docs/assets/social-preview.png docs/assets/main-light.png --title "Plantly" --tagline "Never forget to water again."
```

- If the README header already shows the name and the pitch, make the hero without `--title` and `--tagline`, so the page does not say the same thing twice. Titles in the image suit the social preview and READMEs whose header is only a banner.
- `--theme both` writes `-light` and `-dark` files for `<picture>`. For the dark one it uses the matching `-dark` screenshot when a file with the same name ends in `-dark` (main-light.png → main-dark.png), or the files given with `--dark-images`. Without them the dark version shows the light screenshot on a dark background, and the script warns.
- `social` fits the whole screenshot in the right half. `--bleed` lets it run off the right edge, which only looks intended when no text is cut.
- `gallery` and `compare` default to 1600×800. For small windows, like a Settings pane, pass a smaller canvas such as `--width 1200 --height 520`, or skip composing and show the image alone.
- The default `--scale 2` makes sharp images for Retina screens; use `--scale 1` for the social preview, which GitHub wants at 1280×640, and when size matters more than sharpness.
- `--keep-html` writes the HTML so you can adjust the layout by hand and render it again with `render.py`.
- After composing, open the PNG and look at it. Titles must not wrap awkwardly; screenshots must not be cut off in a way that looks like a mistake.

## In the README

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.png">
    <img src="docs/assets/hero-light.png" width="860" alt="Plantly's main window with the list of plants and when each needs water">
  </picture>
</p>
```

- Set `width` (about 760 to 900 for a hero, 380 to 440 per image in a pair) so Retina images do not show at double size.
- For GIFs, link the file relatively like an image. Videos only play inline when uploaded through GitHub's web editor, which the user has to do.
- Compress PNGs if they are large: `pngquant --quality 70-90` or `oxipng` if installed. Without them, render at `--scale 1.5`. Never ship a 6 MB PNG of a mostly flat window; `check_readme.py` warns above 3 MB per image and 8 MB per page.
