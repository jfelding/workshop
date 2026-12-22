import cadquery as cq, parts as pt, csv, os, sys
pt.build(); a = cq.Assembly(name='Madpakke')
rows = []
for n, (g, c, s) in pt.PARTS.items():
    a.add(s, name=n.replace(' ', '_'), color=cq.Color(*[x/255 for x in bytes.fromhex(pt.COL[c])]))
    b = s.BoundingBox(); rows.append([n, g, round(b.xlen, 1), round(b.ylen, 1), round(b.zlen, 1)])
a.export(sys.argv[1]+'/machine.step')
w = csv.writer(open(sys.argv[1]+'/parts.csv', 'w', newline='')); w.writerow(['part', 'moves with', 'x mm', 'y mm', 'z mm']); w.writerows(rows)
