[README.md](https://github.com/user-attachments/files/36190956/README.md)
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
