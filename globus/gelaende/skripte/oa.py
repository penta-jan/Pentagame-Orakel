from PIL import Image;import json,math
i=Image.open('/home/claude/globus/vegetation.jpg');P=json.load(open('/tmp/g/sandmeer_P.json'));c=Image.new('RGB',(1500,1000));W,H=i.size
for n,k in enumerate(['1','15','17','28','34']):
    x,y,z=P[k];u=(math.atan2(y,x)/2/math.pi+.5)*W;v=(.5-math.asin(z)/math.pi)*H;r=75;c.paste(i.crop((int(u-r),int(v-r),int(u+r),int(v+r))).resize((495,495),3),((n%3)*500,(n//3)*500))
c.save('/tmp/oa.png')
