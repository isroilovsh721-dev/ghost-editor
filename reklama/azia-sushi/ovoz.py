# Tovush effektlari: hammasi sintez qilingan, tashqi fayl yo'q
import numpy as np,sys,wave
SR=48000;T=16.5;N=int(SR*T);mix=np.zeros((N,2));R=np.random.default_rng(7)
def add(t,s,v=1,pan=0):
    i=int(t*SR);s=s[:max(0,N-i)];mix[i:i+len(s),0]+=s*v*np.sqrt((1-pan)/2)*1.41;mix[i:i+len(s),1]+=s*v*np.sqrt((1+pan)/2)*1.41
tt=lambda d:np.arange(int(d*SR))/SR
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
def thud(f=70,d=.35):
    t=tt(d);return np.sin(2*np.pi*(f*t+f*1.6*.04*(1-np.exp(-t/.04))))*np.exp(-t/.09)+.25*band(R.normal(size=len(t)),200,1800)*np.exp(-t/.015)
def pop(f=420):
    t=tt(.14);return np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t/.035)*np.minimum(1,t/.002)
def whoosh(d,lo,hi,peak=.6):
    t=tt(d);n=R.normal(size=len(t));e=np.where(t<d*peak,(t/(d*peak))**2,np.maximum(0,1-(t-d*peak)/(d*(1-peak)))**2);return band(n,lo,hi)*e*1.3
def bell(f,d=1.6):
    t=tt(d);return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,1,3),(2,.35,5),(3.01,.15,9)))*np.minimum(1,t/.004)
add(.05,whoosh(.4,500,3500,.9),.18);add(.42,thud(95),.7);add(.98,thud(120),.35)
for t,f in((.45,380),(.72,450),(.92,540)):add(t,pop(f),.22)
add(1.5,whoosh(.28,700,4000),.15);add(1.95,thud(55,.6),1)
# guruch bo'roni: tezlashuvchi shitirlash
for k in range(1500):
    u=R.random()**.6;t=tt(.02);add(1.98+u*1.92,band(R.normal(size=len(t)),2500,9000)*np.exp(-t/.004),.05+.12*u,R.uniform(-.8,.8))
add(2.4,whoosh(1.55,250,2500,.95),.35);add(3.95,thud(60,.5),.8)
for t,f in((4.39,80),(4.84,110),(5.29,140)):add(t,thud(f),.75);add(t,pop(f*4),.18)
add(5.9,whoosh(.32,400,4000,.9),.25);add(6.2,thud(60,.5),1);add(6.2,pop(330),.25);add(6.3,whoosh(.55,300,3000,.4),.2)
# sous: past "glug"
t=tt(1.2);w=np.sin(2*np.pi*(150*t+14*np.sin(2*np.pi*4.5*t)/4.5))*(.5+.5*np.sin(2*np.pi*9*t))*np.minimum(1,t/.08)*np.minimum(1,(1.2-t)/.2)
add(6.9,w+.8*band(R.normal(size=len(t)),200,900)*np.minimum(1,t/.1)*np.minimum(1,(1.2-t)/.2),.16)
for x in R.random(30):t=tt(.05);add(8.37+x*.45,np.sin(2*np.pi*R.uniform(2200,4200)*t)*np.exp(-t/.008),.1,R.uniform(-.5,.5))
add(8.55,whoosh(.42,300,6000,.95),.35);add(8.96,thud(50,.7),1.1)
for f in(523.25,659.25,783.99):add(8.98,bell(f),.07)
add(9.3,whoosh(.75,200,2200,.5),.3);add(9.85,pop(420),.25);add(10.1,pop(560),.25);add(10.1,thud(80),.4)
for i in range(3):add(11.05+i*.16,whoosh(.34,500,5000,.5),.32,(.6,-.6,.6)[i]);add(11.3+i*.16,thud(90+i*20),.45);add(11.52+i*.18,pop(400+i*90),.25)
add(12.75,whoosh(.45,300,5000,.8),.3);add(13.07,thud(55,.5),.7);add(13.62,thud(65,.5),1);add(13.7,whoosh(.35,600,4000,.5),.15)
for i in range(3):add(14.08+i*.14,pop(480+i*80),.2)
for i,f in enumerate((392,523.25,659.25,783.99)):add(13.85+i*.09,bell(f,2.4),.13,(-.4,-.1,.1,.4)[i])
mix=np.tanh(mix*1.1);mix*=.84/np.abs(mix).max();f=int(.35*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes())
