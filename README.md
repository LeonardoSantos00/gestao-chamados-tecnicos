# Gestão de Chamados Técnicos — Provedor de Internet

Sistema web desenvolvido em Django para provedores regionais de internet gerenciarem a fila de suporte técnico, clientes, planos contratados, estoque de equipamentos e ordens de serviço de campo.

---

## Sobre o Projeto

Trabalho Final da disciplina de **Laboratório de Programação Web I (LPW I)** — Curso Superior de Tecnologia em Análise e Desenvolvimento de Sistemas. A plataforma centraliza o atendimento técnico e o histórico de manutenções, permitindo acompanhar o status dos chamados e alocar equipes de técnicos para cada ocorrência.

### Módulos Implementados (5 CRUDs Completos)

Cada módulo conta com listagem, criação, detalhamento (`detail view`), edição e exclusão:

1. **Planos:** Cadastro e gerenciamento de planos de internet (velocidade de download/upload, preço mensal e status ativo/inativo), com filtro por nome e status.
2. **Clientes:** Cadastro de clientes vinculados a um plano (`1:N` com `PROTECT`) e endereço completo.
3. **Equipamentos:** Controle de estoque e comodato de ONUs e roteadores (`ESTOQUE`, `INSTALADO`, `MANUTENCAO`) vinculados a clientes (`1:N` com `SET_NULL`).
4. **Técnicos:** Cadastro de técnicos vinculados à conta de usuário do Django (`1:1` com `AUTH_USER_MODEL`), especialidade e matrícula.
5. **Chamados:** Abertura e acompanhamento de ordens de serviço com geração automática de protocolo, prioridade, status, equipamento opcional e atendimento em equipe (`N:N` com técnicos).

---

## Tecnologias e Arquitetura

- **Backend:** Python 3.12 + Django (Function-Based Views — FBVs)
- **Autenticação:** `django.contrib.auth` (login, logout e proteção de rotas via `@login_required`)
- **Feedback ao Usuário:** `django.contrib.messages` integrado aos alerts do front-end
- **Front-end:** Bootstrap 5.3 (CDN)
- **Banco de Dados:** SQLite (ambiente de desenvolvimento)
- **Variáveis de Ambiente:** `python-dotenv`

## Como executar o Projeto

## Como Executar o Projeto

**1. Clone o repositório**

```bash
git clone https://github.com/LeonardoSantos00/gestao-chamados-tecnicos.git
cd gestao-chamados-tecnicos
```

**2. Crie e ative o ambiente virtual**

```bash
# Crie o ambiente
python3 -m venv venv

# Ative no Linux/macOS
source venv/bin/activate

# Ou ative no Windows
venv\Scripts\activate
```

**3. Instale as dependências**

```bash
pip install -r requirements.txt
```

**4. Configure as variáveis de ambiente**

Na raiz do projeto, crie um arquivo `.env` com as configurações básicas:

```text
SECRET_KEY=sua_chave_secreta_aqui
DEBUG=True
```

**5. Execute as migrações do banco de dados**

```bash
python manage.py migrate
```

**6. Inicie o servidor de desenvolvimento**

```bash
python manage.py runserver
```

Acesse no navegador: `http://127.0.0.1:8000`

---

## Credenciais de Teste (Superusuário)

Para testar o sistema completo e o painel administrativo (`/admin/`):

- **Comando** `python manage.py createsuperuser` 
- **Usuário:** `admin`
- **Senha:** `0000`

---

## Diagrama de Classes

O Diagrama de Classes especificando entidades, atributos e multiplicidades está abaixo:

![Diagrama de Classes](Diagrama_de_Classes_WEB_I.png)
