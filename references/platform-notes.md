# Platform Notes

## Windows (win32)

- Shell is PowerShell. Use `python` (not `python3`); quote paths with spaces.
- Scratch files: `$env:TEMP`, not `/tmp`.
- Chrome: `C:\Program Files\Google\Chrome\Application\chrome.exe`
- Edge: `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`
- Fonts: `Get-ChildItem C:\Windows\Fonts | Select-Object -ExpandProperty Name`
- Reliable faces: Segoe UI, Arial, Georgia, Cambria, Consolas, Impact, Bahnschrift,
  Palatino Linotype, Franklin Gothic Medium, Trebuchet MS.

```powershell
$Skill = "<skill-dir>"
python "$Skill\scripts\render_html.py" --html .\poster.html --out .\poster.png --width 1080 --height 1350
python "$Skill\scripts\qa_check.py" --html .\poster.html --width 1080 --height 1350 --out .\poster.png
```

## macOS

- `python3`; Homebrew ffmpeg (`brew install ffmpeg`).
- Chrome: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
- Fonts: `/System/Library/Fonts`, `/Library/Fonts`. Helvetica Neue, SF Pro, Georgia, Menlo.
- Use `--browser-path` if the channel lookup fails.

## Linux

- `python3`; `apt install ffmpeg` or equivalent.
- Chrome/Chromium: `google-chrome`, `chromium`, `chromium-browser`.
- Fonts: `fc-list`. DejaVu Sans, Liberation Sans, Noto Sans are usually present.
- Headless servers need the usual Chrome deps (`libnss3`, `libatk`, `libgbm`, ...). If Chrome will
  not start, run `python -m playwright install --with-deps chromium` (ask the user first).

## Cross-platform determinism

The renderer launches Chromium with:

```
--force-color-profile=srgb --font-render-hinting=none --disable-lcd-text --hide-scrollbars
--enable-unsafe-swiftshader --disable-background-timer-throttling
```

These keep colours and text metrics stable across machines. Remaining differences:

- **Fonts** differ between OSes. A scene using "Segoe UI" falls back to a different face on Linux.
  For cross-platform output, ship the font file and load it with `@font-face`.
- **WebGL** output can differ slightly between GPU drivers. Prefer Canvas 2D for pixel-exact work.
- **JPEG intermediates** are lossy; use `--frame-format png` when pixel-exact frames matter.

## Paths in scenes

- Use relative paths for assets next to the HTML (`src="logo.png"`).
- `/__skill__/components/...` and `/__skill__/styles/...` resolve to the skill's `assets/` folder.
- Absolute paths break when the folder moves — avoid them in delivered sources.

## Shell quoting

- PowerShell: backtick `` ` `` for line continuation; single quotes for literal paths.
- bash/zsh: backslash `\` for line continuation; quote paths with spaces.
