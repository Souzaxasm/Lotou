[README.md](https://github.com/user-attachments/files/36191452/README.md)
# 🚌 LOTOU - Sistema Colaborativo de Lotação de Ônibus

Projeto prático desenvolvido para o **Projeto Computacional** no 2º semestre do curso de **Ciência da Computação** do CEUB.

> **Saiba se o ônibus está cheio antes de embarcar.** Passageiros relatam a lotação que observam dentro do ônibus, e o sistema combina os relatos em uma estimativa por linha (baixa, média ou alta).

---

## 👥 Integrantes do Projeto

- **Arthur Moura Campos** | RA: 22602304
- **Derick Dixon Xavier Rodrigues** | RA: 22602449
- **Arthur Souza Mendes** | RA: 22600960

---

## 🎯 Sobre o Projeto

O Lotou é um aplicativo desktop com interface gráfica e banco de dados. Ele nasceu da análise feita em Engenharia de Software (requisitos, histórias de usuário, Kanban e protótipo no Figma) e aqui foi transformado em um programa funcional.

O sistema tem dois perfis de usuário:

- **Passageiro:** busca linhas, vê a lotação estimada e há quanto tempo foi atualizada, envia relatos, favorita linhas e consulta o histórico dos próprios relatos.
- **Administrador:** cadastra, edita e desativa linhas e veículos, gera relatórios de relatos por linha e período e invalida relatos suspeitos.

---

## 🧠 Conceitos Aplicados

1. **Programação orientada a objetos:** classes de domínio (`Usuario`, `Linha`, `Veiculo`, `Relato`, `Estimativa`) com métodos e propriedades (`@property`), como `eh_admin`, `descricao` e `desatualizada`.
2. **Enumeração:** a classe `Nivel` (`BAIXA = 1`, `MEDIA = 2`, `ALTA = 3`) evita valores soltos no código.
3. **Camadas e separação de responsabilidades:** interface (`gui.py`), regras de negócio (`services.py`), dados (`database.py`) e domínio (`models.py`). A interface nunca executa SQL diretamente.
4. **Persistência de dados:** banco relacional SQLite com chaves primárias, chaves estrangeiras e restrições de integridade.
5. **Herança:** as telas herdam de `ttk.Frame` e `tk.Toplevel` (Tkinter), e a exceção `ErroRegra` herda de `Exception`.
6. **Interface gráfica orientada a eventos:** janelas, abas, tabelas e diálogos em Tkinter.
7. **Tratamento de exceções:** erros de regra de negócio viram `ErroRegra` e são mostrados ao usuário em mensagens claras.
8. **Segurança básica:** senhas guardadas com hash PBKDF2-SHA256 e salt, e controle de acesso por perfil.
9. **Testes automatizados:** 16 testes com `unittest` cobrindo as regras de negócio.

---

## ⚙️ Regras de Negócio e Validações

- **Validade do relato:** um relato vale por **30 minutos**. Depois disso, deixa de entrar no cálculo.
- **Estimativa:** baixa vale 1, média vale 2 e alta vale 3. A estimativa é a média ponderada dos relatos atuais, e relatos mais recentes pesam mais (peso de 1,0 para um relato novo até 0,1 perto dos 30 minutos).
  - Até **1,66**: baixa
  - De **1,67 a 2,33**: média
  - Acima de **2,33**: alta
- **Sem informação recente:** se não houver relato válido nos últimos 30 minutos, a linha mostra "Sem informação recente".
- **Limite de relatos:** no máximo **1 relato por usuário por linha a cada 10 minutos**.
- **Relatos discrepantes:** com pelo menos 3 relatos, os que diferem 2 níveis da mediana ponderada têm o peso reduzido pela metade.
- **Invalidação:** relatos invalidados pelo administrador saem do cálculo.
- **Cadastro:** e-mail único e válido, senha com no mínimo 6 caracteres.
- **Permissões:** apenas administradores gerenciam linhas e veículos e invalidam relatos.
- **Tratamento de exceções:** violações de regra emitem `ErroRegra` (com `raise`) e são capturadas pela interface com `try-except`, sem interromper a execução.

---

## 📊 Diagrama de Classes

![Diagrama de classes do Lotou](docs/diagrama_de_classes.png)

O diagrama também está em formato Mermaid em [`docs/diagrama_de_classes.mmd`](docs/diagrama_de_classes.mmd).

---

## 🗂️ Estrutura do Repositório

```
main.py                  ponto de entrada
src/lotou/models.py      classes de domínio (Usuario, Linha, Veiculo, Relato, Estimativa, Nivel)
src/lotou/database.py    persistência SQLite (classe Banco)
src/lotou/services.py    regras de negócio (autenticação, relatos, estimativa, linhas)
src/lotou/gui.py         interface gráfica Tkinter
tests/test_regras.py     testes automatizados das regras
docs/                    diagrama de classes (PNG e Mermaid)
```

---

## ▶️ Como Executar

Requer **Python 3.10+** com Tkinter. No Windows e no macOS ele já vem no instalador do python.org. No Linux: `sudo apt install python3-tk`.

```
python main.py
```

O banco `lotou.db` é criado na primeira execução, com uma conta de administrador e três linhas de exemplo (110, 2201 e 805).

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | `admin@lotou.com` | `admin123` |
| Passageiro | crie uma conta em "Criar conta" | mínimo 6 caracteres |

### Testes

```
python -m unittest discover -s tests -v
```

---

## 🛠️ Tecnologias

- **Python 3** (nenhuma biblioteca externa, apenas a biblioteca padrão)
- **Tkinter/ttk:** interface gráfica
- **SQLite (`sqlite3`):** banco de dados
- **`hashlib` e `hmac`:** hash de senhas
- **`unittest`:** testes
- **Git e GitHub:** versionamento

---

## 🚧 Limitações

- A estimativa é a **percepção** dos passageiros, não uma medição: não há GPS nem sensores.
- A estimativa é por linha, não por veículo.
- O banco é local. Uma versão com servidor e API permitiria vários usuários ao mesmo tempo.
