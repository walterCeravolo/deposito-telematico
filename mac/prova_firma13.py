"""La firma come in SLpct: doppia firma, nomi, avvisi, firma differita."""
import sys,shutil,tempfile,zipfile
sys.path.insert(0,'@PROG@')
from pathlib import Path
import datetime,hashlib
import deposito as dep,firma,documenti,busta
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import rsa,padding,utils
from cryptography.hazmat.primitives import hashes,serialization as se
ok=[0,0]
def v(n,q,x=''):
    ok[not q]+=1;print('OK ' if q else 'NO ',n,'' if q else x)
k=rsa.generate_private_key(65537,2048)
def cert(cf,nome,da=-10,a=300,nr=True):
    n=x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME,nome),x509.NameAttribute(x509.NameOID.SERIAL_NUMBER,'TINIT-'+cf)]);o=datetime.datetime.now(datetime.timezone.utc);g=datetime.timedelta
    return x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key()).serial_number(x509.random_serial_number()).not_valid_before(o+g(da)).not_valid_after(o+g(a)).add_extension(x509.KeyUsage(not nr,nr,False,False,False,False,False,False,False),True).sign(k,hashes.SHA256()).public_bytes(se.Encoding.DER)
D=lambda d:k.sign(d[-32:],padding.PKCS1v15(),utils.Prehashed(hashes.SHA256()))
io=cert('RSSMRA80A01H501U','ROSSI MARIO');lei=cert('BNCNNA80A41H501R','BIANCHI ANNA')
f=lambda docs,dentro:firma.firma_tutti(docs,io,D,dentro)
T=Path(tempfile.mkdtemp());S=T/'b';shutil.copytree('@QUI@/slp',S)
avv={'cognome':'ROSSI','nome':'MARIO','codice_fiscale':'RSSMRA80A01H501U','via':'Via Garibaldi','civico':'10','cap':'87100','localita':'Cosenza','provincia':'CS','stato':'ITALIA','pec':'m@pec.it'}
cp=x509.load_pem_x509_certificate(open('@QUI@/cert_prova.pem','rb').read())
pdf=(S/'contratto.pdf').read_bytes()
def nuovo():
    d=dep.importa_slpct(S,avv);[setattr(a,'invio',0) for a in d.allegati];d.modificato();return d
def dub(g):
    try: g();return ''
    except firma.Dubbio as e: return str(e)
    except firma.ErroreFirma as e: return 'ERR '+str(e)
nomi=lambda b:[x.codice_fiscale for x in firma.leggi_firmato(b)[1]]
# un allegato gia' firmato da una collega: la firma si aggiunge
(S/'collega.pdf.p7m').write_bytes(firma.componi_cades(pdf,lei,D));(S/'collega2.pdf').write_bytes(firma.componi_pades(pdf,lei,D))
d=nuovo();d.allegati+=[dep.Allegato(S/'collega.pdf.p7m'),dep.Allegato(S/'collega2.pdf')];d.modificato();d.prendi_atto()
v('la collega si vede',[x.nome for x in d.firmatari(d.allegati[-1])]==['BIANCHI ANNA'])
v('necessari: atto, dati, procura',[n for n,_ in d.da_firmare()]==['ricorso prova.pdf','DatiAtto.xml','procura.pdf'],d.da_firmare())
d.firma_anche(d.facoltativi());v('tutto: anche quelli della collega',len(d.da_firmare())==8,[n for n,_ in d.da_firmare()])
d.firma_con(f,pades=True);v('niente da firmare',not d.da_firmare())
e=d.crea_busta(T/'b1',cp);B={p.name:p for p in (T/'b1').iterdir()}
v('nomi come SLpct',{'ricorso prova_signed.pdf','DatiAtto.xml.p7m','procura_signed.pdf','contratto_signed.pdf','foto.jpg.p7m','collega.pdf.p7m','collega2_signed.pdf'}<=set(B),sorted(B))
v('due firme affiancate nel p7m',nomi(B['collega.pdf.p7m'].read_bytes())==['RSSMRA80A01H501U','BNCNNA80A41H501R'])
v('due firme nel PDF',nomi(B['collega2_signed.pdf'].read_bytes())==['BNCNNA80A41H501R','RSSMRA80A01H501U'])
v('nessuna firma invisibile',not any(firma.invisibile(p.read_bytes()) for p in B.values() if p.suffix=='.pdf'))
# stesse intestazioni della busta di SLpct
import subprocess
subprocess.run(['openssl','cms','-decrypt','-inform','DER','-in',str(e),'-inkey','@QUI@/chiave_prova.pem','-out',str(T/'m')],check=True)
t=(T/'m').read_text('latin-1')
v('tipo dei PDF come SLpct','Content-Type: application/pdf; name="ricorso prova_signed.pdf"' in t and 'Content-Type: application/octet-stream; name=procura_signed.pdf' in t,[r for r in t.splitlines() if 'name' in r][:8])
# annullare gli aggiunti
d=nuovo();d.prendi_atto();x=d.facoltativi();d.firma_anche(x);d.non_firmare(x);v('rinuncia: tornano facoltativi',len(d.da_firmare())==3 and len(d.facoltativi())==3)
d.firma_con(f,pades=True,solo=['procura.pdf'],aree={'procura.pdf':(0,300,700,460,750)})
from pyhanko.pdf_utils.reader import PdfFileReader;from io import BytesIO
r=PdfFileReader(BytesIO(d._firmati[d.allegati[0].id])).embedded_signatures[0].sig_field['/Rect'];v('riquadro dove l\'ho messo',[round(float(q)) for q in r]==[300,92,460,142],list(r))
# importare
d=nuovo();d.prendi_atto();n,atto=d.da_firmare()[0];imp=lambda b,nome='ricorso prova.pdf.p7m',z=False:d.importa_firmati([(T/nome,(T/nome).write_bytes(b))[0]],z)
v('altro documento: chiede',"diverso" in dub(lambda:imp(firma.componi_cades(pdf,io,D))))
b=bytearray(firma.componi_cades(atto,io,D));b[-20]^=1;v('alterato: chiede','alterato' in dub(lambda:imp(bytes(b))))
v('scaduto: chiede','scaduto' in dub(lambda:imp(firma.componi_cades(atto,cert('RSSMRA80A01H501U','ROSSI MARIO',-400,-5),D))))
v('certificato CNS: chiede','CNS' in dub(lambda:imp(firma.componi_cades(atto,cert('RSSMRA80A01H501U','ROSSI MARIO',nr=False),D))))
v('PAdES invisibile: chiede','invisibile' in dub(lambda:imp(Path('@QUI@/extra/pades invisibile.pdf').read_bytes(),'x_signed.pdf')) if atto==Path('@QUI@/slp/ricorso prova.pdf').read_bytes() else False)
v('con Sì si prosegue',imp(firma.componi_cades(pdf,io,D),z=True)==[n] and len(d.da_firmare())==2)
d.firma_con(f);v('forzato: la busta si crea',d.crea_busta(T/'b2',cp).exists())
d=nuovo();d.prendi_atto();imp(firma.componi_cades(atto,lei,D));v('firmato solo dalla collega: manca il mittente',[q for q,_ in d.da_firmare()][0]=='ricorso prova.pdf.p7m')
try: d.crea_busta(T/'b3',cp);v('busta rifiutata',False)
except dep.DepositoBloccato as q: v('busta rifiutata',True);print(q)
d.firma_con(f);v('poi firmo io: due firme',nomi(d._firmati['atto'])==['RSSMRA80A01H501U','BNCNNA80A41H501R']);v('busta con due firme',d.crea_busta(T/'b4',cp).exists())
d.firma_con(f);v('rifirmare non raddoppia',nomi(firma.componi_cades(d._firmati['atto'],io,D)).count('RSSMRA80A01H501U')==1)
# firma differita
d=nuovo();d.allegati.append(dep.Allegato(S/'collega.pdf.p7m'));d.modificato();d.prendi_atto();d.firma_anche([d.allegati[-1]]);d.esporta_zip(T/'z.zip');d.blocca();d.salva(T/'x.deposito')
e=dep.riprendi(T/'x.deposito',avv);v('riaperto bloccato',e.in_firma and len(e.da_firmare())==4,e.avviso)
with zipfile.ZipFile(T/'z.zip') as z:
    v('ZIP con i nomi giusti',sorted(z.namelist())==sorted(['ricorso prova.pdf','DatiAtto.xml','procura.pdf','collega.pdf.p7m']),z.namelist())
    with zipfile.ZipFile(T/'meta.zip','w') as w: w.writestr('ricorso prova.pdf.p7m',f([z.read('ricorso prova.pdf')],())[0])
    with zipfile.ZipFile(T/'tutti.zip','w') as w: [w.writestr(q if q.endswith('.p7m') else q+'.p7m',f([z.read(q)],())[0]) for q in z.namelist()]
e.importa_firmati([T/'meta.zip']);v('ZIP incompleto: resta bloccato',e.in_firma and len(e.da_firmare())==3)
e.importa_firmati([T/'tutti.zip']);v('ZIP completo: sbloccato',not e.in_firma and not e.da_firmare());v('busta',e.crea_busta(T/'b5',cp).exists())
(S/'procura.pdf').write_bytes(pdf);e=dep.riprendi(T/'x.deposito',avv);v('file cambiato: avvisa e sblocca',not e.in_firma and 'non valgono' in e.avviso,e.avviso)
# identica nella sostanza a quella di SLpct
from asn1crypto import cms
def forma(b):
    s=cms.ContentInfo.load(b)['content']['signer_infos'][0]
    return s['version'].native,s['digest_algorithm'].dump(),s['signature_algorithm'].dump(),[(a['type'].native,a['values'][0].dump() if a['type'].native=='cms_algorithm_protection' else '') for a in s['signed_attrs']]
v('attributi identici a SLpct',forma(Path('@QUI@/extra/contratto_slpct.pdf.p7m').read_bytes())==forma(firma.componi_cades(pdf,io,D)))
# p7m in Base64 fra gli allegati, richiesta di pagamento al posto della ricevuta
import base64
shutil.copy('@QUI@/slp/procura.pdf',S/'procura.pdf')
(S/'b64.pdf.p7m').write_bytes(base64.encodebytes(firma.componi_cades(pdf,lei,D)));d=nuovo();d.allegati.append(dep.Allegato(S/'b64.pdf.p7m'));d.modificato();d.prendi_atto();d.firma_con(f);d.crea_busta(T/'b6',cp)
v('p7m in Base64 convertito',(T/'b6/b64.pdf.p7m').read_bytes()[:1]==b'0' and nomi((T/'b6/b64.pdf.p7m').read_bytes())==['BNCNNA80A41H501R'])
(S/'rpt.xml').write_text('<RPT xmlns="http://www.digitpa.gov.it/schemas/2011/Pagamenti/"><a/></RPT>');d=nuovo();d.allegati.append(dep.Allegato(S/'rpt.xml','RicevutaPagamento'));d.modificato()
v('richiesta di pagamento riconosciuta',any('richiesta di pagamento' in q for q in d.problemi()[0]),d.problemi()[0])
# invio: utente separato e messaggio di prova, su un server finto senza rete
import pec,truststore
mandati=[]
class Finto:
    def __init__(s,h,p,**k): s.h=(h,p)
    def __enter__(s): return s
    def __exit__(s,*a): pass
    def login(s,u,q): s.u=(u,q)
    def send_message(s,m): mandati.append((s.h,s.u,m))
pec.smtplib.SMTP_SSL=Finto
m=pec.Messaggio('a@pec.it','trib@x.it','DEPOSITO prova','x',T/'b6/Atto.enc','smtp.x',465,'utente1');pec.prova(m,'pw')
h,u,q=mandati[0];v('prova di invio: solo a se stessi e senza busta',u==('utente1','pw') and q['To']=='a@pec.it' and not list(q.iter_attachments()))
print(ok)
