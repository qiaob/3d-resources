// 用 Khronos 官方校验器检查 GLB。用法：npm install --no-save gltf-validator@2.0.0-dev.3.10 && node tools/validate_glb.cjs [文件...]
const validator = require('gltf-validator'), fs = require('fs'), path = require('path');
const ci = process.env.GITHUB_ACTIONS === 'true';
const walk = d => !fs.existsSync(d) ? [] : fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : /\.glb$/i.test(e.name) ? [path.join(d, e.name)] : []);
(async () => {
  const files = process.argv.length > 2 ? process.argv.slice(2) : [...walk('game'), ...walk('print')];
  let bad = 0;
  for (const f of files) {
    let msgs;
    try { msgs = (await validator.validateBytes(new Uint8Array(fs.readFileSync(f)))).issues.messages.filter(m => m.severity === 0); }
    catch (e) { msgs = [{ code: 'UNREADABLE', message: String(e) }]; }
    if (!msgs.length) continue;
    bad++;
    const text = [...new Map(msgs.map(m => [m.code, `${m.code}: ${m.message}`])).values()].slice(0, 5).join(' | ');
    console.log(ci ? `::error file=${f}::${text}` : `错误  ${f}：${text}`);
  }
  console.log(`校验了 ${files.length} 个 GLB，${bad} 个有错误`);
  process.exit(bad ? 1 : 0);
})();
