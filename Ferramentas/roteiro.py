"""Roteiro do EVENT.BIN: leitura, quebra de linha e reinserção por cena.

O jogo localiza as falas contando os terminadores FE/FF, então cada fala pode
mudar de tamanho desde que o bloco da cena caiba nos setores dela. O texto
inglês é lido da imagem de quem compila; o repositório guarda só o português,
identificado por um resumo (hash) do original.
"""
import collections,hashlib,json,re

EVENTO=48277      # LBA do LAGOON/EVENT.BIN
SISTEMA=46839     # LBA do LAGOON/SYSTEM.BIN
LARGURAS=0x13adb8 # tabela de larguras da fonte dentro do SYSTEM.BIN
# A ordem define o código do glifo (0x80 em diante). Não reordenar.
ACENTOS='áéíóúãõçêôâàÉÁÓÍÚÊÔÂÀÃÕÇºª'
LARGURA=196       # pixels úteis por linha na caixa de diálogo
LETRAS=36         # máximo de caracteres por linha (o inglês não passa disso)
LETRAS_JUNTAS=33  # idem quando a linha continua depois de uma pausa (testado)
# Espaçamentos ~N que o jogo usa. Permite separar "~304WD" em ~30 + "4WD".
ESPACOS=(114,68,67,60,50,42,30,20,18,14,10,8,7,6,5,4,2)
MARCAS=r'\{[0-9a-f]{4}\}|~(?:%s)|.'%'|'.join(map(str,ESPACOS))

ARGS={0xe0:1,0xe1:2,0xe2:0,0xe3:0,0xe4:0,0xe5:0,0xe7:2,0xe8:2,0xea:0,0xeb:1,0xec:1,0xfd:0,0xfe:0,0xff:0,0xde:0}
SINAIS={'d236':'.','d11b':'…','d122':'!','d21c':"'",'d82d':',','d12c':'?','d156':'-','d235':':','d151':'“','d152':'”','d5aa':'{d5aa}'}
CODIGOS={c:bytes.fromhex(h) for h,c in SINAIS.items() if len(c)==1}
CODIGOS['/']=bytes.fromhex('d5aa')

def tokens(m):
    i=0
    while i<len(m):
        b=m[i]
        if b<10: yield 't',str(b),m[i:i+1]
        elif b<36: yield 't',chr(b+55),m[i:i+1]
        elif b<62: yield 't',chr(b+61),m[i:i+1]
        elif b==0x61: yield 't',' ',m[i:i+1]
        elif b==0xdf: yield 't','|',m[i:i+1]
        elif 0xd0<=b<=0xd9:
            k=m[i:i+2].hex(); yield 't',SINAIS.get(k,'{%s}'%k),m[i:i+2]; i+=2; continue
        elif b==0xe9: yield 't','~',m[i:i+2]; i+=2; continue
        elif b in ARGS:
            yield 'c',m[i:i+1+ARGS[b]]; i+=1+ARGS[b]; continue
        else: yield 't','[%02x]'%b,m[i:i+1]
        i+=1

def partes(m):
    saida=[]
    for t in tokens(m):
        tipo='c' if t[0]=='c' else 's'
        if saida and saida[-1][0]==tipo:
            if tipo=='c': saida[-1][1]+=t[1]
            else: saida[-1][1].append(t)
        else: saida.append([tipo,t[1] if tipo=='c' else [t]])
    return saida

def mensagens(b): return re.findall(rb'[^\xfe\xff]*[\xfe\xff]|[^\xfe\xff]+$',b)

def japonesa(m):
    """Sobras de depuração em japonês: ficam como estão."""
    return sum(1 for b in m if 0x3e<=b<0xd0 and b!=0x61)>len(m)*0.15

def mostrar(toks): return ''.join('~%d'%t[2][1] if t[1]=='~' else t[1] for t in toks)

def linhas(v):
    ls=[[]]
    for x in v:
        if x[1]=='|': ls.append([])
        else: ls[-1].append(x)
    return ls

def dividir(v,escolha):
    """(prefixo, nome ou None, corpo, sufixo, quebras_fixas)"""
    i,j=0,len(v)
    while i<j and v[i][1] in (' ','|','~'): i+=1
    while j>i and v[j-1][1] in (' ','|','~'): j-=1
    pre,corpo,suf=v[:i],v[i:j],v[j:]
    nome=None
    ls=linhas(corpo)
    if not escolha and len(ls)>1:
        n=mostrar(ls[0]).strip()
        if 0<len(n)<=18 and n[0].isupper() or n in ('???','????'):
            if not n.endswith((',','.','!','?')) and len(n.split())<=3:
                nome=ls[0]; corpo=corpo[len(ls[0])+1:]
    fixo=escolha or any(l and l[0][1] in (' ','~') for l in linhas(corpo)[1:])
    return pre,nome,corpo,suf,fixo

def chave(corpo,fixo):
    s=mostrar(corpo)
    if not fixo: s=re.sub(r'  +',' ',re.sub(r' *\| *',' ',s))
    return s

def resumo(*campos): return hashlib.sha1('\0'.join(campos).encode('utf8')).hexdigest()[:12]
def id_corpo(k,fixo): return resumo(k,'F' if fixo else '')
def id_nome(nome,k,fixo): return resumo(nome,k,'F' if fixo else '')

def analisar(m):
    """('c', bytes) ou ('t', prefixo, nome, corpo, sufixo, fixo, controle_anterior)."""
    anterior=b''
    for tipo,v in partes(m):
        if tipo=='c':
            anterior=v; yield ('c',v)
        else:
            yield ('t',)+dividir(v,b'\xe2\xe3' in anterior)+(anterior,)

def ler(f,lba,pos,n):
    saida=b''
    while len(saida)<n:
        s,i=divmod(pos+len(saida),2048)
        f.seek((lba+s)*2352+24+i)
        saida+=f.read(min(2048-i,n-len(saida)))
    return saida

def blocos(r): return json.loads((r/'Textos/blocos.json').read_text('utf8'))

def corpos(f,r):
    """Lista na ordem do jogo cada texto inglês distinto, para o editor."""
    achados=collections.OrderedDict()
    for _,t,e in blocos(r):
        for m in mensagens(ler(f,EVENTO,t,e-t)):
            if japonesa(m): continue
            for item in analisar(m):
                if item[0]!='t': continue
                _,pre,nome,corpo,suf,fixo,_c=item
                k=chave(corpo,fixo)
                if not re.search('[A-Za-z]',re.sub(r'~\d+|\{....\}','',k)): continue
                achados.setdefault(id_corpo(k,fixo),(mostrar(nome).strip() if nome else '',k,fixo))
    return achados

def codificar(texto):
    saida=bytearray()
    for parte in re.findall(MARCAS,texto):
        if parte[0]=='{' and len(parte)==6: saida+=bytes.fromhex(parte[1:5])
        elif parte[0]=='~' and len(parte)>1: saida+=bytes([0xe9,int(parte[1:])])
        elif parte in '0123456789': saida.append(int(parte))
        elif 'A'<=parte<='Z': saida.append(ord(parte)-55)
        elif 'a'<=parte<='z': saida.append(ord(parte)-61)
        elif parte==' ': saida.append(0x61)
        elif parte=='|': saida.append(0xdf)
        elif parte=='ö': saida.append(ord('o')-61)
        elif parte in ACENTOS: saida.append(0x80+ACENTOS.index(parte))
        elif parte in CODIGOS: saida+=CODIGOS[parte]
        else: raise ValueError('Caractere sem glifo: %r em %r'%(parte,texto))
    return bytes(saida)

def larguras(f):
    """Larguras originais, já com as acentuadas iguais à letra base."""
    import unicodedata
    w=bytearray(ler(f,SISTEMA,LARGURAS,256))
    for i,c in enumerate(ACENTOS):
        if c in 'ºª': w[0x80+i]=5
        else: w[0x80+i]=w[codificar(unicodedata.normalize('NFD',c)[0])[0]]
    return w

def medir(texto,w):
    total=0
    for t in tokens(codificar(texto)):
        if t[0]=='c': continue
        c,b=t[1],t[2]
        if c=='~': total+=b[1]
        elif len(b)==2: total+={'.':4,',':4,'!':4,':':4,"'":4,'…':10}.get(c,8)
        else: total+=w[b[0]]
    return total

def quebrar(texto,w,reserva=0,letras=0,limite=LARGURA):
    """reserva/letras: pixels e caracteres já ocupados na primeira linha."""
    saida=[];atual=''
    maximo=LETRAS_JUNTAS if letras else LETRAS
    palavras=texto.split(' ')
    # Se nem a primeira palavra cabe ao lado do trecho anterior, desce de linha.
    if reserva and (medir(palavras[0],w)>limite-reserva or letras+len(palavras[0])>maximo): saida.append('')
    for palavra in palavras:
        teste=atual+' '+palavra if atual else palavra
        px,n=(0,0) if saida else (reserva,letras)
        if atual and (medir(teste,w)>limite-px or n+len(teste)>(LETRAS if saida else maximo)):
            saida.append(atual);atual=palavra
        else: atual=teste
    saida.append(atual)
    return saida

class Traducao:
    def __init__(self,r):
        self.textos=json.loads((r/'Textos/roteiro.json').read_text('utf8'))
        self.rotulos=json.loads((r/'Textos/rotulos.json').read_text('utf8'))

def avancar(coluna,dados,w):
    """(pixels, caracteres) da linha atual depois de escrever `dados`."""
    coluna,letras=coluna
    for t in tokens(dados):
        if t[0]=='c': continue
        if t[1]=='|': coluna=letras=0;continue
        if t[1]=='~': coluna+=t[2][1];continue
        letras+=1
        if len(t[2])==2: coluna+={'.':4,',':4,'!':4,':':4,"'":4,'…':10}.get(t[1],8)
        else: coluna+=w[t[2][0]]
    return coluna,letras

def montar(m,trad,w,avisos,onde):
    saida=bytearray()
    # Pausas e trocas de retrato não quebram a linha: o trecho seguinte continua
    # ao lado do anterior. Linha longa demais trava o jogo, então a coluna é
    # acompanhada através dos comandos (só a troca de página, EA, zera).
    coluna=(0,0);lidos=0
    for item in analisar(m):
        coluna=avancar(coluna,bytes(saida[lidos:]),w);lidos=len(saida)
        if item[0]=='c':
            saida+=item[1];lidos=len(saida)
            if 0xea in item[1]: coluna=(0,0)
            continue
        _,pre,nome,corpo,suf,fixo,anterior=item
        k=chave(corpo,fixo)
        novo=trad.textos.get(id_corpo(k,fixo)) or None
        rotulo=None
        if nome:
            escrito=mostrar(nome).strip()
            par=trad.rotulos.get(id_nome(escrito,k,fixo))
            if par:
                rotulo=par[0]
                if par[1] is not None: novo=par[1]
        if novo is None and rotulo is None:
            for t in pre: saida+=t[2]
            if nome:
                for t in nome: saida+=t[2]
                saida.append(0xdf)
            for t in corpo: saida+=t[2]
            for t in suf: saida+=t[2]
            continue
        for t in pre: saida+=t[2]
        coluna=avancar(coluna,bytes(saida[lidos:]),w);lidos=len(saida)
        if nome:
            if rotulo is None:
                for t in nome: saida+=t[2]
            else: saida+=codificar(rotulo)
            saida.append(0xdf)
        if novo is None:
            for t in corpo: saida+=t[2]
        else:
            if fixo:
                prontas=novo.split('|')
                antes=0 if nome else coluna[0]
                prontas=[linha.rstrip(' ') for linha in prontas]
                for i,linha in enumerate(prontas):
                    if medir(linha,w)+(0 if i else antes)>LARGURA+16: avisos.append((onde,'linha larga',linha))
            else:
                plano=re.sub(r'  +',' ',novo.replace('|',' '))
                px,n=(0,0) if nome else coluna
                # Fala iniciada por vírgula vem depois do nome do jogador.
                if plano[:1] in ',?!.': px=max(px,56)
                prontas=quebrar(plano,w,px,n)
                if len(prontas)>(3 if nome else 4): avisos.append((onde,'%d linhas'%len(prontas),plano))
            saida+=codificar('|'.join(prontas))
        # O inglês completa algumas linhas com espaços: só mantém o que couber.
        livres=LETRAS-avancar(coluna,bytes(saida[lidos:]),w)[1] if novo is not None else None
        for t in suf:
            if livres is not None and t[1]==' ':
                if livres<=0: continue
                livres-=1
            saida+=t[2]
    return bytes(saida)

def roteiro(f,r,changes):
    trad=Traducao(r);w=larguras(f);avisos=[];estouros=[];total=0
    for cena,t,e in blocos(r):
        original=ler(f,EVENTO,t,e-t)
        novo=b''.join(m if japonesa(m) else montar(m,trad,w,avisos,'%x'%t) for m in mensagens(original))
        for fim in (0xfe,0xff):
            if novo.count(fim)!=original.count(fim): raise ValueError('Terminadores alterados no bloco %x'%t)
        cabe=(e+2047)//2048*2048-t
        if len(novo)>cabe: estouros.append(('%x'%t,len(novo),cabe));continue
        if novo==original: continue
        total+=1
        dados=novo.ljust(cabe,b'\0')
        feito=0
        while feito<cabe:
            s,i=divmod(t+feito,2048);setor=EVENTO+s;n=min(2048-i,cabe-feito)
            if setor not in changes:
                f.seek(setor*2352);changes[setor]=bytearray(f.read(2352))
            changes[setor][24+i:24+i+n]=dados[feito:feito+n]
            feito+=n
    if estouros: raise ValueError('Cenas sem espaço (bloco, usado, limite): %s'%estouros)
    # Larguras das letras acentuadas.
    for i in range(len(ACENTOS)):
        s,j=divmod(LARGURAS+0x80+i,2048);setor=SISTEMA+s
        if setor not in changes:
            f.seek(setor*2352);changes[setor]=bytearray(f.read(2352))
        changes[setor][24+j]=w[0x80+i]
    print('Roteiro: cenas reescritas',total,'| avisos de leiaute',len(avisos))
    return avisos
