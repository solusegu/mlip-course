import glob,sys
from PIL import Image, ImageDraw
fs=sorted(glob.glob('render/s-*.jpg'))
per=int(sys.argv[1]) if len(sys.argv)>1 else 16; cols=4
for k in range(0,len(fs),per):
    ims=[Image.open(f) for f in fs[k:k+per]]
    w,h=ims[0].size; rows=(len(ims)+cols-1)//cols
    out=Image.new('RGB',(cols*(w+8),rows*(h+22)),'white'); d=ImageDraw.Draw(out)
    for j,im in enumerate(ims):
        x=(j%cols)*(w+8); y=(j//cols)*(h+22); out.paste(im,(x,y+18)); d.rectangle([x,y+18,x+w-1,y+18+h-1],outline='#999')
        d.text((x+2,y+2),str(k+j+1),fill='black')
    out.save(f'render/sheet-{k//per+1:02d}.png')
print(len(fs), w, h)
