"""Tutti gli atti di SLpct: costruire il modulo, riempirlo con dati finti, validarlo."""
import sys,collections,re;sys.path.insert(0,'@PROG@')
import tabelle as t,modulo as m
from pathlib import Path
S=t.trova_schemi()
atti=t.atti_catalogo()+[t.TipoAtto('X',[],'-','x','COMPL'+str(i),'','{x}:DepositoComplementare',x) for i,x in enumerate(('sici/base_v3/Sistema-pubbl-sicid','sici/base_v3/Sistema-pubbl-siecic','sigp/sigp_v3/Sistema-pubbl-sigp','cassazione/base_v22/tipi-atti'))]
N=[0]
LEG=('DatiDebitore','DatiProcedente','riferimentoAvvocato','debitore','DatiTerzo')
def cf():
    N[0]+=1;return 'RSSMRA80A%02dH%03dU'%(N[0]%28+1,N[0]%900+100)
CAND=['RSSMRA80A01H501U','DA0000001','P123456789','2012-01-01','03513970784','0780450095','1','2026','2026-10-01','10.00','10:00:00','2026-10-01T10:00:00','a@pec.it','CS','87100','UFABCD','AAA','ITALIA','Prova','X','0000000','IT','2026-10','001','A1','a']
def val(tipo,nome=''):
    v=m.valori_ammessi(tipo)
    if v: return v[0]
    pref=[cf()] if 'fiscale' in nome.lower() else []
    for c in pref+CAND:
        if m.valido(tipo,c): return c
    raise LookupError(f'{nome} {tipo}')
def riempi(e,mod,opz=False):
    if e is mod.allegati.elemento: return
    for a in e.attributi.values():
        if a.automatico or a.valore: continue
        if a.obbligatorio or opz: a.valore='1' if a.riferimento else '' if a.nome=='codiceFiscale' and e.nome in LEG else val(a.tipo,a.nome)
    if e.tipo_testo is not None and not e.testo and not m.valido(e.tipo_testo,''): e.testo=val(e.tipo_testo,e.nome)
    if e.gruppo: gr(e.gruppo,mod)
def gr(g,mod):
    if g.scelta and g.scelto is None: g.scegli(0)
    for p in g.particelle:
        for i in p.istanze:
            if isinstance(i,m.Gruppo): gr(i,mod)
            elif p.minimo or not i.foglia or i.nome=='codiceFiscale': riempi(i,mod)
def completa(mod):
    # i richiami prendono il primo valore ammesso; se manca il soggetto richiamato lo si aggiunge
    for p in mod.radice.figli('AnagraficaProcedimento')[:1]:
        for x in p.cerca('Partecipanti'):
            for n in ('ControParte','Altro'):
                q=next((y for y in x.particelle() if y.nome==n),None)
                if q and not q.istanze: riempi(q.aggiungi(),mod)
        for x in p.cerca('Soggetti'):
            q=x.particella('Avvocato')
            if q and not q.istanze: riempi(q.aggiungi(),mod)
    mod.numera()
    for _ in range(2):
        L=mod.legami()
        def v(e):
            for a in e.attributi.values():
                n=L.get(id(a))
                if n is not None and a.valore not in n and n and (a.obbligatorio or a.valore): a.valore=next(iter(n))
                if a.obbligatorio and not a.valore: a.valore=val(a.tipo,a.nome)
            for f in e.figli(): v(f)
        v(mod.radice)
c=collections.Counter();no=[]
for a in atti:
    try:
        mod=m.Modulo(t.percorso_xsd(S,a.xsd),a.radice);riempi(mod.radice,mod);completa(mod)
        if mod.allegati.elemento is not None and mod.allegati.tipi:
            tp='AllegatoSemplice' if 'AllegatoSemplice' in mod.allegati.tipi else next(iter(mod.allegati.tipi));mod.allegati.voci=[mod.allegati.nuova_voce(tp)]
        else: c['senza indice']+=1
        man=mod.mancanze();er=mod.errori_schema()
        c['ok' if not er else 'no']+=1
        if bool(man)!=bool(er): c['mancanze discordi']+=1;no.append((a.codice,'DISC',man[:2],er[:1]))
        elif er: no.append((a.codice,er[0][:230]))
    except Exception as x: c['eccezione']+=1;no.append((a.codice,repr(x)[:200]))
print(len(atti),c)
for n in no[:40]: print(n)
