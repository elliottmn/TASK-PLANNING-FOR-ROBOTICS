import os
RES=0.05
X0,Y0,X1,Y1=-1.0,-1.0,10.0,13.0   # map area in metres
W=int((X1-X0)/RES); H=int((Y1-Y0)/RES)
boxes=[
(0,0,3.5,0.8),
(3.7,0,6.3,0.7),
(6.5,0,6.8,0.9),
(7.9,0,9,3.4),
(4.0,2.2,5.9,3.1),
(3.3,4.15,3.6,5.9),
(3.6,5.0,6.3,5.25),
(3.6,4.3,6.3,5.0),
(3.65,5.25,4.05,5.78),
(4.15,5.25,5.0,5.78),
(6.3,4.15,6.6,8.6),
(6.65,3.9,7.1,4.9),
(6.65,4.95,7.45,7.2),
(5.7,6.6,6.3,7.4),
(8.4,5.3,9.0,6.7),
(8.55,6.95,9.0,7.45),
(8.8,7.8,9.0,8.2),
(6.6,7.95,7.9,8.05),
(6.8,8.05,7.8,8.35),
(3.3,7.55,3.6,8.45),
(3.6,7.95,4.8,8.05),
(5.7,7.95,6.3,8.05),
(3.9,7.6,4.3,7.8),
(0,7.3,0.35,9.9),
(3.3,9.85,3.6,12.0),
(3.6,10.2,5.4,11.1),
(3.6,11.1,5.4,11.4),
(5.45,10.5,5.85,10.9),
(5.9,10.5,6.3,11.0),
(6.3,9.6,6.55,12.0),
(6.7,10.5,8.5,11.3)
]
img=[[0]*W for _ in range(H)]          # 0 = obstacle (black)
def cell(x,y): return int(round((x-X0)/RES)), int(round((Y1-y)/RES))
# inside the apartment (0..9 x 0..12) is free (254)
for r in range(H):
    y=Y1-(r+0.5)*RES
    for c in range(W):
        x=X0+(c+0.5)*RES
        if 0.05<=x<=8.95 and 0.05<=y<=11.95: img[r][c]=254
for x0,y0,x1,y1 in boxes:
    ca,ra=cell(x0,y1); cb,rb=cell(x1,y0)
    for r in range(max(ra,0),min(rb,H)):
        for c in range(max(ca,0),min(cb,W)): img[r][c]=0
d=os.path.expanduser("~/planning/worlds")
with open(d+"/apartment.pgm","wb") as f:
    f.write(("P5\n%d %d\n255\n"%(W,H)).encode())
    for row in img: f.write(bytes(row))
with open(d+"/apartment.yaml","w") as f:
    f.write("image: apartment.pgm\nresolution: %s\norigin: [%s, %s, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n"%(RES,X0,Y0))
print("done",W,"x",H)