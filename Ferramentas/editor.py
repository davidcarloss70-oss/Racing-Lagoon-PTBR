"""Editor do roteiro em português. O inglês é lido da sua imagem, nunca gravado."""
from pathlib import Path
import json,re,sys
import tkinter as tk
from tkinter import ttk,messagebox
import roteiro as R

raiz=Path(__file__).resolve().parents[1]
base=raiz/'ROM/Racing Lagoon (English v1.1).bin'
arquivo=raiz/'Textos/roteiro.json'

janela=tk.Tk()
janela.title('Racing Lagoon PT-BR - editor do roteiro')
janela.geometry('1000x640')
if not base.exists():
    messagebox.showerror('Editor','Coloque a imagem inglesa v1.1 em:\n%s'%base)
    sys.exit(1)
with base.open('rb') as f:
    corpos=list(R.corpos(f,raiz).items())
    larguras=R.larguras(f)
textos=json.loads(arquivo.read_text('utf8'))

busca=tk.StringVar()
topo=ttk.Frame(janela,padding=6);topo.pack(fill='x')
ttk.Label(topo,text='Procurar (inglês ou português):').pack(side='left')
campo=ttk.Entry(topo,textvariable=busca);campo.pack(side='left',fill='x',expand=True,padx=6)

lista=ttk.Treeview(janela,columns=('en','pt'),show='headings',height=15)
lista.heading('en',text='Inglês');lista.heading('pt',text='Português')
lista.pack(fill='both',expand=True,padx=6)

baixo=ttk.Frame(janela,padding=6);baixo.pack(fill='x')
ttk.Label(baixo,text='Inglês:').pack(anchor='w')
original=tk.Text(baixo,height=4,wrap='word',state='disabled');original.pack(fill='x')
ttk.Label(baixo,text='Português (| só importa em menus e textos com quebras fixas):').pack(anchor='w')
novo=tk.Text(baixo,height=4,wrap='word');novo.pack(fill='x')
estado=ttk.Label(baixo);estado.pack(side='left')
atual=[None]

def filtrar(*_):
    lista.delete(*lista.get_children())
    q=busca.get().lower()
    mostrados=0
    for chave,(nome,en,fixo) in corpos:
        pt=textos.get(chave,'')
        if q in en.lower() or q in pt.lower():
            lista.insert('', 'end', iid=chave, values=(en,pt))
            mostrados+=1
            if mostrados>=600: break
    estado.config(text='%d exibidos de %d textos'%(mostrados,len(corpos)))

def escolher(_):
    if not lista.selection(): return
    atual[0]=lista.selection()[0]
    nome,en,fixo=dict(corpos)[atual[0]]
    original.config(state='normal');original.delete('1.0','end')
    original.insert('end',(nome+': ' if nome else '')+en);original.config(state='disabled')
    novo.delete('1.0','end');novo.insert('end',textos.get(atual[0],''))

def salvar():
    chave=atual[0]
    if not chave: return
    texto=novo.get('1.0','end-1c').replace('\n','|')
    try: R.codificar(texto)
    except ValueError as erro:
        messagebox.showerror('Editor',str(erro));return
    fixo=dict(corpos)[chave][2]
    linhas=texto.split('|') if fixo else R.quebrar(texto,larguras)
    if texto: textos[chave]=texto
    else: textos.pop(chave,None)
    arquivo.write_text(json.dumps(textos,ensure_ascii=False,indent=0),'utf-8')
    lista.set(chave,'pt',texto)
    largas=[x for x in linhas if R.medir(x,larguras)>R.LARGURA+16 or len(x)>R.LETRAS]
    estado.config(text='Salvo. %d linha(s)%s'%(len(linhas),' - há linha longa demais!' if largas else ''))

ttk.Button(baixo,text='Salvar (Ctrl+S)',command=salvar).pack(side='right')
janela.bind('<Control-s>',lambda e:salvar())
lista.bind('<<TreeviewSelect>>',escolher)
busca.trace_add('write',filtrar)
filtrar()
janela.mainloop()
