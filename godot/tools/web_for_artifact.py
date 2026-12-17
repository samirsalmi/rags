"""Repack a Godot web export so it can be published as a claude.ai artifact.

The artifact host does not serve .pck files, so the game data goes alongside
as base64 text (index.pck.txt) and index.html decodes it before the engine
asks for it. Run after exporting the "Web" preset:

    python godot/tools/web_for_artifact.py build/web build/artifact
"""
import base64, shutil, sys
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for f in src.iterdir():
    if f.suffix != '.pck':
        shutil.copy(f, dst / f.name)
(dst / 'index.pck.txt').write_text(base64.b64encode((src / 'index.pck').read_bytes()).decode())

html = (dst / 'index.html').read_text()
hook = """const engine = new Engine(GODOT_CONFIG);
{
	// Game data comes as base64 text, because the host will not serve .pck files.
	const preload = engine.preloadFile.bind(engine);
	engine.preloadFile = function (file, path) {
		if (file !== 'index.pck') return preload(file, path);
		return fetch('index.pck.txt').then((r) => r.text()).then((t) => {
			const bin = atob(t.trim());
			const buf = new Uint8Array(bin.length);
			for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
			return preload(buf.buffer, 'index.pck');
		});
	};
}"""
assert 'const engine = new Engine(GODOT_CONFIG);' in html
(dst / 'index.html').write_text(html.replace('const engine = new Engine(GODOT_CONFIG);', hook, 1))
print('ok', sorted(p.name for p in dst.iterdir()))
