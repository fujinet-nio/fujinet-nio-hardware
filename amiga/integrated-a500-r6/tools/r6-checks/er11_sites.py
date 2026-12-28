"""Check protected rail transitions and neighbouring ground stitches."""
import pcbnew as k,sys,math,json
b=k.LoadBoard(sys.argv[1])
result=[]
for x,y,n in [(5.76,77.68,'/GND'),(9.15,76.9,'/VBUS_PROTECTED'),(12.65,84.25,'/VBUS_PROTECTED'),(9.95,76.7,'/GND'),(12.05,84.85,'/GND')]:
    p=k.VECTOR2I(round(x*1e6),round(y*1e6))
    if not any(isinstance(t,k.PCB_VIA) and t.GetNetname()==n and tuple(t.GetPosition())==tuple(p) for t in b.GetTracks()):raise ValueError((x,y))
    if any(q.HitTest(p,225000) for q in b.GetPads() if q.IsOnLayer(k.F_Paste) or q.IsOnLayer(k.B_Paste)):raise ValueError('annulus at paste')
    hits=[]
    if n=='/GND':
        for l in (k.In1_Cu,k.In2_Cu):
            zs=[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l)]
            hits.append(sum(any(z.HitTestFilledArea(l,k.VECTOR2I(round(x*1e6+280000*math.cos(i*math.pi/36)),round(y*1e6+280000*math.sin(i*math.pi/36)))) for z in zs) for i in range(72)))
        if hits!=[72,72]:raise ValueError(hits)
    result.append(dict(x=x,y=y,net=n,annulus_at_paste=False,ground_samples=hits))
print(json.dumps(result,indent=2))
