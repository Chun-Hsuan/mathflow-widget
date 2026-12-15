// Render TeX to HTML with KaTeX. stdin: JSON array of TeX strings. stdout: JSON array of
// {html} or {error}. Used by build_notes.py so the phone only has to show finished HTML.
const katex = require('./katex.js');
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', d => (input += d));
process.stdin.on('end', () => {
  const out = JSON.parse(input).map(tex => {
    try {
      return { html: katex.renderToString(tex, { throwOnError: true, output: 'html', strict: 'ignore' }) };
    } catch (e) {
      return { error: String(e.message || e) };
    }
  });
  process.stdout.write(JSON.stringify(out));
});
