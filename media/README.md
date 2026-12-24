# Help video

Place the Citadel Engine tutorial here as `help-video.mp4` (H.264 + AAC, or
`help-video.webm` for VP9). It is served at `/media/help-video.mp4`.

The app streams this file over HTTP byte-range requests, so it plays without
being fully downloaded first. If neither file is present the Help video button is
hidden automatically; nothing breaks.

Recommended encoding for a small, widely-compatible file:

    ffmpeg -i input.mov -c:v libx264 -profile:v high -pix_fmt yuv420p \
           -crf 23 -preset slow -c:a aac -b:a 128k -movflags +faststart \
           -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" help-video.mp4
