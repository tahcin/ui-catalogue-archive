# media/

Every image and video file, about 14.5 GB.

```
media/
  designs/<id>/   one folder per design (5,627)
    meta.json       the design's full record: title, tags, creator, source, file paths
    *.webp          image, or poster frame for a video
    *.mp4 / *.webm  video, if it is one
  apps/<id>/      one folder per app (192)
    meta.json       app name, platform and every screen with its caption
    *.webp          screens
  creators/       creator avatars
```

Folder names are opaque IDs: read `meta.json` to know what's inside, or search [`data/`](../data/README.md) first and follow the paths it gives.

Everything here belongs to its credited creator or to the company that makes the app.
