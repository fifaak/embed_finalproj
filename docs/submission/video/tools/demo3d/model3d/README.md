# 3D model camera moves (S02, S04, S05–S08, S21)

Frame-exact recordings of `3d-model/sleepguardian-3d.html` with a virtual clock (no dropped frames under SwiftShader).

1. `npm pack three@0.147.0 && tar xzf three-0.147.0.tgz` (the page loads three from jsDelivr; point it at `package/`).
2. Make `rec.html`: copy the model, replace `https://cdn.jsdelivr.net/npm/three@0.147.0/` with `package/`, hide `.top/.panel/.hud.log/.hint/#toast`,
   and after `camera.position.copy(fitPos(VIEWS.room)); ...` add
   `window.__sg={camera,controls,setToggle,S,pivot,pca,comps,THREE,VIEWS};` (the optional PCA9685 is hidden while recording).
3. `node rec.js A.json clips/` (B.json, C.json likewise) → JPEG frames → `ffmpeg -framerate 30 -i clips/S05/f%04d.jpg -crf 16 S05.mp4`.
4. S04/S21 are slide Ken-Burns + 3D cross-fades (`assemble_video.kb_filter`), saved to `footage/`.

Keyframes are spherical around a target: `{t, tgt:[x,y,z], r, az, el}`, smoothstep between keys.
