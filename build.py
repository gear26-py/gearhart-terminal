"""Build a portable single-file app from auditable source modules."""
from pathlib import Path
root = Path(__file__).resolve().parent
src = root / 'src'
html = (src / 'market-template.html').read_text()
html = html.replace('AI Bottleneck | Market Terminal', 'Gearhart Terminal | Financial Research')
html = html.replace('Personal market monitor', 'Open-source financial research / v0.3.0')
html = html.replace('<h1>AI Bottleneck Terminal</h1>', '<h1>Gearhart Terminal</h1>')
html = html.replace('</style>', (src / 'panels.css').read_text() + '\n</style>', 1)
html = html.replace('<main id="main">', '<main id="main">\n' + (src / 'panels.html').read_text() + '\n<section id="gt-market">', 1)
html = html.replace('</main>', '</section>\n</main>', 1)
html = html.replace('</body>', '<script>\n' + (src / 'finance.js').read_text() + '\n</script>\n<script>\n' + (src / 'financials.js').read_text() + '\n</script>\n<script>\n' + (src / 'app.js').read_text() + '\n</script>\n</body>', 1)
(root / 'index.html').write_text(html)
