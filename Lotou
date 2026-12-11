import os, sys, unittest
from datetime import datetime, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from lotou.database import Banco
from lotou.models import Nivel
from lotou.services import (AutenticacaoService, EstimativaService, ErroRegra,
                            LinhaService, RelatoService, popular_dados_iniciais)

T0 = datetime(2026, 12, 10, 8, 0, 0)


class Base(unittest.TestCase):
    def setUp(self):
        self.banco = Banco(":memory:")
        popular_dados_iniciais(self.banco)
        self.auth = AutenticacaoService(self.banco)
        self.admin = self.auth.login("admin@lotou.com", "admin123")
        self.ana = self.auth.cadastrar("Ana", "ana@x.com", "senha123", agora=T0)
        self.bia = self.auth.cadastrar("Bia", "bia@x.com", "senha123", agora=T0)
        self.cadu = self.auth.cadastrar("Cadu", "cadu@x.com", "senha123", agora=T0)
        self.linha = self.banco.listar_linhas("110")[0]
        self.rel, self.est = RelatoService(self.banco), EstimativaService(self.banco)


class TestAutenticacao(Base):
    def test_login_ok_e_erro(self):
        self.assertEqual(self.auth.login("ana@x.com", "senha123").nome, "Ana")
        with self.assertRaises(ErroRegra):
            self.auth.login("ana@x.com", "errada")

    def test_email_duplicado_e_senha_curta(self):
        with self.assertRaises(ErroRegra):
            self.auth.cadastrar("Ana2", "ana@x.com", "senha123")
        with self.assertRaises(ErroRegra):
            self.auth.cadastrar("Novo", "n@x.com", "123")

    def test_senha_nao_fica_em_texto_puro(self):
        _, h = self.banco.buscar_usuario_por_email("ana@x.com")
        self.assertNotIn("senha123", h)


class TestEstimativa(Base):
    def test_sem_relatos_e_sem_informacao_recente(self):
        e = self.est.calcular(self.linha.id, T0)
        self.assertTrue(e.desatualizada)
        self.assertEqual(e.qtd_relatos, 0)

    def test_um_relato_define_nivel(self):
        self.rel.enviar(self.ana, self.linha.id, Nivel.ALTA, T0)
        e = self.est.calcular(self.linha.id, T0 + timedelta(minutes=8))
        self.assertEqual(e.nivel, Nivel.ALTA)
        self.assertEqual(e.minutos_desde_atualizacao(T0 + timedelta(minutes=8)), 8)

    def test_relato_expira_apos_30_min(self):
        self.rel.enviar(self.ana, self.linha.id, Nivel.ALTA, T0)
        e = self.est.calcular(self.linha.id, T0 + timedelta(minutes=31))
        self.assertTrue(e.desatualizada)
        self.assertEqual(e.atualizada_em, T0)  # mostra horário do último relato conhecido

    def test_recentes_pesam_mais(self):
        self.rel.enviar(self.ana, self.linha.id, Nivel.BAIXA, T0)                        # velho
        self.rel.enviar(self.bia, self.linha.id, Nivel.ALTA, T0 + timedelta(minutes=25))  # recente
        e = self.est.calcular(self.linha.id, T0 + timedelta(minutes=26))
        self.assertEqual(e.nivel, Nivel.ALTA)

    def test_invalidado_sai_do_calculo(self):
        rid = self.rel.enviar(self.ana, self.linha.id, Nivel.ALTA, T0)
        self.rel.invalidar(self.admin, rid)
        self.assertTrue(self.est.calcular(self.linha.id, T0).desatualizada)

    def test_discrepante_tem_peso_reduzido(self):
        for u in (self.ana, self.bia):
            self.rel.enviar(u, self.linha.id, Nivel.BAIXA, T0)
        self.rel.enviar(self.cadu, self.linha.id, Nivel.ALTA, T0)
        self.assertEqual(self.est.calcular(self.linha.id, T0).nivel, Nivel.BAIXA)


class TestRelatos(Base):
    def test_limite_de_10_minutos(self):
        self.rel.enviar(self.ana, self.linha.id, Nivel.MEDIA, T0)
        with self.assertRaises(ErroRegra):
            self.rel.enviar(self.ana, self.linha.id, Nivel.MEDIA, T0 + timedelta(minutes=5))
        self.rel.enviar(self.ana, self.linha.id, Nivel.MEDIA, T0 + timedelta(minutes=10))

    def test_passageiro_nao_invalida(self):
        rid = self.rel.enviar(self.ana, self.linha.id, Nivel.MEDIA, T0)
        with self.assertRaises(ErroRegra):
            self.rel.invalidar(self.ana, rid)

    def test_historico_do_usuario(self):
        self.rel.enviar(self.ana, self.linha.id, Nivel.MEDIA, T0)
        self.assertEqual(len(self.banco.relatos_do_usuario(self.ana.id)), 1)


class TestLinhas(Base):
    def test_admin_cadastra_e_desativa(self):
        svc = LinhaService(self.banco)
        lid = svc.cadastrar(self.admin, "0.100", "Linha 0.100", "Sobradinho", "Rodoviária")
        linha = self.banco.buscar_linha(lid)
        svc.desativar(self.admin, linha)
        self.assertEqual(self.banco.listar_linhas("0.100"), [])

    def test_passageiro_nao_cadastra(self):
        with self.assertRaises(ErroRegra):
            LinhaService(self.banco).cadastrar(self.ana, "1", "x", "a", "b")

    def test_favoritas(self):
        self.assertTrue(self.banco.alternar_favorita(self.ana.id, self.linha.id))
        self.assertEqual(len(self.banco.listar_favoritas(self.ana.id)), 1)
        self.assertFalse(self.banco.alternar_favorita(self.ana.id, self.linha.id))

    def test_persistencia_em_arquivo(self):
        import tempfile
        d = tempfile.mkdtemp(); p = os.path.join(d, "t.db")
        b1 = Banco(p); popular_dados_iniciais(b1); b1.con.close()
        self.assertEqual(len(Banco(p).listar_linhas()), 3)


if __name__ == "__main__":
    unittest.main()

__pycache__/
*.pyc
lotou.db
.venv/

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from lotou.gui import main

if __name__ == "__main__":
    main()

# Lotou — lotação de ônibus colaborativa

Projeto Computacional · CEUB · Dérick Dixon Xavier Rodrigues, Arthur Souza Mendes, Arthur Moura Campos.

Aplicativo desktop (Python + Tkinter) em que passageiros consultam e relatam a lotação de linhas de ônibus. A estimativa por linha (baixa, média ou alta) é calculada a partir dos relatos recentes, com validade de 30 minutos. Adaptado do projeto de Engenharia de Software (requisitos RF01–RF14).

## Como executar
Requer Python 3.10+ com Tkinter (já incluso no instalador do python.org para Windows/macOS; no Linux: `sudo apt install python3-tk`).

```
python main.py
```
O banco `lotou.db` (SQLite) é criado na primeira execução, com uma conta de administrador (`admin@lotou.com` / `admin123`) e três linhas de exemplo (110, 2201, 805).

## Testes
```
python -m unittest discover -s tests -v
```

## Estrutura
```
main.py                  ponto de entrada
src/lotou/models.py      classes de domínio (Usuario, Linha, Veiculo, Relato, Estimativa, Nivel)
src/lotou/database.py    persistência SQLite (classe Banco)
src/lotou/services.py    regras de negócio (autenticação, relatos, estimativa, linhas)
src/lotou/gui.py         interface gráfica Tkinter
tests/test_regras.py     testes automatizados das regras
docs/diagrama_de_classes.png / .mmd   diagrama de classes (Mermaid renderiza no GitHub)
```

## Regras principais
- Relato válido por 30 min; estimativa = média ponderada (relatos recentes pesam mais); até 1,66 baixa, até 2,33 média, acima alta.
- Máximo de 1 relato por usuário por linha a cada 10 minutos.
- Relatos muito discrepantes da maioria têm peso reduzido; o administrador pode invalidar relatos.
- Sem relato válido nos últimos 30 min: "Sem informação recente".
- Senhas guardadas com hash PBKDF2-SHA256 e salt.

# Nenhuma dependência externa: o projeto usa apenas a biblioteca padrão do Python 3.10+
# (tkinter, sqlite3, hashlib, hmac, datetime, dataclasses, enum, unittest).

classDiagram
    direction LR
    class Nivel {
        <<enumeration>>
        BAIXA = 1
        MEDIA = 2
        ALTA = 3
        +rotulo() str
    }
    class Usuario {
        +int id
        +str nome
        +str email
        +str perfil
        +datetime criado_em
        +eh_admin() bool
    }
    class Linha {
        +int id
        +str codigo
        +str nome
        +str origem
        +str destino
        +bool ativa
        +descricao() str
    }
    class Veiculo {
        +int id
        +int linha_id
        +str identificador
        +bool ativo
    }
    class Relato {
        +int id
        +int usuario_id
        +int linha_id
        +Nivel nivel
        +datetime criado_em
        +bool valido
    }
    class Estimativa {
        +int linha_id
        +Nivel nivel
        +int qtd_relatos
        +datetime atualizada_em
        +desatualizada() bool
        +minutos_desde_atualizacao(agora) int
    }
    class Banco {
        +inserir_usuario()
        +inserir_linha()
        +inserir_relato()
        +relatos_da_linha()
        +alternar_favorita()
        +listar_favoritas()
    }
    class AutenticacaoService {
        +cadastrar(nome, email, senha) Usuario
        +login(email, senha) Usuario
    }
    class RelatoService {
        +enviar(usuario, linha_id, nivel) int
        +invalidar(admin, relato_id)
    }
    class EstimativaService {
        +calcular(linha_id, agora) Estimativa
    }
    class LinhaService {
        +cadastrar(admin, ...) int
        +editar(admin, linha)
        +desativar(admin, linha)
        +buscar(termo) list
        +cadastrar_veiculo(admin, linha_id, id)
    }
    class App {
        +usuario
        +abrir_sessao(usuario)
        +sair()
    }
    Linha "1" --> "0..*" Veiculo : possui
    Usuario "1" --> "0..*" Relato : envia
    Linha "1" --> "0..*" Relato : recebe
    Linha "1" --> "0..1" Estimativa : tem
    class Favorita {
        +int usuario_id
        +int linha_id
    }
    Usuario "1" --> "0..*" Favorita : marca
    Linha "1" --> "0..*" Favorita : é marcada
    Relato --> Nivel
    Estimativa --> Nivel
    AutenticacaoService ..> Banco
    RelatoService ..> Banco
    EstimativaService ..> Banco
    LinhaService ..> Banco
    EstimativaService ..> Estimativa : cria
    App --> AutenticacaoService
    App --> RelatoService
    App --> EstimativaService
    App --> LinhaService

"""Lotou - lotação de ônibus colaborativa (Projeto Computacional)."""

"""Regras de negócio do Lotou (seção 9 do relatório de Engenharia de Software)."""
import hashlib
import hmac
import os
from datetime import datetime, timedelta
from typing import Optional

from .database import Banco
from .models import Estimativa, Linha, Nivel, Usuario

VALIDADE_MIN = 30          # relato é atual por 30 minutos
INTERVALO_RELATO_MIN = 10  # 1 relato por usuário/linha a cada 10 minutos
LIMITE_BAIXA = 1.66        # até 1,66 -> baixa
LIMITE_MEDIA = 2.33        # até 2,33 -> média; acima -> alta


class ErroRegra(Exception):
    """Violação de regra de negócio; a mensagem pode ser mostrada ao usuário."""


def _agora(agora: Optional[datetime]) -> datetime:
    return agora or datetime.now().replace(microsecond=0)


# ------------------------------------------------------------------ autenticação
def gerar_hash(senha: str, salt: Optional[bytes] = None) -> str:
    salt = salt or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", senha.encode(), salt, 200_000)
    return salt.hex() + "$" + h.hex()


def conferir_senha(senha: str, armazenado: str) -> bool:
    salt_hex, h_hex = armazenado.split("$")
    novo = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(salt_hex), 200_000)
    return hmac.compare_digest(novo.hex(), h_hex)


class AutenticacaoService:
    def __init__(self, banco: Banco):
        self.banco = banco

    def cadastrar(self, nome: str, email: str, senha: str, perfil="passageiro", agora=None) -> Usuario:
        nome, email = nome.strip(), email.strip()
        if not nome or "@" not in email:
            raise ErroRegra("Informe um nome e um e-mail válido.")
        if len(senha) < 6:
            raise ErroRegra("A senha deve ter pelo menos 6 caracteres.")
        if self.banco.buscar_usuario_por_email(email):
            raise ErroRegra("Este e-mail já está cadastrado.")
        uid = self.banco.inserir_usuario(nome, email, gerar_hash(senha), perfil, _agora(agora))
        return self.banco.buscar_usuario(uid)

    def login(self, email: str, senha: str) -> Usuario:
        achado = self.banco.buscar_usuario_por_email(email.strip())
        if not achado or not conferir_senha(senha, achado[1]):
            raise ErroRegra("E-mail ou senha incorretos.")
        return achado[0]


# ------------------------------------------------------------------ estimativa
class EstimativaService:
    def __init__(self, banco: Banco):
        self.banco = banco

    @staticmethod
    def _peso(idade_min: float) -> float:
        """Peso diminui linearmente com a idade do relato (mínimo 0,1)."""
        return max(0.1, 1 - idade_min / VALIDADE_MIN)

    @staticmethod
    def _nivel_da_media(media: float) -> Nivel:
        if media <= LIMITE_BAIXA:
            return Nivel.BAIXA
        if media <= LIMITE_MEDIA:
            return Nivel.MEDIA
        return Nivel.ALTA

    @staticmethod
    def _mediana_ponderada(valores, pesos) -> int:
        total, acumulado = sum(pesos), 0.0
        for v, p in sorted(zip(valores, pesos)):
            acumulado += p
            if acumulado >= total / 2:
                return v
        return valores[-1]

    def calcular(self, linha_id: int, agora: Optional[datetime] = None) -> Estimativa:
        agora = _agora(agora)
        todos = self.banco.relatos_da_linha(linha_id, somente_validos=True)
        ultimo = todos[0].criado_em if todos else None
        atuais = [r for r in todos if agora - r.criado_em <= timedelta(minutes=VALIDADE_MIN)]
        if not atuais:
            return Estimativa(linha_id, None, 0, ultimo)

        pesos = [self._peso((agora - r.criado_em).total_seconds() / 60) for r in atuais]
        valores = [int(r.nivel) for r in atuais]
        media = sum(p * v for p, v in zip(pesos, valores)) / sum(pesos)

        # Relatos muito discrepantes da maioria recente têm peso reduzido (regra 9.3)
        if len(atuais) >= 3:
            ref = self._mediana_ponderada(valores, pesos)  # referência = maioria recente
            pesos = [p * 0.5 if abs(v - ref) >= 2 else p for p, v in zip(pesos, valores)]
            media = sum(p * v for p, v in zip(pesos, valores)) / sum(pesos)

        return Estimativa(linha_id, self._nivel_da_media(media), len(atuais), atuais[0].criado_em)


# ------------------------------------------------------------------ relatos
class RelatoService:
    def __init__(self, banco: Banco):
        self.banco = banco

    def enviar(self, usuario: Usuario, linha_id: int, nivel: Nivel, agora=None) -> int:
        agora = _agora(agora)
        linha = self.banco.buscar_linha(linha_id)
        if not linha or not linha.ativa:
            raise ErroRegra("Linha não encontrada ou desativada.")
        ultimo = self.banco.ultimo_relato_do_usuario(usuario.id, linha_id)
        if ultimo and agora - ultimo.criado_em < timedelta(minutes=INTERVALO_RELATO_MIN):
            falta = INTERVALO_RELATO_MIN - int((agora - ultimo.criado_em).total_seconds() // 60)
            raise ErroRegra(f"Você já relatou esta linha há pouco. Tente de novo em {falta} min.")
        return self.banco.inserir_relato(usuario.id, linha_id, nivel, agora)

    def invalidar(self, admin: Usuario, relato_id: int):
        if not admin.eh_admin:
            raise ErroRegra("Apenas administradores podem invalidar relatos.")
        self.banco.invalidar_relato(relato_id)


# ------------------------------------------------------------------ linhas
class LinhaService:
    def __init__(self, banco: Banco):
        self.banco = banco

    def _exigir_admin(self, usuario: Usuario):
        if not usuario.eh_admin:
            raise ErroRegra("Ação restrita a administradores.")

    def cadastrar(self, admin: Usuario, codigo, nome, origem, destino) -> int:
        self._exigir_admin(admin)
        if not codigo.strip() or not origem.strip() or not destino.strip():
            raise ErroRegra("Código, origem e destino são obrigatórios.")
        try:
            return self.banco.inserir_linha(codigo.strip(), nome.strip() or codigo.strip(),
                                            origem.strip(), destino.strip())
        except Exception:
            raise ErroRegra("Já existe uma linha com esse código.")

    def editar(self, admin: Usuario, linha: Linha):
        self._exigir_admin(admin)
        self.banco.atualizar_linha(linha.id, linha.codigo, linha.nome, linha.origem, linha.destino, linha.ativa)

    def desativar(self, admin: Usuario, linha: Linha):
        linha.ativa = False
        self.editar(admin, linha)

    def buscar(self, termo: str):
        return self.banco.listar_linhas(termo.strip())

    def cadastrar_veiculo(self, admin: Usuario, linha_id: int, identificador: str) -> int:
        self._exigir_admin(admin)
        if not identificador.strip():
            raise ErroRegra("Informe o identificador do veículo.")
        return self.banco.inserir_veiculo(linha_id, identificador.strip())

    def desativar_veiculo(self, admin: Usuario, veiculo):
        self._exigir_admin(admin)
        self.banco.atualizar_veiculo(veiculo.id, veiculo.identificador, False)


def popular_dados_iniciais(banco: Banco):
    """Cria admin e linhas de exemplo na primeira execução."""
    if banco.buscar_usuario_por_email("admin@lotou.com"):
        return
    auth = AutenticacaoService(banco)
    auth.cadastrar("Administrador", "admin@lotou.com", "admin123", perfil="admin")
    for cod, orig, dest in [("110", "Rodoviária", "Asa Norte"),
                            ("2201", "Taguatinga", "Plano Piloto"),
                            ("805", "Gama", "Rodoviária")]:
        banco.inserir_linha(cod, f"Linha {cod}", orig, dest)

"""Interface gráfica (Tkinter) do Lotou."""
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, ttk

from .database import Banco
from .models import Nivel
from .services import (AutenticacaoService, ErroRegra, EstimativaService, LinhaService,
                       RelatoService, popular_dados_iniciais)

AZUL, FUNDO = "#1d4ed8", "#f8fafc"
COR_NIVEL = {Nivel.BAIXA: "#16a34a", Nivel.MEDIA: "#f59e0b", Nivel.ALTA: "#dc2626"}
COR_SEM_INFO = "#94a3b8"


def texto_estimativa(est, agora=None):
    """Devolve (rótulo, cor, detalhe) para exibir uma estimativa."""
    agora = agora or datetime.now()
    if est.desatualizada:
        ult = est.atualizada_em
        detalhe = f"Último relato conhecido: {ult:%d/%m %H:%M}" if ult else "Nenhum relato ainda"
        return "SEM INFORMAÇÃO RECENTE", COR_SEM_INFO, detalhe
    mins = est.minutos_desde_atualizacao(agora)
    plural = "relato" if est.qtd_relatos == 1 else "relatos"
    return (f"LOTAÇÃO {est.nivel.rotulo.upper()}", COR_NIVEL[est.nivel],
            f"Atualizado há {mins} min · baseado em {est.qtd_relatos} {plural}")


class FormDialog(tk.Toplevel):
    """Formulário genérico: campos = [(chave, rótulo, é_senha)]."""

    def __init__(self, pai, titulo, campos, valores=None):
        super().__init__(pai)
        self.title(titulo)
        self.resizable(False, False)
        self.transient(pai)
        self.resultado = None
        self.vars = {}
        valores = valores or {}
        for i, (chave, rotulo, senha) in enumerate(campos):
            ttk.Label(self, text=rotulo).grid(row=i, column=0, sticky="w", padx=10, pady=4)
            var = tk.StringVar(value=valores.get(chave, ""))
            ttk.Entry(self, textvariable=var, show="*" if senha else "", width=30).grid(row=i, column=1, padx=10, pady=4)
            self.vars[chave] = var
        bt = ttk.Frame(self)
        bt.grid(row=len(campos), column=0, columnspan=2, pady=10)
        ttk.Button(bt, text="Salvar", command=self._ok).pack(side="left", padx=5)
        ttk.Button(bt, text="Cancelar", command=self.destroy).pack(side="left", padx=5)
        self.grab_set()
        self.wait_window()

    def _ok(self):
        self.resultado = {k: v.get() for k, v in self.vars.items()}
        self.destroy()


class DialogRelato(tk.Toplevel):
    OPCOES = [(Nivel.BAIXA, "Baixa", "Há lugares sentados"),
              (Nivel.MEDIA, "Média", "Só em pé, com espaço"),
              (Nivel.ALTA, "Alta", "Lotado, difícil entrar")]

    def __init__(self, pai):
        super().__init__(pai)
        self.title("Informar lotação")
        self.transient(pai)
        self.nivel = None
        self.escolha = tk.IntVar(value=0)
        ttk.Label(self, text="Como está a lotação agora?", font=("Segoe UI", 12, "bold")).pack(padx=16, pady=(14, 6))
        for nivel, nome, desc in self.OPCOES:
            tk.Radiobutton(self, text=f"{nome} — {desc}", variable=self.escolha, value=int(nivel),
                           fg=COR_NIVEL[nivel], anchor="w", font=("Segoe UI", 10)).pack(fill="x", padx=16, pady=3)
        ttk.Button(self, text="Enviar relato", command=self._enviar).pack(pady=12)
        self.grab_set()
        self.wait_window()

    def _enviar(self):
        if not self.escolha.get():
            messagebox.showwarning("Lotou", "Escolha um nível de lotação.", parent=self)
            return
        self.nivel = Nivel(self.escolha.get())
        self.destroy()


class TelaLinha(tk.Toplevel):
    """Detalhe da linha: lotação estimada, favoritar e informar lotação (RF02, RF03, RF05, RF08)."""

    def __init__(self, app, linha):
        super().__init__(app)
        self.app, self.linha = app, linha
        self.title(f"Linha {linha.codigo}")
        self.geometry("360x320")
        self.configure(bg=FUNDO)
        tk.Label(self, text=f"Linha {linha.codigo}", font=("Segoe UI", 16, "bold"), bg=FUNDO).pack(anchor="w", padx=16, pady=(14, 0))
        tk.Label(self, text=linha.descricao, bg=FUNDO).pack(anchor="w", padx=16)
        self.lbl_nivel = tk.Label(self, font=("Segoe UI", 13, "bold"), height=3)
        self.lbl_nivel.pack(fill="x", padx=16, pady=14)
        self.lbl_info = tk.Label(self, bg=FUNDO, fg="#475569")
        self.lbl_info.pack(anchor="w", padx=16)
        ttk.Button(self, text="Informar lotação", command=self.informar).pack(fill="x", padx=16, pady=(16, 4))
        self.btn_fav = ttk.Button(self, command=self.favoritar)
        self.btn_fav.pack(fill="x", padx=16, pady=4)
        self.atualizar()

    def atualizar(self):
        est = self.app.estimativas.calcular(self.linha.id)
        rotulo, cor, detalhe = texto_estimativa(est)
        self.lbl_nivel.config(text=rotulo, bg=cor, fg="white")
        self.lbl_info.config(text=detalhe)
        fav = self.app.banco.eh_favorita(self.app.usuario.id, self.linha.id)
        self.btn_fav.config(text="★ Remover das favoritas" if fav else "☆ Favoritar")

    def informar(self):
        dlg = DialogRelato(self)
        if dlg.nivel is None:
            return
        try:
            self.app.relatos.enviar(self.app.usuario, self.linha.id, dlg.nivel)
        except ErroRegra as e:
            messagebox.showwarning("Lotou", str(e), parent=self)
            return
        messagebox.showinfo("Lotou", "Relato enviado! Obrigado por ajudar outros passageiros.", parent=self)
        self.atualizar()
        self.app.atualizar_telas()

    def favoritar(self):
        self.app.banco.alternar_favorita(self.app.usuario.id, self.linha.id)
        self.atualizar()
        self.app.atualizar_telas()


def criar_tree(pai, colunas, larguras, altura=12):
    tree = ttk.Treeview(pai, columns=[c[0] for c in colunas], show="headings", height=altura, selectmode="browse")
    for (chave, titulo), larg in zip(colunas, larguras):
        tree.heading(chave, text=titulo)
        tree.column(chave, width=larg, anchor="w")
    return tree


class TelaLogin(ttk.Frame):
    def __init__(self, app):
        super().__init__(app, padding=30)
        self.app = app
        ttk.Label(self, text="Lotou", font=("Segoe UI", 28, "bold"), foreground=AZUL).pack(anchor="w")
        ttk.Label(self, text="Saiba se o ônibus está cheio antes de embarcar").pack(anchor="w", pady=(0, 20))
        self.email, self.senha = tk.StringVar(), tk.StringVar()
        ttk.Label(self, text="E-mail").pack(anchor="w")
        ttk.Entry(self, textvariable=self.email, width=36).pack(fill="x", pady=(0, 8))
        ttk.Label(self, text="Senha").pack(anchor="w")
        e = ttk.Entry(self, textvariable=self.senha, show="*")
        e.pack(fill="x", pady=(0, 12))
        e.bind("<Return>", lambda _e: self.entrar())
        ttk.Button(self, text="Entrar", command=self.entrar).pack(fill="x")
        ttk.Button(self, text="Não tem conta? Criar conta", command=self.cadastrar).pack(pady=8)
        ttk.Label(self, text="Administrador de teste: admin@lotou.com / admin123", foreground="#64748b").pack(side="bottom")

    def entrar(self):
        try:
            usuario = self.app.auth.login(self.email.get(), self.senha.get())
        except ErroRegra as e:
            messagebox.showerror("Lotou", str(e))
            return
        self.app.abrir_sessao(usuario)

    def cadastrar(self):
        dlg = FormDialog(self.app, "Criar conta",
                         [("nome", "Nome", False), ("email", "E-mail", False), ("senha", "Senha (mín. 6)", True)])
        if not dlg.resultado:
            return
        try:
            self.app.auth.cadastrar(**dlg.resultado)
        except ErroRegra as e:
            messagebox.showerror("Lotou", str(e))
            return
        messagebox.showinfo("Lotou", "Conta criada! Faça login para continuar.")


class TelaPassageiro(ttk.Frame):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True)

        # --- Buscar
        self.aba_busca = ttk.Frame(nb, padding=10)
        nb.add(self.aba_busca, text="Buscar")
        self.termo = tk.StringVar()
        linha = ttk.Frame(self.aba_busca)
        linha.pack(fill="x")
        ent = ttk.Entry(linha, textvariable=self.termo)
        ent.pack(side="left", fill="x", expand=True)
        ent.bind("<Return>", lambda _e: self.buscar())
        ttk.Button(linha, text="Buscar", command=self.buscar).pack(side="left", padx=6)
        self.tree_busca = self._tree_linhas(self.aba_busca)

        # --- Favoritas
        self.aba_fav = ttk.Frame(nb, padding=10)
        nb.add(self.aba_fav, text="Favoritas")
        self.tree_fav = self._tree_linhas(self.aba_fav)

        # --- Histórico
        aba_hist = ttk.Frame(nb, padding=10)
        nb.add(aba_hist, text="Histórico")
        self.tree_hist = criar_tree(aba_hist, [("linha", "Linha"), ("nivel", "Lotação"), ("quando", "Enviado em"), ("valido", "Situação")],
                                    [90, 90, 150, 90])
        self.tree_hist.pack(fill="both", expand=True)

        # --- Perfil
        aba_perfil = ttk.Frame(nb, padding=20)
        nb.add(aba_perfil, text="Perfil")
        u = app.usuario
        ttk.Label(aba_perfil, text=u.nome, font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(aba_perfil, text=u.email).pack(anchor="w", pady=(0, 16))
        ttk.Button(aba_perfil, text="Sair", command=app.sair).pack(anchor="w")

        self.atualizar()

    def _tree_linhas(self, pai):
        tree = criar_tree(pai, [("linha", "Linha"), ("rota", "Rota"), ("lotacao", "Lotação")], [70, 190, 120])
        tree.pack(fill="both", expand=True, pady=8)
        tree.bind("<Double-1>", lambda _e, t=tree: self.abrir(t))
        ttk.Button(pai, text="Abrir linha selecionada", command=lambda t=tree: self.abrir(t)).pack(anchor="e")
        return tree

    def _preencher_linhas(self, tree, linhas):
        tree.delete(*tree.get_children())
        for l in linhas:
            est = self.app.estimativas.calcular(l.id)
            rotulo = "Sem info recente" if est.desatualizada else est.nivel.rotulo
            tree.insert("", "end", iid=str(l.id), values=(l.codigo, l.descricao, rotulo))

    def buscar(self):
        self._preencher_linhas(self.tree_busca, self.app.linhas.buscar(self.termo.get()))

    def abrir(self, tree):
        sel = tree.selection()
        if not sel:
            messagebox.showinfo("Lotou", "Selecione uma linha na lista.")
            return
        linha = self.app.banco.buscar_linha(int(sel[0]))
        TelaLinha(self.app, linha)

    def atualizar(self):
        self.buscar()
        self._preencher_linhas(self.tree_fav, self.app.banco.listar_favoritas(self.app.usuario.id))
        self.tree_hist.delete(*self.tree_hist.get_children())
        for r in self.app.banco.relatos_do_usuario(self.app.usuario.id):
            linha = self.app.banco.buscar_linha(r.linha_id)
            self.tree_hist.insert("", "end", values=(linha.codigo, r.nivel.rotulo,
                                                      f"{r.criado_em:%d/%m/%Y %H:%M}", "Válido" if r.valido else "Invalidado"))


class TelaAdmin(ttk.Frame):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True)

        # --- Linhas
        aba = ttk.Frame(nb, padding=10)
        nb.add(aba, text="Linhas")
        self.tree_linhas = criar_tree(aba, [("cod", "Código"), ("rota", "Rota"), ("ativa", "Ativa")], [80, 220, 60])
        self.tree_linhas.pack(fill="both", expand=True)
        bt = ttk.Frame(aba)
        bt.pack(anchor="e", pady=6)
        for txt, cmd in [("Nova", self.nova_linha), ("Editar", self.editar_linha), ("Desativar", self.desativar_linha)]:
            ttk.Button(bt, text=txt, command=cmd).pack(side="left", padx=3)

        # --- Veículos
        aba_v = ttk.Frame(nb, padding=10)
        nb.add(aba_v, text="Veículos")
        self.combo_v = ttk.Combobox(aba_v, state="readonly")
        self.combo_v.pack(fill="x")
        self.combo_v.bind("<<ComboboxSelected>>", lambda _e: self.listar_veiculos())
        self.tree_v = criar_tree(aba_v, [("id", "Identificador"), ("ativo", "Ativo")], [220, 80], altura=10)
        self.tree_v.pack(fill="both", expand=True, pady=6)
        bt2 = ttk.Frame(aba_v)
        bt2.pack(anchor="e")
        ttk.Button(bt2, text="Novo veículo", command=self.novo_veiculo).pack(side="left", padx=3)
        ttk.Button(bt2, text="Desativar", command=self.desativar_veiculo).pack(side="left", padx=3)

        # --- Relatórios
        aba_r = ttk.Frame(nb, padding=10)
        nb.add(aba_r, text="Relatórios")
        topo = ttk.Frame(aba_r)
        topo.pack(fill="x")
        self.combo_r = ttk.Combobox(topo, state="readonly", width=24)
        self.combo_r.pack(side="left")
        self.combo_p = ttk.Combobox(topo, state="readonly", width=14, values=["Última hora", "Últimas 24 h", "Últimos 7 dias", "Tudo"])
        self.combo_p.set("Últimas 24 h")
        self.combo_p.pack(side="left", padx=6)
        ttk.Button(topo, text="Gerar", command=self.gerar_relatorio).pack(side="left")
        self.tree_r = criar_tree(aba_r, [("quando", "Data/hora"), ("nivel", "Lotação"), ("usuario", "Usuário (id)"), ("sit", "Situação")],
                                 [130, 80, 90, 90], altura=10)
        self.tree_r.pack(fill="both", expand=True, pady=6)
        self.lbl_resumo = ttk.Label(aba_r, text="")
        self.lbl_resumo.pack(anchor="w")
        ttk.Button(aba_r, text="Invalidar relato selecionado", command=self.invalidar).pack(anchor="e", pady=4)

        ttk.Button(self, text="Sair", command=app.sair).pack(anchor="e", padx=10, pady=4)
        self.atualizar()

    def _linhas(self):
        return self.app.banco.listar_linhas(somente_ativas=False)

    def atualizar(self):
        self.tree_linhas.delete(*self.tree_linhas.get_children())
        linhas = self._linhas()
        for l in linhas:
            self.tree_linhas.insert("", "end", iid=str(l.id), values=(l.codigo, l.descricao, "Sim" if l.ativa else "Não"))
        self._ativas = [l for l in linhas if l.ativa]
        nomes = [f"{l.codigo} — {l.descricao}" for l in self._ativas]
        self.combo_v["values"] = nomes
        self.combo_r["values"] = nomes

    def _linha_selecionada(self):
        sel = self.tree_linhas.selection()
        if not sel:
            messagebox.showinfo("Lotou", "Selecione uma linha.")
            return None
        return self.app.banco.buscar_linha(int(sel[0]))

    def nova_linha(self):
        d = FormDialog(self.app, "Nova linha", [("codigo", "Código", False), ("nome", "Nome", False),
                                                 ("origem", "Origem", False), ("destino", "Destino", False)])
        if d.resultado:
            try:
                self.app.linhas.cadastrar(self.app.usuario, **d.resultado)
            except ErroRegra as e:
                messagebox.showerror("Lotou", str(e))
            self.atualizar()

    def editar_linha(self):
        l = self._linha_selecionada()
        if not l:
            return
        d = FormDialog(self.app, "Editar linha", [("codigo", "Código", False), ("nome", "Nome", False),
                                                   ("origem", "Origem", False), ("destino", "Destino", False)],
                       {"codigo": l.codigo, "nome": l.nome, "origem": l.origem, "destino": l.destino})
        if d.resultado:
            for k, v in d.resultado.items():
                setattr(l, k, v.strip())
            try:
                self.app.linhas.editar(self.app.usuario, l)
            except Exception:
                messagebox.showerror("Lotou", "Não foi possível salvar (código duplicado?).")
            self.atualizar()

    def desativar_linha(self):
        l = self._linha_selecionada()
        if l and messagebox.askyesno("Lotou", f"Desativar a linha {l.codigo}?"):
            self.app.linhas.desativar(self.app.usuario, l)
            self.atualizar()

    # --- veículos
    def _linha_combo(self, combo):
        i = combo.current()
        return self._ativas[i] if i >= 0 else None

    def listar_veiculos(self):
        self.tree_v.delete(*self.tree_v.get_children())
        l = self._linha_combo(self.combo_v)
        if l:
            for v in self.app.banco.listar_veiculos(l.id):
                self.tree_v.insert("", "end", iid=str(v.id), values=(v.identificador, "Sim" if v.ativo else "Não"))

    def novo_veiculo(self):
        l = self._linha_combo(self.combo_v)
        if not l:
            messagebox.showinfo("Lotou", "Escolha uma linha primeiro.")
            return
        d = FormDialog(self.app, "Novo veículo", [("ident", "Identificador (placa/prefixo)", False)])
        if d.resultado:
            try:
                self.app.linhas.cadastrar_veiculo(self.app.usuario, l.id, d.resultado["ident"])
            except ErroRegra as e:
                messagebox.showerror("Lotou", str(e))
            self.listar_veiculos()

    def desativar_veiculo(self):
        l, sel = self._linha_combo(self.combo_v), self.tree_v.selection()
        if not l or not sel:
            messagebox.showinfo("Lotou", "Selecione um veículo.")
            return
        veiculo = next(v for v in self.app.banco.listar_veiculos(l.id) if v.id == int(sel[0]))
        self.app.linhas.desativar_veiculo(self.app.usuario, veiculo)
        self.listar_veiculos()

    # --- relatórios
    def gerar_relatorio(self):
        l = self._linha_combo(self.combo_r)
        if not l:
            messagebox.showinfo("Lotou", "Escolha uma linha.")
            return
        horas = {"Última hora": 1, "Últimas 24 h": 24, "Últimos 7 dias": 168, "Tudo": None}[self.combo_p.get()]
        desde = datetime.now() - timedelta(hours=horas) if horas else None
        relatos = self.app.banco.relatos_da_linha(l.id, desde)
        self.tree_r.delete(*self.tree_r.get_children())
        cont = {n: 0 for n in Nivel}
        for r in relatos:
            self.tree_r.insert("", "end", iid=str(r.id), values=(f"{r.criado_em:%d/%m/%Y %H:%M}", r.nivel.rotulo,
                                                                  r.usuario_id, "Válido" if r.valido else "Invalidado"))
            if r.valido:
                cont[r.nivel] += 1
        self.lbl_resumo.config(text=f"{len(relatos)} relatos · válidos: baixa {cont[Nivel.BAIXA]}, "
                                    f"média {cont[Nivel.MEDIA]}, alta {cont[Nivel.ALTA]}")

    def invalidar(self):
        sel = self.tree_r.selection()
        if not sel:
            messagebox.showinfo("Lotou", "Selecione um relato.")
            return
        self.app.relatos.invalidar(self.app.usuario, int(sel[0]))
        self.gerar_relatorio()


class App(tk.Tk):
    def __init__(self, caminho_banco="lotou.db"):
        super().__init__()
        self.title("Lotou")
        self.geometry("480x560")
        self.banco = Banco(caminho_banco)
        popular_dados_iniciais(self.banco)
        self.auth = AutenticacaoService(self.banco)
        self.estimativas = EstimativaService(self.banco)
        self.relatos = RelatoService(self.banco)
        self.linhas = LinhaService(self.banco)
        self.usuario = None
        self.tela = None
        self.trocar(TelaLogin(self))

    def trocar(self, nova):
        if self.tela is not None:
            self.tela.destroy()
        self.tela = nova
        self.tela.pack(fill="both", expand=True)

    def abrir_sessao(self, usuario):
        self.usuario = usuario
        self.trocar(TelaAdmin(self) if usuario.eh_admin else TelaPassageiro(self))

    def sair(self):
        self.usuario = None
        self.trocar(TelaLogin(self))

    def atualizar_telas(self):
        if isinstance(self.tela, TelaPassageiro):
            self.tela.atualizar()


def main():
    App().mainloop()

"""Persistência de dados: SQLite (biblioteca padrão sqlite3)."""
import sqlite3
from datetime import datetime
from typing import List, Optional

from .models import Linha, Nivel, Relato, Usuario, Veiculo

FMT = "%Y-%m-%d %H:%M:%S"

SCHEMA = """
CREATE TABLE IF NOT EXISTS usuario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil TEXT NOT NULL CHECK (perfil IN ('passageiro','admin')),
    criado_em TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS linha (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT NOT NULL UNIQUE,
    nome TEXT NOT NULL,
    origem TEXT NOT NULL,
    destino TEXT NOT NULL,
    ativa INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS veiculo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    linha_id INTEGER NOT NULL REFERENCES linha(id),
    identificador TEXT NOT NULL,
    ativo INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS relato (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuario(id),
    linha_id INTEGER NOT NULL REFERENCES linha(id),
    veiculo_id INTEGER REFERENCES veiculo(id),
    nivel INTEGER NOT NULL CHECK (nivel IN (1,2,3)),
    criado_em TEXT NOT NULL,
    valido INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS favorita (
    usuario_id INTEGER NOT NULL REFERENCES usuario(id),
    linha_id INTEGER NOT NULL REFERENCES linha(id),
    PRIMARY KEY (usuario_id, linha_id)
);
"""


def _dt(texto: str) -> datetime:
    return datetime.strptime(texto, FMT)


class Banco:
    """Camada de dados (Repository): todo o SQL do sistema fica aqui."""

    def __init__(self, caminho: str = "lotou.db"):
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.executescript(SCHEMA)
        self.con.commit()

    # ---------- usuários ----------
    def _usuario(self, r) -> Usuario:
        return Usuario(r["id"], r["nome"], r["email"], r["perfil"], _dt(r["criado_em"]))

    def inserir_usuario(self, nome, email, senha_hash, perfil, agora) -> int:
        cur = self.con.execute(
            "INSERT INTO usuario (nome,email,senha_hash,perfil,criado_em) VALUES (?,?,?,?,?)",
            (nome, email.lower(), senha_hash, perfil, agora.strftime(FMT)))
        self.con.commit()
        return cur.lastrowid

    def buscar_usuario_por_email(self, email):
        r = self.con.execute("SELECT * FROM usuario WHERE email=?", (email.lower(),)).fetchone()
        return (self._usuario(r), r["senha_hash"]) if r else None

    def buscar_usuario(self, usuario_id) -> Optional[Usuario]:
        r = self.con.execute("SELECT * FROM usuario WHERE id=?", (usuario_id,)).fetchone()
        return self._usuario(r) if r else None

    # ---------- linhas ----------
    def _linha(self, r) -> Linha:
        return Linha(r["id"], r["codigo"], r["nome"], r["origem"], r["destino"], bool(r["ativa"]))

    def inserir_linha(self, codigo, nome, origem, destino) -> int:
        cur = self.con.execute(
            "INSERT INTO linha (codigo,nome,origem,destino) VALUES (?,?,?,?)",
            (codigo, nome, origem, destino))
        self.con.commit()
        return cur.lastrowid

    def atualizar_linha(self, linha_id, codigo, nome, origem, destino, ativa):
        self.con.execute(
            "UPDATE linha SET codigo=?, nome=?, origem=?, destino=?, ativa=? WHERE id=?",
            (codigo, nome, origem, destino, int(ativa), linha_id))
        self.con.commit()

    def buscar_linha(self, linha_id) -> Optional[Linha]:
        r = self.con.execute("SELECT * FROM linha WHERE id=?", (linha_id,)).fetchone()
        return self._linha(r) if r else None

    def listar_linhas(self, termo: str = "", somente_ativas=True) -> List[Linha]:
        sql, args = "SELECT * FROM linha WHERE (codigo LIKE ? OR nome LIKE ? OR origem LIKE ? OR destino LIKE ?)", [f"%{termo}%"] * 4
        if somente_ativas:
            sql += " AND ativa=1"
        return [self._linha(r) for r in self.con.execute(sql + " ORDER BY codigo", args)]

    # ---------- veículos ----------
    def inserir_veiculo(self, linha_id, identificador) -> int:
        cur = self.con.execute("INSERT INTO veiculo (linha_id,identificador) VALUES (?,?)",
                               (linha_id, identificador))
        self.con.commit()
        return cur.lastrowid

    def atualizar_veiculo(self, veiculo_id, identificador, ativo):
        self.con.execute("UPDATE veiculo SET identificador=?, ativo=? WHERE id=?",
                         (identificador, int(ativo), veiculo_id))
        self.con.commit()

    def listar_veiculos(self, linha_id) -> List[Veiculo]:
        return [Veiculo(r["id"], r["linha_id"], r["identificador"], bool(r["ativo"]))
                for r in self.con.execute("SELECT * FROM veiculo WHERE linha_id=? ORDER BY identificador", (linha_id,))]

    # ---------- relatos ----------
    def _relato(self, r) -> Relato:
        return Relato(r["id"], r["usuario_id"], r["linha_id"], Nivel(r["nivel"]),
                      _dt(r["criado_em"]), bool(r["valido"]), r["veiculo_id"])

    def inserir_relato(self, usuario_id, linha_id, nivel: Nivel, agora, veiculo_id=None) -> int:
        cur = self.con.execute(
            "INSERT INTO relato (usuario_id,linha_id,veiculo_id,nivel,criado_em) VALUES (?,?,?,?,?)",
            (usuario_id, linha_id, veiculo_id, int(nivel), agora.strftime(FMT)))
        self.con.commit()
        return cur.lastrowid

    def invalidar_relato(self, relato_id):
        self.con.execute("UPDATE relato SET valido=0 WHERE id=?", (relato_id,))
        self.con.commit()

    def relatos_da_linha(self, linha_id, desde: Optional[datetime] = None, somente_validos=False) -> List[Relato]:
        sql, args = "SELECT * FROM relato WHERE linha_id=?", [linha_id]
        if desde:
            sql += " AND criado_em>=?"
            args.append(desde.strftime(FMT))
        if somente_validos:
            sql += " AND valido=1"
        return [self._relato(r) for r in self.con.execute(sql + " ORDER BY criado_em DESC", args)]

    def relatos_do_usuario(self, usuario_id) -> List[Relato]:
        return [self._relato(r) for r in self.con.execute(
            "SELECT * FROM relato WHERE usuario_id=? ORDER BY criado_em DESC", (usuario_id,))]

    def ultimo_relato_do_usuario(self, usuario_id, linha_id) -> Optional[Relato]:
        r = self.con.execute(
            "SELECT * FROM relato WHERE usuario_id=? AND linha_id=? ORDER BY criado_em DESC LIMIT 1",
            (usuario_id, linha_id)).fetchone()
        return self._relato(r) if r else None

    # ---------- favoritas ----------
    def alternar_favorita(self, usuario_id, linha_id) -> bool:
        """Retorna True se ficou favorita, False se foi removida."""
        existe = self.con.execute("SELECT 1 FROM favorita WHERE usuario_id=? AND linha_id=?",
                                  (usuario_id, linha_id)).fetchone()
        if existe:
            self.con.execute("DELETE FROM favorita WHERE usuario_id=? AND linha_id=?", (usuario_id, linha_id))
        else:
            self.con.execute("INSERT INTO favorita VALUES (?,?)", (usuario_id, linha_id))
        self.con.commit()
        return not existe

    def listar_favoritas(self, usuario_id) -> List[Linha]:
        return [self._linha(r) for r in self.con.execute(
            "SELECT l.* FROM linha l JOIN favorita f ON f.linha_id=l.id "
            "WHERE f.usuario_id=? AND l.ativa=1 ORDER BY l.codigo", (usuario_id,))]

    def eh_favorita(self, usuario_id, linha_id) -> bool:
        return self.con.execute("SELECT 1 FROM favorita WHERE usuario_id=? AND linha_id=?",
                                (usuario_id, linha_id)).fetchone() is not None

"""Classes de domínio do Lotou (base do diagrama de classes)."""
from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum
from typing import Optional


class Nivel(IntEnum):
    BAIXA = 1
    MEDIA = 2
    ALTA = 3

    @property
    def rotulo(self) -> str:
        return {1: "Baixa", 2: "Média", 3: "Alta"}[self.value]


@dataclass
class Usuario:
    id: int
    nome: str
    email: str
    perfil: str  # "passageiro" ou "admin"
    criado_em: datetime

    @property
    def eh_admin(self) -> bool:
        return self.perfil == "admin"


@dataclass
class Linha:
    id: int
    codigo: str
    nome: str
    origem: str
    destino: str
    ativa: bool = True

    @property
    def descricao(self) -> str:
        return f"{self.origem} ↔ {self.destino}"


@dataclass
class Veiculo:
    id: int
    linha_id: int
    identificador: str
    ativo: bool = True


@dataclass
class Relato:
    id: int
    usuario_id: int
    linha_id: int
    nivel: Nivel
    criado_em: datetime
    valido: bool = True
    veiculo_id: Optional[int] = None


@dataclass
class Estimativa:
    """Resultado do cálculo por linha. nivel None = 'Sem informação recente'."""
    linha_id: int
    nivel: Optional[Nivel]
    qtd_relatos: int
    atualizada_em: Optional[datetime]  # horário do relato mais recente conhecido

    @property
    def desatualizada(self) -> bool:
        return self.nivel is None

    def minutos_desde_atualizacao(self, agora: datetime) -> Optional[int]:
        if self.atualizada_em is None:
            return None
        return int((agora - self.atualizada_em).total_seconds() // 60)
