"""층 그림을 docs/images/layers.png 로. python3 route/poured.py <폴더> 다음에 python3 route/layers.py <폴더>"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rt
from PIL import Image,ImageDraw,ImageFont
W=sys.argv[1]+'/'; O=rt.K.ROOT+'/docs/images/layers.png'; F=rt.K.font(20)
w,h=960,round(960*rt.H2/rt.W2); os.makedirs(os.path.dirname(O),exist_ok=True); im=Image.new('RGB',(2*w+30,(rt.K.NL//2)*(h+36)+6),(24,26,30)); d=ImageDraw.Draw(im)
for i,(l,t) in enumerate(((1,'L1 부품, 신호, 전원'),(15,'L2 GND (끊지 않음)'),(16,'L3 전원 영역 (나머지는 GND)'),(17,'L4 GND (또는 느린 신호)'),(18,'L5 GND (끊지 않음)'),(2,f'L{rt.K.NL} 신호 일부, GND')) if rt.K.NL>2 else ((1,'윗면 부품, 신호, 전원'),(2,'아랫면 GND, 짧은 신호'))):
    if l not in rt.K.CU: continue
    i=rt.K.CU.index(l); x,y=10+(i%2)*(w+10),6+(i//2)*(h+36); d.text((x,y),t,font=F,fill=(230,230,230)); im.paste(Image.open(W+f'pour_{l}.png').resize((w,h),Image.LANCZOS),(x,y+30))
im.save(O,optimize=True)
