// node dump_frames.js ../../theme/theme.js $WORK/frames.json : the keyframes the theme computes from psp_noir_wave_model.json
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
const a = s.indexOf('  var XMB_PSP_NOIR = '), b = s.indexOf('  function XmbPspNoirWave()');
const code = s.slice(a, b).replace(/function xmbPspWaveValue[\s\S]*?\n  }\n/, '');
const F = new Function('xmbHome', 'T', 'log', code + '; return xmbPspNoirFrames();')({}, {}, console.log);
fs.writeFileSync(process.argv[3], JSON.stringify({sw: F.sw, S: F.map(x => ({s: x.s, p: x.p.map(P => ({y: P.y, r: P.r.map(parseFloat), o: P.o}))}))}));
