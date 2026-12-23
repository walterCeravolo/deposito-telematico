"""Il programma provato su un Mac vero, solo con dati inventati. Non spedisce nulla."""
import sys,os,time,subprocess,traceback,platform,shutil,threading
from pathlib import Path
PROG=Path(sys.argv[1]);QUI=Path(__file__).resolve().parent;OUT=Path(sys.argv[2]);OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(PROG));os.chdir(PROG)
ok=[0,0]
def v(n,q,x=''):
    ok[not q]+=1;print('OK ' if q else 'NO ',n,x,flush=True)
def prova(n,f):
    try:
        r=f();v(n,r is not False and r is not None,'' if r in(True,False,None) else str(r)[:600])
    except BaseException as e: v(n,False,repr(e)[:800]);traceback.print_exc()
import tkinter as tk,studio,nuova_versione,firma,segreti,posta,verifica
print(platform.mac_ver(),platform.machine(),sys.version,'Tk',tk.Tcl().eval('info patchlevel'),nuova_versione.versione(),nuova_versione.sistema(),studio.CARTELLA)
TOK=Path('/tmp/tok/tokenfinto.dylib')
prova('librerie della chiavetta cercate nei posti del Mac',lambda:str(firma.librerie_candidate()) or True)
prova('token: certificati visti senza PIN',lambda:firma.certificati_presenti(TOK) or False)
def port():
    segreti.ricorda('prova@pec.example.invalid','segreta-inventata');a=segreti.leggi('prova@pec.example.invalid');segreti.dimentica('prova@pec.example.invalid')
    return segreti.disponibile() and a=='segreta-inventata' and not segreti.leggi('prova@pec.example.invalid')
prova('Portachiavi: ricorda, legge, dimentica',port)
prova('Controlla il computer',lambda:'\n'+'\n'.join(f'   {a}: {b}' for a,b in verifica.controlla()))
studio.imposta(guida_all_avvio=False,avvisa_versioni=False,avvisa_ministero=False)
AV={'cognome':'ROSSI','nome':'MARIO','codice_fiscale':'RSSMRA80A01H501U','via':'Via Garibaldi','civico':'10','cap':'87100','localita':'Cosenza','provincia':'CS','stato':'ITALIA','pec':'m@pec.example.invalid','titolo':'Avv.','qualifica':'avvocato'}
studio.salva_professionisti([AV])
import finestra as F,deposito as dep,firme,prova as P,guida,modulo
from tkinter import messagebox,filedialog
msg=[]
for n in('showinfo','showwarning','showerror'): setattr(messagebox,n,lambda t='',m='',n=n,**k:msg.append((n,t,m)))
messagebox.askyesno=lambda t='',m='',**k:(msg.append(('si?',t,m)),True)[1]
messagebox.askyesnocancel=lambda t='',m='',**k:(msg.append(('si?',t,m)),False)[1]
S=Path.home()/'Documents'/'prova sfw'
shutil.rmtree(S,ignore_errors=True);shutil.copytree(QUI/'slp',S)
w=F.Finestra();w.update()
def errore(*a): msg.append(('ECCEZIONE',repr(a[1]),''));traceback.print_exception(*a)
w.report_callback_exception=errore
def gira(s=.6,m=90):
    f=time.time()+s;l=time.time()+m
    while time.time()<f or w.occupato:
        if time.time()>l: raise TimeoutError('occupato')
        w.update();time.sleep(.01)
def foto(n,q=None):
    q=q or w
    try: q.lift();q.focus_force()
    except Exception: pass
    gira(.8);p=OUT/(n+'.png');subprocess.run(['screencapture','-x',str(p)]);subprocess.run(['sips','-s','format','jpeg','-Z','1400',str(p),'--out',str(p.with_suffix('.jpg'))],capture_output=True);p.unlink(missing_ok=True)
def dialogo(n,crea,poi=None):
    def f():
        t=crea();t.update();foto(n,t);d=(t.winfo_width(),t.winfo_height(),t.winfo_screenwidth(),t.winfo_screenheight())
        if poi: poi(t)
        if t.winfo_exists(): t.destroy()
        return f'finestra {d[0]}x{d[1]} su {d[2]}x{d[3]}' if d[0]<=d[2] and d[1]<=d[3] else False
    prova('si apre: '+n,f)
foto('01-inizio')
def spenti():
    st=tk.ttk.Style(w);w._pronto(dep.importa_slpct(S,studio.mittente())) if 0 else None;print('mappa TButton',st.map('TButton'),'\nconf',st.configure('TButton'),'\nTMenubutton',st.map('TMenubutton'))
    t=tk.Toplevel(w);t.title('pulsanti');t.geometry('700x330+80+80')
    st.configure('A.TButton',foreground='#a0a0a0');st.map('B.TButton',foreground=[('disabled','#a0a0a0')]);st.map('C.TButton',foreground=[('disabled','systemDisabledControlTextColor'),('pressed','white')])
    for i,(n,k) in enumerate((('normale',{}),('spento dalla nascita',{'state':'disabled'}),('spento dopo',{}),('spento con state()',{}),('stile A',{'style':'A.TButton','state':'disabled'}),('stile B',{'style':'B.TButton','state':'disabled'}),('stile C',{'style':'C.TButton','state':'disabled'}),('Principale',{'style':'Principale.TButton','state':'disabled'}))):
        b=tk.ttk.Button(t,text=n,**k);b.grid(row=i//3,column=i%3,padx=10,pady=20)
        if i==2: t.update();b.configure(state='disabled')
        if i==3: t.update();b.state(['disabled'])
    foto('01b-pulsanti',t);t.destroy();return True
import tkinter.ttk
prova('pulsanti spenti',spenti)

print('schermo',w.winfo_screenwidth(),w.winfo_screenheight(),'finestra',w.winfo_width(),w.winfo_height(),'tema',tk.ttk.Style(w).theme_use() if hasattr(tk,'ttk') else '')
def riep():
    d=dep.importa_slpct(S,studio.mittente());[setattr(a,'invio',0) for a in d.allegati];d.modificato();w._pronto(d);gira(1);foto('02-riepilogo');w.schede.select(1);foto('03-allegati');return not d.problemi()[0]
prova('riapre una busta di SLpct',riep)
import editor
def scheda():
    e=next(w.d.modulo.radice.cerca('Parte'));return editor.DialogoCampi(w,'Parte',editor.campi_di(e,w.d.modulo.legami()),lambda *a:None)
dialogo('04-scheda-parte',scheda)
dialogo('05-impostazioni-firma',lambda:F.DialogoImpostazioni(w,'Firma'))
dialogo('06-impostazioni-posta',lambda:F.DialogoImpostazioni(w,'Posta'))
dialogo('07-area-firma',lambda:firme.DialogoArea(w,'ricorso prova.pdf',(S/'ricorso prova.pdf').read_bytes()))
dialogo('08-remota',lambda:firme.DialogoRemota(w,3))
dialogo('09-professionisti',lambda:F.DialogoRubrica(w) if False else F.DialogoArchivio(w))
def firmaf(pin,n):
    w.presa.set(True);w._presa_atto();gira()
    def scrivi(k=0):
        t=[x for x in w.winfo_children() if isinstance(x,F.DialogoPin)]
        if not t: return w.after(200,scrivi,k+1) if k<50 else None
        t=t[0];t.lib.set(str(TOK));t.pin.set(pin)
        if n: t.update();subprocess.run(['screencapture','-x',str(OUT/(n+'.png'))]);subprocess.run(['sips','-s','format','jpeg','-Z','1400',str(OUT/(n+'.png')),'--out',str(OUT/(n+'.jpg'))],capture_output=True);(OUT/(n+'.png')).unlink(missing_ok=True)
        t.conferma()
    w.after(600,scrivi);w.firma_token();gira(1.5)
def pinsb():
    msg.clear();firmaf('99999','10-pin');return bool(w.d.da_firmare()) and str(msg[-1:])
prova('PIN sbagliato: avviso e niente firma',pinsb)
def cades():
    msg.clear();firmaf('12345',None);foto('11-firmato');return not w.d.da_firmare() and str([(n,[x.nome for x in f]) for n,_,f in w.d.firmati()])
prova('firma con la chiavetta simulata, .p7m',cades)
def pades():
    w._modificato();w.pades.set(True);msg.clear();firmaf('12345',None);foto('12-firmato-pades')
    b=next(b for n,b,f in w.d.firmati() if n=='ricorso prova.pdf');(OUT/'firmato.pdf').write_bytes(b)
    return not w.d.da_firmare() and b'/ByteRange' in b and str([(n,len(f)) for n,_,f in w.d.firmati()])
prova('firma dentro il PDF',pades)
def busta():
    studio.imposta(cartella_buste=str(S));msg.clear()
    vivo=[1]
    def chiudi(k=0):
        if not vivo: return
        t=[x for x in w.winfo_children() if isinstance(x,tk.Toplevel)]
        if not t: return w.after(300,chiudi,k+1) if k<300 else None
        t[0].update();subprocess.run(['screencapture','-x',str(OUT/'13-busta.png')]);subprocess.run(['sips','-s','format','jpeg','-Z','1400',str(OUT/'13-busta.png'),'--out',str(OUT/'13-busta.jpg')],capture_output=True);(OUT/'13-busta.png').unlink(missing_ok=True);t[0].destroy()
    w.after(1500,chiudi);w.crea_busta();gira(5,120);vivo.clear();return w.enc is not None and w.enc.exists() and f'{w.enc.name} {w.enc.stat().st_size} byte, certificato scaricato dal portale; messaggi {msg}'
prova('crea la busta con il certificato vero del portale',busta)
if not(w.enc and w.enc.exists()):
    from cryptography import x509
    print('messaggi',msg);prova('crea la busta con il certificato di prova',lambda:str(w.d.crea_busta(S/'busta',x509.load_pem_x509_certificate((QUI/'cert_prova.pem').read_bytes()))))
def diff():
    d=w.d;d.modificato();d.prendi_atto();d.blocca();w.aggiorna();foto('14-differita');b=d.in_firma;d.sblocca();return bool(b)
prova('firma differita',diff)
def rotella():
    for q in w.winfo_children(): pass
    w.event_generate('<MouseWheel>',delta=-1);w.update();return True
prova('rotella del mouse',rotella)
def guidaf():
    visto=[]
    def scatta():
        t=[x for x in w.winfo_children() if isinstance(x,tk.Toplevel)]
        print('guida: finestre',t,flush=True)
        if t: foto('15-guida',t[-1]);visto.append(1);t[-1].destroy()
    w.after(4000,scatta);t0=time.time();w.guida();r=round(time.time()-t0,1);return bool(visto) and f"{r} s"
prova('guida animata',guidaf)
def depprova():
    d=P.prepara(w.tabelle,w.schemi);w.prova=True;w._pronto(d);w.prova=True;w.aggiorna();foto('16-deposito-di-prova');return not d.problemi()[0]
prova('deposito di prova',depprova)
prova('zoom 140%',lambda:(w._ingrandisci(1.4),foto('17-zoom'),True)[-1])
def mail():
    enc=S/'Atto.enc';enc.write_bytes(b'prova')
    try: posta.apri_messaggio(enc,'nessuno@example.invalid','DEPOSITO di prova','m@pec.example.invalid')
    except Exception as e: foto('18-mail');return 'il programma spiega: '+str(e)[:400]
    time.sleep(4);foto('18-mail');return 'messaggio aperto in Mail'
open('/tmp/mail.applescript','w').write(posta.SCRIPT_MAIL)
def esce():
    if sys.platform!='darwin': return True
    w.salvato=False;w.prova=False;msg.clear();messagebox.askyesnocancel=lambda t='',m='',**k:(msg.append(('si?',t,m)),None)[1];w.tk.call('::tk::mac::Quit');w.update();return w.winfo_exists() and str(msg)
prova('Cmd+Q chiede della bozza',esce)
def piccolo():
    w.geometry('1000x643');w._pronto(dep.importa_slpct(S,studio.mittente()));w.schede.select(1);foto('19-schermo-piccolo');return True
prova('schermo piccolo',piccolo)
def mail2():
    print('fuso',nuova_versione.sistema());return mail()
prova('messaggio in Mail',mail2)
v('nessuna eccezione nella finestra',not [m for m in msg if m[0]=='ECCEZIONE'],[m for m in msg if m[0]=='ECCEZIONE'])
w.destroy();print(ok)
