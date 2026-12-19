import Nully as n
import tempfile
from unittest.mock import patch
def filhos(w):
    for c in w.winfo_children():
        yield c
        yield from filhos(c)

def interface(w):
    w.withdraw()
    itens=list(filhos(w))
    botoes={c['text']:c for c in itens if isinstance(c,n.ttk.Button)}
    entrada,saida=[c for c in itens if isinstance(c,n.tk.Text)]
    next(c for c in itens if isinstance(c,n.ttk.Checkbutton)).invoke()
    def enviar(t):
        entrada.insert('1.0',t)
        botoes['Perguntar à Nully'].invoke()
        w.after(300,w.quit)
        n.tk.Misc.mainloop(w)
    with patch.object(n,'conversar',return_value='Vale Azul') as modelo:
        enviar('Minha cidade é Vale Azul')
        enviar('Qual minha cidade?')
        assert modelo.call_args.args[1]==[('Minha cidade é Vale Azul','Vale Azul')]
        assert saida.get('1.0','end-1c')=='Vale Azul'
        botoes['Nova conversa'].invoke()
        enviar('Qual minha cidade?')
        assert not modelo.call_args.args[1]
    w.destroy()

with tempfile.TemporaryDirectory() as pasta:
    p=n.Path(pasta)
    with n.closing(n.banco(p)) as d, patch.object(n.tk.Tk,'mainloop',interface):
        n.iniciar(d,p)
print('OK')
