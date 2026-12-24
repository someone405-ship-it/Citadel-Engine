# Media

## Cinematic startup video

Place your intro file here as:

```
app_ui/media/citadel-cinematic-intro.mp4
```

When present, `CitadelEngine.vbs` / `launch_desktop.py` plays it fullscreen on open, then shows the main UI.

- Click or press **Esc** / **Enter** / **Space** to skip.
- Set `localStorage.citadel.skipStartup = "1"` in the browser console to always skip.
- Respects `prefers-reduced-motion`.

The compressed reference intro used in development is ~430 KB H.264 (16s, black/gray circuit castle).
