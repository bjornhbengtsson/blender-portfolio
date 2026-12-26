import numpy as np,cv2,onnxruntime as ort,pickle,time,sys
full=cv2.imread('p4k.png')[:,:,::-1]  # 4200 wide; coords given in 2100 space
E=ort.InferenceSession('sam_vit_l_0b3195.quantized.encoder.onnx');D=ort.InferenceSession('sam_vit_l_0b3195.quantized.decoder.onnx')
print([(i.name,i.shape) for i in E.get_inputs()],[(i.name,i.shape) for i in D.get_inputs()])
crops=dict(full=(0,0,2100,1260),A=(560,560,1340,1120),B=(1220,660,2100,1210),L=(60,0,660,1100))
emb={}
for k,(x0,y0,x1,y1) in crops.items():
    im=full[y0*2:y1*2,x0*2:x1*2]; s=1024/max(im.shape[:2]); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(np.float32)
    im=(im-[123.675,116.28,103.53])/[58.395,57.12,57.375]; p=np.zeros((1,3,1024,1024),np.float32); p[0,:,:im.shape[0],:im.shape[1]]=im.transpose(2,0,1)
    t=time.time(); emb[k]=(E.run(None,{E.get_inputs()[0].name:p})[0],s/ .5); print(k,time.time()-t)
O={ # name: crop, box, positives, negatives
'shepherd':('L',(130,45,560,1062),[(370,130),(330,400),(300,850),(465,900)],[(560,350),(60,600),(600,700)]),
'footL':('L',(222,985,345,1062),[(262,1030),(300,1040)],[(300,960)]),'footR':('L',(385,985,500,1048),[(410,1020),(455,1015)],[(440,960)]),
'staff':('L',(518,296,582,592),[(558,360),(535,540)],[]),
'bluerock':('full',(305,975,948,1260),[(600,1150),(480,1220)],[(850,1050)]),
's1':('A',(605,680,860,905),[(720,790)],[]),'s2':('A',(812,628,935,745),[(860,690)],[]),'s3':('A',(900,603,1048,690),[(930,640),(1010,645)],[]),
's4':('A',(1072,620,1147,668),[(1110,645)],[]),'s5':('A',(885,680,1030,812),[(960,755),(930,740)],[]),'s5b':('A',(1000,670,1082,738),[(1045,705)],[]),
's6':('A',(1085,668,1200,775),[(1135,705)],[]),'s7':('A',(1180,695,1298,792),[(1240,750)],[]),'s8':('A',(1000,735,1158,812),[(1060,775)],[]),
's9':('A',(772,812,1040,1065),[(900,920),(880,860)],[(1150,900)]),'s10':('A',(1005,780,1328,1090),[(1170,930),(1100,850)],[(880,900)]),
's11':('B',(1260,725,1450,850),[(1330,770),(1425,760)],[(1400,870)]),'s12':('B',(1323,790,1484,990),[(1390,870)],[]),
's13':('B',(1445,748,1550,800),[(1475,770)],[]),'s13b':('B',(1478,780,1588,850),[(1530,820)],[]),'s13c':('B',(1575,780,1616,860),[(1595,810)],[]),
's14':('B',(1478,843,1618,908),[(1540,880)],[]),'s15':('full',(1300,888,1702,1192),[(1560,1000),(1380,1120)],[]),
's16':('B',(1610,808,1715,920),[(1690,860),(1645,840)],[]),'s17':('B',(1712,815,1782,880),[(1740,850)],[]),'s18':('B',(1740,838,1870,895),[(1820,865)],[]),
's19':('B',(1860,835,2015,900),[(1920,865),(1980,880)],[]),'s20':('B',(1712,878,2000,1035),[(1860,960),(1745,945),(1970,940)],[]),'s21':('B',(1955,956,2088,1145),[(2020,1010),(2030,1060)],[]),
}
M={}
for n,(c,b,P,N) in O.items():
    x0,y0,x1,y1=crops[c]; e,s2=emb[c]; s=s2*.5*2  # px in 2100 -> 1024 input
    f=lambda p:((p[0]-x0)*s,(p[1]-y0)*s)
    pts=[f(p) for p in P+N]+[f(b[:2]),f(b[2:])]; lab=[1]*len(P)+[0]*len(N)+[2,3]
    H,W=(y1-y0)*2,(x1-x0)*2
    r=D.run(None,{'image_embeddings':e,'point_coords':np.array([pts],np.float32),'point_labels':np.array([lab],np.float32),'mask_input':np.zeros((1,1,256,256),np.float32),'has_mask_input':np.zeros(1,np.float32),'orig_im_size':np.array([H,W],np.float32)})
    m,iou=r[0][0],r[1][0]; i=iou.argmax(); g=np.zeros((2520,4200),np.uint8); g[y0*2:y1*2,x0*2:x1*2]=(m[i]>0)*255
    M[n]=g; print(n,iou.round(2),g.mean().round(2))
np.savez_compressed('masks.npz',**M)
v=full.copy(); rng=np.random.RandomState(3)
for n,g in M.items():
    c=rng.randint(60,255,3); v[g>0]=(v[g>0]*.55+c*.45).astype(np.uint8); cs,_=cv2.findContours(g,0,1); cv2.drawContours(v,cs,-1,(255,255,255),2)
    ys,xs=np.nonzero(g); cv2.putText(v,n,(int(xs.mean())-20,int(ys.mean())),0,1,(0,0,0),3)
cv2.imwrite('segv.jpg',cv2.resize(v,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[:,:,::-1])
