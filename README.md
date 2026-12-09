# Gestão de Chamados Técnicos

Sistema web em Django para gerenciamento de chamados técnicos e ordens de serviço de um provedor de internet regional.

## Módulos do Sistema

O sistema implementa 5 CRUDs completos (listar, criar, detalhar, editar e excluir) com autenticação via `django.contrib.auth` e notificações com `django.contrib.messages`:

- **Planos:** Planos de internet, velocidades, preço e filtros por nome/status.
- **Clientes:** Cadastro de clientes vinculados a um plano (`1:N`).
- **Equipamentos:** Controle de estoque e equipamentos instalados em clientes (`1:N`).
- **Técnicos:** Cadastro de técnicos vinculados ao usuário do sistema (`1:1`).
- **Chamados:** Ordens de serviço com protocolo automático, filtros e equipe técnica (`N:N`).

---

## Como Executar o Projeto

**1. Clone o repositório e crie o ambiente virtual**
```bash
git clone https://github.com/LeonardoSantos00/gestao-chamados-tecnicos.git
cd gestao-chamados-tecnicos
python3 -m venv venv

# Ative no Linux/macOS
source venv/bin/activate

# Ou ative no Windows
venv\Scripts\activate
```

**2. Instale as dependências**
```bash
pip install -r requirements.txt
```

**3. Configure o `.env` na raiz do projeto**
```text
SECRET_KEY=sua_chave_secreta_aqui
DEBUG=True
```

**4. Execute as migrações, crie o usuário e inicie o servidor**
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Acesse no navegador: `http://127.0.0.1:8000`

---

## Credenciais de Teste (Superusuário)

Para testar o sistema e o painel `/admin/`, utilize o comando `python manage.py createsuperuser` no passo 4 com as credenciais padrão:

- **Usuário:** `admin`
- **Senha:** `admin`

---

## Diagrama de Classes

![Diagrama de Classes](Diagrama_de_Classes_WEB_I.png)
