const fs = require('fs');
const path = require('path');

const SOUNDS_DIR = path.join(__dirname, 'sounds');
const NOTES = [
  'C4','Db4','D4','Eb4','E4','F4','Gb4','G4','Ab4','A4','Bb4','B4',
  'C5','Db5','D5','Eb5','E5','F5','Gb5','G5','Ab5','A5','Bb5','B5'
];

// Encode all samples to base64
const samplesLines = NOTES.map(n => {
  const filePath = path.join(SOUNDS_DIR, `${n}.mp3`);
  const b64 = fs.readFileSync(filePath).toString('base64');
  return `      "${n}": "${b64}"`;
});
const samplesJs = samplesLines.join(',\n');

// Read template
const template = fs.readFileSync(path.join(__dirname, 'template.html'), 'utf-8');
const html = template.replace('__SAMPLES_PLACEHOLDER__', samplesJs);

fs.writeFileSync(path.join(__dirname, 'index.html'), html, 'utf-8');
const size = fs.statSync(path.join(__dirname, 'index.html')).size;
console.log(`index.html generated: ${(size / 1024).toFixed(0)} KB`);
