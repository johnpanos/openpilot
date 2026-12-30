# Hands-off steering wheel on a torsion bar, driven by a position-servo pinion. All plant numbers are assumptions (see text).
import numpy as np
dt=.001; T=4.0; n=int(T/dt); t=np.arange(n)*dt
def model_angle(tt,peak,tw):           # smooth wind-in to `peak` deg in tw seconds (raised cosine)
  x=np.clip((tt-.5)/tw,0,1); return peak*(1-np.cos(np.pi*x))/2
def command(kind,peak,tw,look=0.0):
  c=np.zeros(n); last=0.; y=0.; held=0.; prev=0.; tk=0.
  for i in range(n):
    if i%50==0: prev=held; held=round(model_angle(t[i],peak,tw)/1.,9); tk=t[i]     # 20 Hz model output
    if i%10==0:                                                                   # 100 Hz sender
      d=held
      if kind=='interp':   d=prev+(held-prev)*min((t[i]-tk+.01)/.05,1)
      if kind=='filt100':  y+= (.01/(.1+.01))*(d-y); d=y
      if kind=='filt50':   y+= (.01/(.05+.01))*(d-y); d=y
      lim={'today':4.2,'rate22':2.2}.get(kind,2.2)
      last+=np.clip(d-last,-lim,lim)
    c[i]=round(last,1)
  return c
def plant(c,wn,zeta,J,k,cd):
  th=v=0.; w=wv=0.; tq=np.zeros(n); pos=np.zeros(n)
  for i in range(n):
    a=wn*wn*(c[i]-th)-2*zeta*wn*v; v+=a*dt; th+=v*dt
    tb=k*(th-w)+cd*(v-wv); wv+=(tb/J)*(180/np.pi)*dt; w+=wv*dt   # k Nm/deg, J kg m2
    tq[i]=tb; pos[i]=th
  return tq/.005,pos
def gain_trace(tq,v):
  I=np.interp; ce=.85; sh=I(v,[2,11],[.45,.6]); fl=I(v,[2,22],[.1,.3]); b=[I(v,[2,11],[75,125]),I(v,[2,11],[125,150]),I(v,[2,11],[175,275]),I(v,[2,22],[400,700])]
  g=ce; o=[]
  for x in tq[::10]:
    tg=I(abs(x),b,[ce,sh,sh,fl]); g+=np.clip(tg-g,-.014,.004); o.append(g)
  return np.array(o)
v=5.4
for name,wn,z in (('slow servo 2 Hz',12.6,.8),('mid servo 4 Hz',25.,.7),('fast servo 8 Hz',50.,.7)):
  print('==',name,'| 120 deg in 1.2 s at 12 mph; J=.04, k=2.2 Nm/deg')
  ref=model_angle(t,120,1.2)
  for kind in ('today','rate22','interp','filt50','filt100'):
    c=command(kind,120,1.2); tq,pos=plant(c,wn,z,.04,2.2,.02)
    g=gain_trace(tq,v); s=np.diff(c[::10]); m=slice(500,2200)
    lag=[(np.interp(60,pos[500:2400],t[500:2400])-np.interp(60,ref[500:1700],t[500:1700]))*1e3][0]
    print(f'{kind:8s} biggest step {abs(s).max():4.1f} deg  steps>2.33: {(abs(s)>2.33).sum():3d}  sensor peak {abs(tq).max():5.0f}  rms {np.sqrt((tq[m]**2).mean()):4.0f}  min gain {g.min():.2f} mean {g[50:220].mean():.2f}  lag at half {lag:4.0f} ms')
print('\n## thesis values J=.048 k=2.53, damping 1.2 Nms/rad=.021; slower and tighter cases')
for peak,tw,v in ((60,1.5,8.9),(120,1.2,5.4),(170,1.8,5.0),(170,1.2,5.0)):
  ref=model_angle(t,peak,tw)
  print(f'-- {peak} deg in {tw} s at {v*2.237:.0f} mph')
  for wn in (25.,40.):
    for kind in ('today','rate22','interp','filt100'):
      c=command(kind,peak,tw); tq,pos=plant(c,wn,.7,.048,2.53,.021); g=gain_trace(tq,v); s=np.diff(c[::10])
      lag=(np.interp(peak/2,pos[500:2600],t[500:2600])-np.interp(peak/2,ref[500:500+int(tw*1000)],t[500:500+int(tw*1000)]))*1e3
      print(f'  servo {wn/6.28:.0f}Hz {kind:8s} step {abs(s).max():4.1f} >2.33:{(abs(s)>2.33).sum():3d} sensor peak {abs(tq).max():4.0f} min strength {g.min():.2f} lag {lag:4.0f} ms')
