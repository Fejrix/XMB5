// Off-console preview: renders the real XMB5 native bundle with a DOM shim, to HTML.
const fs = require('fs'), React = require('react'), RDS = require('react-dom/server');
const path = require('path'), ICONS = path.resolve(__dirname, '../../theme/particles');
const [bundlePath, outPath, mode, ci, sel] = process.argv.slice(2);
const val = (x) => (x && typeof x === 'object' && x.__get) ? x.__get() : x;
function lin(x, c) {
  const i = c.inputRange, o = c.outputRange, n = i.length, ex = c.extrapolate || 'extend';
  const el = c.extrapolateLeft || ex, er = c.extrapolateRight || ex;
  if (x < i[0]) { if (el === 'clamp') return o[0]; return o[0] + (o[1] - o[0]) * (x - i[0]) / (i[1] - i[0]); }
  if (x > i[n - 1]) { if (er === 'clamp') return o[n - 1]; return o[n - 1] + (o[n - 1] - o[n - 2]) * (x - i[n - 1]) / (i[n - 1] - i[n - 2]); }
  let k = 1; while (k < n - 1 && x > i[k]) k++;
  const a = i[k - 1], b = i[k]; return b === a ? o[k] : o[k - 1] + (o[k] - o[k - 1]) * (x - a) / (b - a);
}
const node = (get) => ({ __get: get, interpolate: (c) => node(() => lin(get(), c)) });
function AValue(v) { let x = v; const n = node(() => x); n.setValue = (y) => { x = y; }; n.stopAnimation = (cb) => cb && cb(x); n.addListener = () => 0; n.removeListener = () => {}; n.removeAllListeners = () => {}; n.setOffset = () => {}; n.flattenOffset = () => {}; n._value = v; return n; }
const anim = (v, cfg) => ({ start: (cb) => { if (v && v.setValue && cfg && 'toValue' in cfg) v.setValue(val(cfg.toValue)); cb && cb({ finished: true }); }, stop() {} });
function css(st) {
  st = [].concat(st || []).reduce((a, b) => Object.assign(a, b || {}), {});
  const o = { boxSizing: 'border-box' }, tf = [];
  for (const [k, v0] of Object.entries(st)) {
    if (k === 'transform') { for (const t of v0 || []) for (const [tk, tv] of Object.entries(t)) { const v = val(tv); tf.push(/translate/.test(tk) ? `${tk}(${v}px)` : /rotate/.test(tk) ? `${tk}(${v})` : `${tk}(${v})`); } continue; }
    if (k === 'textShadowColor' || k === 'textShadowRadius' || k === 'textShadowOffset') continue;
    let v = val(v0);
    if (k === 'flexDirection' || k === 'alignItems' || k === 'justifyContent') { o.display = 'flex'; }
    if (k === 'fontFamily') { o.fontFamily = 'PSPFont, "DejaVu Sans", sans-serif'; continue; }
    if (k === 'borderWidth') { o.borderStyle = 'solid'; }
    if (k === 'resizeMode') continue;
    o[k] = (k === 'lineHeight' && typeof v === 'number') ? v + 'px' : v;
  }
  if (st.textShadowColor) { const off = st.textShadowOffset || { width: 0, height: 0 }; o.textShadow = `${off.width}px ${off.height}px ${st.textShadowRadius || 0}px ${st.textShadowColor}`; }
  if (tf.length) o.transform = tf.join(' ');
  if (o.position === undefined) o.position = 'relative';
  return o;
}
const mk = (tag) => function C(p) { const { style, children, source, numberOfLines, resizeMode } = p;
  if (tag === 'img') { const s = css(style); s.objectFit = resizeMode === 'stretch' ? 'fill' : resizeMode === 'cover' ? 'cover' : 'contain'; s.display = 'block'; const uri = source && source.uri || ''; return React.createElement('img', { style: s, src: map(uri) }); }
  const s = css(style); if (tag === 'text') { s.whiteSpace = 'nowrap'; s.display = 'block'; }
  if (typeof s.opacity === 'number' && !(s.opacity > 0.003)) return null;
  return React.createElement('div', { style: s }, children); };
function map(uri) { const m = /XMBUI\/(.*)\.png$/.exec(uri) || /^([a-z_0-9]+)$/.exec(uri); if (m) { const f = ICONS + '/' + m[1] + '.png'; return fs.existsSync(f) ? 'file://' + f : 'file://' + ICONS + '/psp_item_generic.png'; } return uri.replace('file://', ''); }
const View = mk('div'), Text = mk('text'), Image = mk('img');
const rn = { View, Text, Image, Animated: { View, Text, Image, Value: AValue, add: (a, b) => node(() => val(a) + val(b)), multiply: (a, b) => node(() => val(a) * val(b)), timing: anim, spring: anim, loop: () => ({ start() {}, stop() {} }), sequence: () => ({ start() {} }), parallel: () => ({ start() {} }), delay: () => ({ start() {} }) }, Easing: {} };
const React2 = Object.assign({}, React, { useEffect: () => {}, useLayoutEffect: () => {} });
globalThis.setTimeout = globalThis.setTimeout;
eval(fs.readFileSync(bundlePath, 'utf8') + '\n;globalThis.ztXmbNative=ztXmbNative;');
const X = globalThis.ztXmbNative.create({ React: React2, rn, log: () => {}, psp: mode === 'psp' || mode === 'icons', pspFull: mode === 'psp', glow: 'native', noPulse: true, assetUri: (n) => 'file:///x/XMBUI/' + n + '.png', playedLabel: () => '' });
const it = (name, icon, sub) => ({ name, kind: 'web-menu', iconAsset: icon, subtitle: sub });
const cats = [
  { id: 'settings', name: 'Settings', asset: 'psp_cat_settings', items: [it('System Settings', 'xmbweb_xmb_icon_012', 'Adjusts settings for this system.'), it('Theme Settings', 'xmbweb_xmb_icon_023'), it('Date and Time Settings', 'xmbweb_xmb_icon_014'), it('PS5 XMB Controls', 'xmbweb_xmb_icon_054')] },
  { id: 'photo', name: 'Photo', asset: 'psp_cat_photo', items: [it('Memory Stick\u2122', 'psp_item_ms', 'Free Space   3824 MB'), it('Slideshow', 'psp_item_slideshow')] },
  { id: 'music', name: 'Music', asset: 'psp_cat_music', items: [it('Memory Stick\u2122', 'psp_item_ms')] },
  { id: 'video', name: 'Video', asset: 'psp_cat_video', items: [it('UMD\u2122', 'psp_item_generic')] },
  { id: 'game', name: 'Game', asset: 'psp_cat_game', items: [it('Memory Stick\u2122', 'psp_item_ms'), it('Saved Data Utility', 'psp_item_generic'), it('Game Sharing', 'psp_item_generic')] },
  { id: 'network', name: 'Network', asset: 'psp_cat_network', items: [it('Internet Browser', 'psp_item_generic')] },
  { id: 'psn', name: 'PlayStation Network', asset: 'psp_cat_psn', items: [it('PlayStation Store', 'psp_item_generic')] }
];
const c0 = ci === undefined ? 1 : +ci;
const model = { speed: 1, motion: 'ps3', startDelay: 0, dwell: 0, ci: c0, sel: cats.map((c, i) => i === c0 ? (+sel || 0) : 0), cats: cats.map((c) => ({ id: c.id, name: c.name, asset: c.asset, getItems: () => c.items })), stack: [], opt: [], info: null };
const now = new Date(2026, 10, 18, 19, 36);
const html = RDS.renderToStaticMarkup(React.createElement(X.View, { model, now, background: null }));
fs.writeFileSync(outPath, `<!doctype html><html><head><style>@font-face{font-family:PSPFont;src:local("DejaVu Sans")}body{margin:0;width:1920px;height:1080px;overflow:hidden;background:url(file://${ICONS}/psp_wave_a.png) 0 300px/2880px 720px no-repeat,url(file://${ICONS}/psp_wave_b.png) -900px 300px/2880px 720px no-repeat,url(file://${ICONS}/psp_bg_${process.env.MONTH || '11'}.png) 0 0/100% 100% no-repeat}#r{position:absolute;left:0;top:0;width:1920px;height:1080px}</style></head><body><div id="r">${html}</div></body></html>`);
console.log('ok', html.length);
