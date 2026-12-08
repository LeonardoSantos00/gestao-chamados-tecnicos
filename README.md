# Gestão de Chamados Técnicos

Sistema web desenvolvido em Django para gerenciamento de chamados técnicos e ordens de serviço de um provedor de internet regional.

---

## Como executar o Projeto

**1. Clone repositório**
```bash
git clone https://github.com/LeonardoSantos00/gestao-chamados-tecnicos.git
cd gestao-chamados-tecnicos

# Crie o ambiente
python3 -m venv venv

# Ative no Linux/macOS
source venv/bin/activate

# Ou ative no Windows
venv/Scripts/activate

# Instale as dependências

pip install -r requirments.txt

# Configure as variáveis de ambiente
Na raiz do projeto crie um arquivo .env com as configurações básicas ex: SECRET_KEY e DEBUG=True

# Execute as migrações
python manage.py migrate

#Inicie o servidor
python manage.py runserver

