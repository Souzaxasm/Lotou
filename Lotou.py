"""Lotou - lotação de ônibus colaborativa (Python + Tkinter + SQLite). Execute: python lotou.py"""
import hashlib, hmac, os, sqlite3
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, simpledialog, ttk
VALIDADE, INTERVALO = 30, 10  # relato vale 30 min; 1 relato por usuário/linha a cada 10 min
NIVEIS = {1: ("Baixa", "#16a34a"), 2: ("Média", "#f59e0b"), 3: ("Alta", "#dc2626")}

class ErroRegra(Exception):
    """Violação de regra de negócio (mensagem exibível ao usuário)."""

# ------------------------------------------------------------ persistência (SQLite)
class Banco:
    def __init__(self, caminho="lotou.db"):
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row
        self.con.executescript("""
            CREATE TABLE IF NOT EXISTS usuario(id INTEGER PRIMARY KEY, nome TEXT, email TEXT UNIQUE, hash TEXT, admin INT DEFAULT 0);
            CREATE TABLE IF NOT EXISTS linha(id INTEGER PRIMARY KEY, codigo TEXT UNIQUE, origem TEXT, destino TEXT, ativa INT DEFAULT 1);
            CREATE TABLE IF NOT EXISTS relato(id INTEGER PRIMARY KEY, usuario_id INT, linha_id INT, nivel INT, criado_em TEXT, valido INT DEFAULT 1);
            CREATE TABLE IF NOT EXISTS favorita(usuario_id INT, linha_id INT, PRIMARY KEY(usuario_id, linha_id));""")
    def q(self, sql, *args):
        cur = self.con.execute(sql, args)
        self.con.commit()
        return cur

# ------------------------------------------------------------ regras de negócio
class Servico:
    def __init__(self, banco):
        self.b = banco
        if not self.b.q("SELECT 1 FROM usuario WHERE admin=1").fetchone():  # dados iniciais
            self.cadastrar("Administrador", "admin@lotou.com", "admin123", admin=1)
            for c, o, d in [("110", "Rodoviária", "Asa Norte"), ("2201", "Taguatinga", "Plano Piloto"), ("805", "Gama", "Rodoviária")]:
                self.b.q("INSERT INTO linha(codigo,origem,destino) VALUES(?,?,?)", c, o, d)
    @staticmethod
    def _hash(senha, salt=None):
        salt = salt or os.urandom(16)
        return salt.hex() + "$" + hashlib.pbkdf2_hmac("sha256", senha.encode(), salt, 200_000).hex()
    def cadastrar(self, nome, email, senha, admin=0):
        if not nome.strip() or "@" not in email:
            raise ErroRegra("Informe nome e e-mail válidos.")
        if len(senha) < 6:
            raise ErroRegra("A senha deve ter no mínimo 6 caracteres.")
        try:
            self.b.q("INSERT INTO usuario(nome,email,hash,admin) VALUES(?,?,?,?)", nome.strip(), email.strip(), self._hash(senha), admin)
        except sqlite3.IntegrityError:
            raise ErroRegra("Este e-mail já está cadastrado.")
    def login(self, email, senha):
        u = self.b.q("SELECT * FROM usuario WHERE email=?", email.strip()).fetchone()
        if not u or not hmac.compare_digest(self._hash(senha, bytes.fromhex(u["hash"].split("$")[0])), u["hash"]):
            raise ErroRegra("E-mail ou senha incorretos.")
        return u
    def linhas(self, termo="", uid=None, so_fav=False):
        t = f"%{termo.strip()}%"
        sql = ("SELECT l.*, EXISTS(SELECT 1 FROM favorita f WHERE f.linha_id=l.id AND f.usuario_id=?) AS fav FROM linha l "
               "WHERE ativa=1 AND (codigo LIKE ? OR origem LIKE ? OR destino LIKE ?)")
        return [l for l in self.b.q(sql, uid, t, t, t).fetchall() if l["fav"] or not so_fav]
    def estimativa(self, linha_id, agora=None):
        """Retorna (nível|None, qtd_relatos, minutos desde o último relato). Média ponderada pela idade."""
        agora = agora or datetime.now()
        rs = [(r["nivel"], (agora - datetime.fromisoformat(r["criado_em"])).total_seconds() / 60) for r in
              self.b.q("SELECT nivel,criado_em FROM relato WHERE linha_id=? AND valido=1 ORDER BY criado_em DESC", linha_id)]
        atuais = [(n, i) for n, i in rs if i <= VALIDADE]
        if not atuais:
            return None, 0, int(rs[0][1]) if rs else None
        vals, pesos = [n for n, _ in atuais], [max(0.1, 1 - i / VALIDADE) for _, i in atuais]
        if len(vals) >= 3:  # relatos discrepantes da maioria recente (mediana ponderada) pesam metade
            acum, ref = 0, vals[-1]
            for v, p in sorted(zip(vals, pesos)):
                acum += p
                if acum >= sum(pesos) / 2:
                    ref = v
                    break
            pesos = [p / 2 if abs(v - ref) >= 2 else p for v, p in zip(vals, pesos)]
        media = sum(v * p for v, p in zip(vals, pesos)) / sum(pesos)
        return (1 if media <= 1.66 else 2 if media <= 2.33 else 3), len(atuais), int(atuais[0][1])
    def relatar(self, uid, linha_id, nivel, agora=None):
        agora = (agora or datetime.now()).replace(microsecond=0)
        ult = self.b.q("SELECT criado_em FROM relato WHERE usuario_id=? AND linha_id=? ORDER BY criado_em DESC", uid, linha_id).fetchone()
        if ult and agora - datetime.fromisoformat(ult["criado_em"]) < timedelta(minutes=INTERVALO):
            falta = INTERVALO - int((agora - datetime.fromisoformat(ult["criado_em"])).total_seconds() // 60)
            raise ErroRegra(f"Você já relatou esta linha há pouco. Tente de novo em {falta} min.")
        self.b.q("INSERT INTO relato(usuario_id,linha_id,nivel,criado_em) VALUES(?,?,?,?)", uid, linha_id, nivel, agora.isoformat())
    def favoritar(self, uid, linha_id):
        if self.b.q("DELETE FROM favorita WHERE usuario_id=? AND linha_id=?", uid, linha_id).rowcount == 0:
            self.b.q("INSERT INTO favorita VALUES(?,?)", uid, linha_id)
    def _admin(self, u):
        if not u["admin"]:
            raise ErroRegra("Ação restrita a administradores.")
    def nova_linha(self, adm, cod, orig, dest):
        self._admin(adm)
        if not (cod.strip() and orig.strip() and dest.strip()):
            raise ErroRegra("Código, origem e destino são obrigatórios.")
        try:
            self.b.q("INSERT INTO linha(codigo,origem,destino) VALUES(?,?,?)", cod.strip(), orig.strip(), dest.strip())
        except sqlite3.IntegrityError:
            raise ErroRegra("Já existe uma linha com esse código.")
    def desativar(self, adm, linha_id):
        self._admin(adm)
        self.b.q("UPDATE linha SET ativa=0 WHERE id=?", linha_id)
    def invalidar_ultimo(self, adm, linha_id):
        self._admin(adm)
        self.b.q("UPDATE relato SET valido=0 WHERE id=(SELECT id FROM relato WHERE linha_id=? AND valido=1 ORDER BY criado_em DESC LIMIT 1)", linha_id)

# ------------------------------------------------------------ interface gráfica (Tkinter)
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lotou")
        self.geometry("720x440")
        self.s, self.u = Servico(Banco()), None
        self.tela_login()
    def limpar(self):
        for w in self.winfo_children():
            w.destroy()
    def tela_login(self):
        self.limpar()
        self.u = None
        f = ttk.Frame(self, padding=30)
        f.pack(expand=True)
        ttk.Label(f, text="🚌 Lotou", font=("Segoe UI", 22, "bold")).grid(columnspan=2, pady=10)
        v = {}
        for i, (k, r) in enumerate([("nome", "Nome (só p/ cadastro)"), ("email", "E-mail"), ("senha", "Senha")]):
            ttk.Label(f, text=r).grid(row=i + 1, column=0, sticky="w", pady=3)
            v[k] = tk.StringVar()
            ttk.Entry(f, textvariable=v[k], show="*" if k == "senha" else "", width=28).grid(row=i + 1, column=1)
        def entrar(cadastrar):
            try:
                if cadastrar:
                    self.s.cadastrar(v["nome"].get(), v["email"].get(), v["senha"].get())
                self.u = self.s.login(v["email"].get(), v["senha"].get())
                self.tela_principal()
            except ErroRegra as e:
                messagebox.showerror("Lotou", str(e))
        ttk.Button(f, text="Entrar", command=lambda: entrar(False)).grid(row=4, column=0, pady=12)
        ttk.Button(f, text="Cadastrar", command=lambda: entrar(True)).grid(row=4, column=1)
    def tela_principal(self):
        self.limpar()
        topo = ttk.Frame(self, padding=8)
        topo.pack(fill="x")
        self.busca, self.fav = tk.StringVar(), tk.IntVar()
        ttk.Entry(topo, textvariable=self.busca, width=24).pack(side="left")
        ttk.Button(topo, text="Buscar", command=self.atualizar).pack(side="left", padx=4)
        ttk.Checkbutton(topo, text="Só favoritas", variable=self.fav, command=self.atualizar).pack(side="left", padx=8)
        ttk.Button(topo, text="Sair", command=self.tela_login).pack(side="right")
        ttk.Label(topo, text=f"Olá, {self.u['nome']}").pack(side="right", padx=8)
        self.tv = ttk.Treeview(self, columns=("cod", "rota", "lot", "info"), show="headings")
        for c, t, w in [("cod", "Linha", 70), ("rota", "Rota", 210), ("lot", "Lotação", 170), ("info", "Atualização", 200)]:
            self.tv.heading(c, text=t)
            self.tv.column(c, width=w)
        for n, (_, cor) in NIVEIS.items():
            self.tv.tag_configure(str(n), foreground=cor)
        self.tv.tag_configure("0", foreground="#94a3b8")
        self.tv.pack(fill="both", expand=True, padx=8)
        bt = ttk.Frame(self, padding=8)
        bt.pack(fill="x")
        acoes = [("Informar lotação", self.relatar), ("★ Favoritar", lambda: self.agir(self.s.favoritar, self.u["id"]))]
        if self.u["admin"]:
            acoes += [("Nova linha", self.nova_linha), ("Desativar", lambda: self.agir(self.s.desativar, self.u)),
                      ("Invalidar último relato", lambda: self.agir(self.s.invalidar_ultimo, self.u))]
        for t, c in acoes:
            ttk.Button(bt, text=t, command=c).pack(side="left", padx=3)
        self.atualizar()
    def atualizar(self):
        self.tv.delete(*self.tv.get_children())
        for l in self.s.linhas(self.busca.get(), self.u["id"], self.fav.get()):
            n, q, m = self.s.estimativa(l["id"])
            if n:
                lot, info, tag = f"LOTAÇÃO {NIVEIS[n][0].upper()}", f"há {m} min · {q} relato(s)", str(n)
            else:
                lot, info, tag = "SEM INFORMAÇÃO RECENTE", "nenhum relato" if m is None else f"último há {m} min", "0"
            self.tv.insert("", "end", iid=l["id"], tags=(tag,), values=(("★ " if l["fav"] else "") + l["codigo"], f"{l['origem']} → {l['destino']}", lot, info))
    def agir(self, f, *args):
        """Executa uma ação sobre a linha selecionada, exibindo erros de regra."""
        if not self.tv.selection():
            return messagebox.showinfo("Lotou", "Selecione uma linha.")
        try:
            f(*args, int(self.tv.selection()[0]))
        except ErroRegra as e:
            messagebox.showerror("Lotou", str(e))
        self.atualizar()
    def relatar(self):
        if not self.tv.selection():
            return messagebox.showinfo("Lotou", "Selecione uma linha.")
        d = tk.Toplevel(self)
        d.title("Como está a lotação agora?")
        d.grab_set()
        for n, (nome, cor) in NIVEIS.items():
            tk.Button(d, text=nome, bg=cor, fg="white", width=22, command=lambda n=n: (d.destroy(), self.agir(
                lambda lid: self.s.relatar(self.u["id"], lid, n)))).pack(padx=24, pady=6)
    def nova_linha(self):
        dados = [simpledialog.askstring("Nova linha", p, parent=self) or "" for p in ("Código", "Origem", "Destino")]
        try:
            self.s.nova_linha(self.u, *dados)
        except ErroRegra as e:
            messagebox.showerror("Lotou", str(e))
        self.atualizar()

if __name__ == "__main__":
    App().mainloop()
