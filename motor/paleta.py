"""Paleta de sonido del motor estilo la referencia. Solo numpy y scipy. Todo a 48 kHz.
Cada funcion devuelve (x, cima): x mono float (n,) o estereo (n,2) con pico 1; cima = segundo dentro de x que hay que clavar en el instante del suceso.
Niveles: nivel(x) = dB RMS de los 50 ms mas fuertes por encima de 200 Hz; nivel_grave(x) = lo mismo por debajo de 120 Hz.
Se colocan respecto a VOZ = percentil 70 del RMS de 50 ms de la voz limpia (misma vara que motor/sonido.py)."""
import numpy as np
from scipy.signal import butter,sosfiltfilt
SR=48000
import foley
def filtro(x,lo=None,hi=None,n=2):
    if lo and hi:s=butter(n,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(n,lo,'high',fs=SR,output='sos')
    else:s=butter(n,hi,'low',fs=SR,output='sos')
    return sosfiltfilt(s,x,axis=0,padlen=min(len(x)-1,3000))
def _rms50(x):
    m=x if x.ndim==1 else np.sqrt((x**2).mean(1));m=np.r_[m,np.zeros(2400)];c=np.cumsum(np.r_[0,m**2]);return 10*np.log10(((c[2400:]-c[:-2400])/2400).max()+1e-14)
def nivel(x):return _rms50(filtro(np.r_[x,np.zeros((2400,)+x.shape[1:])],200))
def nivel_grave(x):return _rms50(filtro(np.r_[x,np.zeros((24000,)+x.shape[1:])],None,120))
def pon(mezcla,s,t,db,voz,grave=False):
    """suma s=(x,cima) a mezcla (n,2) con la cima en t, a db respecto a la voz"""
    x,c=s;x=x if x.ndim==2 else np.stack([x,x],1);g=10**((voz+db-(nivel_grave if grave else nivel)(x))/20)
    i=int(round((t-c)*SR));a=max(0,-i);i=max(0,i);n=min(len(x)-a,len(mezcla)-i)
    if n>0:mezcla[i:i+n]+=g*x[a:a+n]
    return mezcla
def _n(x):return x/(np.abs(x).max()+1e-12)
def _modos(F,A,T,dura):                     # T = segundos en caer 10 dB
    t=np.arange(int(dura*SR))/SR;return sum(10**(a/20)*np.sin(2*np.pi*f*t)*10**(-t/(2*c)) for f,a,c in zip(F,A,T))
def _funde(x,ini=.0008,fin=.02):
    a,b=max(1,int(ini*SR)),max(1,int(fin*SR));x=x.copy();x[:a]*=np.linspace(0,1,a) if x.ndim==1 else np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b) if x.ndim==1 else np.linspace(1,0,b)[:,None];return _n(x)
def madera(semilla=0,peso=0.):
    """pieza que se posa en madera. Modos medidos en el peon de la referencia. peso 0 ficha, 1 objeto pesado (baja el tono y alarga)"""
    r=np.random.default_rng(semilla);k=(1-.45*peso)*r.uniform(.94,1.06)
    F=np.array([114,375,565,629,711,796,858,1048,1265.])*k*r.uniform(.985,1.015,9)
    x=_modos(F,[4*peso,-3,-5,-4,-2,-1,-4,-3,-1],np.array([.032,.040,.028,.028,.025,.025,.022,.020,.018])*(1+1.6*peso),.30+.25*peso)
    c=filtro(r.standard_normal(len(x)),1500,4200)*10**(-np.arange(len(x))/SR/(2*.008));x=x/np.abs(x).max()+.55*_n(c)
    d=int(r.uniform(.022,.034)*SR);y=x.copy();y[d:]+=.28*x[:-d]          # segundo apoyo, el que hace que suene a mano y no a tambor
    return _funde(_n(y)),.002
def pulsador(semilla=0):
    """boton o mecanismo: clic seco de 5 a 10 ms con cuerpo de madera de 230 y 670 Hz"""
    r=np.random.default_rng(semilla);x=_modos([161,231,404,512,574,670,805,1450,1620],[-11,0,-13,-6,-5,-2,-13,-10,-13],[.05,.055,.05,.03,.03,.03,.02,.010,.010],.3)
    c=filtro(r.standard_normal(len(x)),3000,11000)*10**(-np.arange(len(x))/SR/(2*.004));return _funde(_n(x/np.abs(x).max()*.6+1.0*_n(c)),.0004),.001
def moneda(semilla=0,botes=5):
    """moneda que cae en madera y se asienta. Sintesis propia, sin referencia en la referencia"""
    r=np.random.default_rng(semilla);n=int(1.1*SR);y=np.zeros(n);t=0.;h=.150;a=1.
    for i in range(botes+1):
        k=r.uniform(.985,1.015);m=_modos(np.array([4350,6120,7980,10450,12900])*k,[-2,0,-3,-7,-11],np.array([.085,.070,.050,.032,.022])*(1 if i<botes else 1.5),.45)
        w=madera(semilla+i,0)[0];m[:len(w)]+=.35*w[:len(m)];j=int(t*SR);q=min(len(m),n-j);y[j:j+q]+=a*m[:q]/np.abs(m).max();t+=h;h*=.62;a*=.60
    return _funde(_n(y),.0004,.05),.001
def cristal(semilla=0,f0=1900.):
    """vaso o cristal que se posa o tintinea. Parciales de copa 1, 2.32, 4.25, 6.63. Sintesis propia"""
    r=np.random.default_rng(semilla);f0*=r.uniform(.97,1.03);x=_modos([f0,f0*1.006,f0*2.32,f0*4.25,f0*6.63],[0,-6,-5,-10,-17],[.20,.17,.11,.055,.03],.9)
    w=madera(semilla,0)[0];x=x/np.abs(x).max();x[:len(w)]+=.35*w;return _funde(_n(x),.0006,.08),.001
def bajo(dura=1.2,desde=62.,hasta=45.,sube=.25,cuerpo=.45):
    """grave de giro: entra en 0.15 a 0.35 s, cae de tono y se apaga. dura = segundos en caer 10 dB. cuerpo = armonicos para que se oiga en un movil"""
    n=int((sube+2.6*dura)*SR);t=np.arange(n)/SR;f=hasta+(desde-hasta)*np.exp(-t/.35);x=np.sin(2*np.pi*np.cumsum(f)/SR)
    e=np.where(t<sube,np.sin(np.pi/2*np.clip(t/sube,0,1))**2,10**(-(t-sube)/(2*dura)));x=x*e
    x=x+cuerpo*filtro(np.tanh(3*x)*e,95,260);return _funde(_n(x),.005,.15),sube
def soplo(dura=1.1,sube=.28,lo=180,hi=2600,semilla=0):
    """aire: vela que se apaga, fuego que prende. La cima es el instante en que pasa la cosa"""
    r=np.random.default_rng(semilla);n=int(dura*SR);t=np.arange(n)/SR;z=r.standard_normal((n,2))*.45+r.standard_normal((n,1));g=filtro(z,lo,hi)
    k=filtro(z,hi,min(hi*3,9000))*.35;e=np.where(t<sube,(t/sube)**2,np.exp(-(t-sube)/((dura-sube)/3.4)));o=1+.25*filtro(r.standard_normal(n),None,9)/.02*.02
    return _funde(_n((g+k*e[:,None])*(e*np.clip(o,.6,1.4))[:,None]),.01,.06),sube
def cama(dura,tipo='viento',semilla=0):
    """fondo de escena que dura lo que la escena y se corta en seco con ella. tipo: viento o fuego"""
    r=np.random.default_rng(semilla);n=int(dura*SR);z=r.standard_normal((n,2))*.6+r.standard_normal((n,1));x=filtro(z,120,900 if tipo=='viento' else 1800,1)
    v=filtro(r.standard_normal(n+SR),None,1.2)[SR//2:SR//2+n];v=1+.45*v/np.abs(v).max();x=x*v[:,None]
    if tipo=='fuego':
        for t in np.cumsum(r.exponential(.09,int(dura/.05))):
            i=int(t*SR);m=int(r.uniform(.002,.007)*SR)
            if i+m<n:x[i:i+m]+=np.abs(x).max()*r.uniform(.25,.8)*filtro(r.standard_normal(m+64),1500,7000)[:m,None]*1.6*np.linspace(1,0,m)[:,None]*np.array([r.uniform(.5,1),r.uniform(.5,1)])
    e=np.ones(n);a=int(min(.35,dura/3)*SR);e[:a]=np.linspace(0,1,a)**1.5;x=x*e[:,None];x[-96:]*=np.linspace(1,0,96)[:,None];return _n(x),.0
def estatica(dura=.42,semilla=0):
    """fallo electrico para una transicion rota: ruido de 1.5 a 8 kHz a trozos de 1 a 3 fotogramas"""
    r=np.random.default_rng(semilla);n=int(dura*SR);x=filtro(r.standard_normal((n,2)),1500,8000);g=np.zeros(n);i=0
    while i<n:
        m=int(r.integers(1,4)*SR/30);g[i:i+m]=r.choice([.12,.55,1.]);i+=m
    z=int(.03*SR);x=x*np.convolve(g,np.ones(z//12)/(z//12),'same')[:,None];b=np.sign(np.sin(2*np.pi*110*np.arange(n)/SR))*g;x+=.10*np.abs(x).max()*filtro(b,200,1500)[:,None];return _funde(_n(x),.002,.01),.0
def papel(semilla=0):return foley.hecho(('papel','papel-corto','papel-golpe')[semilla%3],semilla)
def papel_posa(semilla=0):
    """hoja o nota que se posa: el roce corto y, en su cima, un apoyo de madera muy flojo"""
    x,c=foley.hecho('papel-golpe',semilla);w=madera(semilla,.3)[0];n=max(len(x),int(c*SR)+len(w));y=np.zeros((n,2));y[:len(x)]=x;i=int(c*SR);y[i:i+len(w)]+=.35*w[:,None];return _n(y),c
def repiqueteo(cortes,dura_ultimo=.16):
    """montaje rapido de recortes: un chasquido de papel u obturador por corte. cortes en segundos desde el primero"""
    n=int((cortes[-1]+dura_ultimo+.1)*SR);y=np.zeros((n,2));a=foley.hecho('obturador')[0];p=papel(2)[0];r=np.random.default_rng(3)
    for k,t in enumerate(cortes):
        for s,g in((a,1.),(p,.5)):
            i=int(t*SR);m=min(len(s),n-i);w=r.uniform(.35,.65);y[i:i+m]+=g*r.uniform(.75,1)*s[:m]*np.array([2*w,2*(1-w)])
    return _n(filtro(y,900)),.0
def tictac(golpes=3,paso=.20):
    """segundero solo en un silencio"""
    x,c=foley.hecho('tic');n=int((golpes*paso+.15)*SR);y=np.zeros((n,2))
    for k in range(golpes):i=int(k*paso*SR);y[i:i+len(x)]+=x*10**((k-golpes+1)*3/20)
    return _n(y),c
def gota(semilla=0,f=720.,n_gotas=1):
    """gota: burbuja que sube de tono, una o varias. Sintesis propia"""
    r=np.random.default_rng(semilla);n=int((.22+.11*(n_gotas-1))*SR);y=np.zeros(n);t=np.arange(int(.16*SR))/SR
    for k in range(n_gotas):
        q=f*r.uniform(.8,1.5 if k else 1.05);b=np.sin(2*np.pi*np.cumsum(q*(1+2.2*t/.16))/SR)*10**(-t/(2*.030))*(1-np.exp(-t/.0015));i=int(k*.11*SR*r.uniform(.7,1.0));m=min(len(b),n-i);y[i:i+m]+=b[:m]*(1 if k==0 else r.uniform(.3,.8))
    return _funde(y,.0005,.03),.006
def vertido(dura=1.6,semilla=0):
    """chorro de agua en un vaso: muchas burbujas y un poco de aire; el tono sube segun se llena"""
    r=np.random.default_rng(semilla);n=int(dura*SR);y=np.zeros((n,2))
    for u in np.sort(r.uniform(0,max(.1,dura-.1),int(170*dura))):
        q=r.uniform(500,1500)*(1+.7*u/dura);t=np.arange(int(.05*SR))/SR;b=np.sin(2*np.pi*np.cumsum(q*(1+5*t))/SR)*10**(-t/(2*.010))*(1-np.exp(-t/.001))*r.uniform(.1,1)**2;i=int(u*SR);m=min(len(b),n-i);w=r.uniform(.3,.7);y[i:i+m]+=b[:m,None]*np.array([w,1-w])
    y+=.05*np.abs(y).max()*filtro(r.standard_normal((n,2)),900,6000);return _funde(y,.08,.15),.0
def agua_honda():return foley.hecho('agua')
