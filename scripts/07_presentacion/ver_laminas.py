"""Junta varias láminas del PDF en una imagen, para revisarlas. Uso: python ver_laminas.py inicio fin columnas ancho salida.png (por ejemplo, 1 14 2 900)"""
import sys; sys.path.insert(0,'.herramientas/py')
import pymupdf; from PIL import Image
a,b,c,w=map(int,sys.argv[1:5]); d=pymupdf.open('outputs/fase7/Presentacion_Cafe_Veracruz.pdf'); print(len(d))
ims=[]
for i in range(a-1,min(b,len(d))):
    p=d[i].get_pixmap(matrix=pymupdf.Matrix(w/d[i].rect.width,w/d[i].rect.width)); ims.append(Image.frombytes('RGB',(p.width,p.height),p.samples))
h=ims[0].height; f=-(-len(ims)//c); o=Image.new('RGB',(c*w+(c-1)*8,f*h+(f-1)*8),'#888')
for i,m in enumerate(ims): o.paste(m,((i%c)*(w+8),(i//c)*(h+8)))
o.save(sys.argv[5])
