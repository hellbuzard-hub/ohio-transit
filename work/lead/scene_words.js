// Prints every name and sentence on the 3D models, so they can be checked against the sheet. Run: node work/lead/scene_words.js
'use strict';
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..', '..', 'web'), src = ['scenes.js', 'scenes-line.js', 'scenes-plants.js', 'scenes-more.js', 'scenes-ohio.js'].map(f => [f, fs.readFileSync(path.join(root, f), 'utf8')]);
for (const [f, s] of src) for (const part of s.split(/\nSCENES\./).slice(1)) {
  const key = part.match(/^\w+/)[0], g = k => (part.match(new RegExp(`${k}: '((?:[^'\\\\]|\\\\.)*)'`)) || [])[1]; console.log(`\n## ${key} (${f}): ${g('name')} | ${g('title')} | ${g('note')}`);
  for (const m of part.matchAll(/tag\('((?:[^'\\]|\\.)*)',.*?(?:'((?:[^'\\]|\\.)*)')?(?:, ?[\d.]+|, ?'\w+')?\);/g)) console.log(`- ${m[1]}: ${m[2] || ''}`);
}
