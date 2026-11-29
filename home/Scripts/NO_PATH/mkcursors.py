#!/usr/bin/env python3
import json, os, shutil, subprocess, sys, tempfile

SIZES = (22, 24, 32, 48, 64, 96)

ALIASES = {
	'all-resize': ('fleur',),
	'crosshair': ('cross', 'cross_reverse', 'diamond_cross', 'tcross'),
	'context-menu': ('dnd-ask',),
	'default': ('arrow', 'dnd-move', 'left_ptr', 'top_left_arrow', 'move'),
	'e-resize': ('right_side',),
	'ew-resize': ('sb_h_double_arrow',),
	'grab': ('hand1',),
	'help': ('question_arrow',),
	'n-resize': ('top_side',),
	'ne-resize': ('top_right_corner',),
	'nesw-resize': ('fd_double_arrow',),
	'ns-resize': ('sb_v_double_arrow',),
	'nw-resize': ('top_left_corner',),
	'nwse-resize': ('bd_double_arrow',),
	'pointer': ('hand2',),
	's-resize': ('bottom_side',),
	'se-resize': ('bottom_right_corner',),
	'sw-resize': ('bottom_left_corner',),
	'text': ('xterm',),
	'w-resize': ('left_side',),
	'wait': ('watch',),
}

def link(dir, target, name):
	path = os.path.join(dir, name)
	if not os.path.lexists(path):
		os.symlink(target, path)

def build(src, dst, tmp, shape):
	sdir = os.path.join(src, shape)
	with open(os.path.join(sdir, 'metadata.json')) as f:
		frames = json.load(f)

	cfg = []
	for size in SIZES:
		for i, fr in enumerate(frames):
			nom = fr['nominal_size']
			png = os.path.join(tmp, f'{shape}-{size}-{i}.png')
			subprocess.run(('rsvg-convert', '-z', str(size / nom), '-o', png,
					os.path.join(sdir, fr['filename'])), check=True)
			x = round(fr['hotspot_x'] * size / nom)
			y = round(fr['hotspot_y'] * size / nom)
			cfg.append(f'{size} {x} {y} {png} {fr.get("delay", 0)}')

	cfgpath = os.path.join(tmp, shape + '.in')
	with open(cfgpath, 'w') as f:
		f.write('\n'.join(cfg) + '\n')
	subprocess.run(('xcursorgen', cfgpath, os.path.join(dst, 'cursors', shape)), check=True)

def main():
	if len(sys.argv) != 3:
		sys.exit('usage: mkcursors.py <cursors_scalable dir> <theme dir>')
	src, dst = sys.argv[1], sys.argv[2]
	for tool in ('rsvg-convert', 'xcursorgen'):
		if not shutil.which(tool):
			sys.exit(f'{tool} not found')
	if os.path.lexists(dst):
		sys.exit(f'{dst} exists')
	scal = os.path.join(dst, 'cursors_scalable')
	curs = os.path.join(dst, 'cursors')
	os.makedirs(curs)
	subprocess.run(('cp', '-a', src, scal), check=True)

	shapes = sorted(e.name for e in os.scandir(src) if e.is_dir(follow_symlinks=False))
	with tempfile.TemporaryDirectory() as tmp:
		for shape in shapes:
			build(src, dst, tmp, shape)

	for e in os.scandir(src):
		if e.is_symlink():
			link(curs, os.readlink(e.path), e.name)
	for target, names in ALIASES.items():
		if not os.path.isdir(os.path.join(scal, target)):
			continue
		for name in names:
			link(curs, target, name)
			link(scal, target, name)

	with open(os.path.join(dst, 'index.theme'), 'w') as f:
		f.write('[Icon Theme]\nName=Adwaita SVG\nInherits=Adwaita\n')

if __name__ == '__main__':
	main()
