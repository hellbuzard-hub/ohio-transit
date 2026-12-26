// Prints every name and sentence on the three new models, read the same way work/lead/scene_words.js reads the others. Run: node work/model3d-china/words.js
'use strict';
const fs = require('fs'), path = require('path'), s = fs.readFileSync(path.join(__dirname, 'scenes-china.js'), 'utf8');
for (const part of s.split(/\nSCENES\./).slice(1)) {
  const key = part.match(/^\w+/)[0], g = k => (part.match(new RegExp(`${k}: '((?:[^'\\\\]|\\\\.)*)'`)) || [])[1]; console.log(`\n## ${key}: ${g('name')} | ${g('title')} | ${g('note')}`);
  for (const m of part.matchAll(/tag\('((?:[^'\\]|\\.)*)',.*?(?:'((?:[^'\\]|\\.)*)')?(?:, ?[\d.]+|, ?'\w+')?\);/g)) console.log(`- ${m[1]}: ${m[2] || ''}`);
}
