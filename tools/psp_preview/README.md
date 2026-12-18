# PSP mode preview (off-console)

Renders the real XMB renderer (`xmb_patch/xmb_native_bundle.js`) to HTML with a tiny
React Native -> DOM shim, so layout changes can be checked on a PC before building the ELF.
It is a layout preview only: no animations, no wave video, PC font instead of the PS5 one.

```bash
cd tools/psp_preview && npm i react@18 react-dom@18
node render.js ../../xmb_patch/xmb_native_bundle.js out.html psp 1 0   # mode psp|ps3, category index, item index
google-chrome --headless=new --window-size=1920,1080 --screenshot=shot.png "file://$PWD/out.html"
```
