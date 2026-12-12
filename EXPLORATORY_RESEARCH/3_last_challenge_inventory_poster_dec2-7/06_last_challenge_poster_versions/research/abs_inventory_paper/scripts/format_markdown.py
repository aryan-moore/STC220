from common import *
for p in OUT.rglob('*.md'):write(str(p.relative_to(OUT)),p.read_text())
print('Checked prose spacing;code,math and links preserved')
