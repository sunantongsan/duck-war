// Package the exact client simulation inside the Functions deployment directory.
const fs = require('node:fs');
const path = require('node:path');
const root = path.join(__dirname, '..');
const dest = path.join(root, 'functions/engine');
fs.mkdirSync(dest, {recursive:true});
for (const file of ['02-data.js','03-home.js','04-battle.js']) {
  fs.copyFileSync(path.join(root,'src',file), path.join(dest,file));
}
