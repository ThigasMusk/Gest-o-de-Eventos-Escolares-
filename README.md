# 🎓 Sistema de Gerenciamento de Eventos Escolares

![Status](https://img.shields.io/badge/Status-Concluído-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-Flask-blue?style=for-the-badge&logo=python)
![Database](https://img.shields.io/badge/Database-SQLite-blue?style=for-the-badge&logo=sqlite)
![Frontend](https://img.shields.io/badge/Frontend-Bootstrap_5-purple?style=for-the-badge&logo=bootstrap)

Aplicação web full-stack desenvolvida em Python (Flask) para o gerenciamento completo de eventos, participantes e inscrições de uma instituição de ensino.

---

## 📄 Descrição do Projeto

Este projeto é uma solução de software completa para o controle de eventos escolares. A aplicação permite que administradores cadastrem novos eventos (palestras, oficinas, etc.), gerenciem o número de vagas, cadastrem participantes e controlem o processo de inscrição em tempo real, bloqueando inscrições quando as vagas se esgotam.

O sistema foi construído seguindo rigorosos requisitos funcionais, incluindo regras de negócio para validação de dados, controle de duplicidade e integridade referencial entre as tabelas.

## ✨ Funcionalidades Principais

* **Autenticação:** Tela de login e sistema de sessão para proteger o acesso ao painel administrativo.
* **Dashboard:** Painel principal com acesso rápido a todas as seções do sistema.
* **Gestão de Eventos (CRUD):**
    * Cadastro, Edição, Listagem e Exclusão de eventos.
    * **Busca por Título:** Filtro dinâmico para encontrar eventos.
    * **Validações:** O sistema impede o cadastro de eventos com datas no passado ou com número de vagas negativo.
* **Gestão de Participantes (CRUD):**
    * Cadastro, Edição, Listagem e Exclusão de participantes.
    * **Busca por Nome ou E-mail:** Filtro de busca dupla.
    * **Validações:** O sistema valida o formato do e-mail e impede o cadastro de e-mails duplicados.
* **Gestão de Inscrições:**
    * Interface para inscrever um participante em um evento.
    * **Controle de Vagas:** O sistema calcula as vagas restantes em tempo real e exibe um alerta de **"VAGAS ESGOTADAS!"**, desabilitando a inscrição em eventos lotados.
    * **Algoritmo de Ordenação:** A lista de eventos na tela de inscrição é ordenada alfabeticamente usando o algoritmo **Insertion Sort** (requisito obrigatório do projeto).
* **Regras de Negócio Avançadas:**
    * Impede que um mesmo participante se inscreva duas vezes no mesmo evento.
    * Impede a exclusão de participantes que já possuam inscrições ativas.

## 🛠️ Tecnologias Utilizadas

| Categoria | Tecnologia |
| :--- | :--- |
| **Backend** | Python 3, Flask (Micro-framework web) |
| **Banco de Dados** | SQLite 3 |
| **Frontend** | HTML5, CSS3, Bootstrap 5 (para interface responsiva) |
| **Templates** | Jinja2 (integrado ao Flask) |

## 🚀 Como Executar o Projeto

**Pré-requisitos:**
* **Python 3.10** ou superior
* **pip** (gerenciador de pacotes do Python)

**1. Clone este repositório:**

git clone [https://github.com/seu-usuario/seu-repositorio.git](https://github.com/seu-usuario/seu-repositorio.git)
cd Sistema
2. Instale as dependências:pip install Flask
3. Crie o Banco de Dados:Execute o script de criação do banco de dados. Este script está na pasta sql, mas deve ser executado pelo database.py.Bash# Navegue até a pasta do sistema
cd sistema

# Execute o script para criar o 'eventos.db' e popular os dados iniciais
python database.py
Isso irá criar o arquivo eventos.db dentro da pasta sistema.
4. Execute a Aplicação:Ainda dentro da pasta sistema, inicie o servidor Flask:Bashpython app.py
5. Acesse o Sistema:Abra seu navegador e acesse: http://127.0.0.1:5000Credenciais de Acesso:Usuário: adminSenha: admin
🗂️ Estrutura de Arquivos 
│
├── /documentacao
│   ├── der.png
│   ├── infraestrutura.pdf
│   ├── requisitos_funcionais.pdf
│   └── testes.pdf
│
├── /sql
│   └── create_populate.sql
│
└── /sistema
    ├── /templates
    │   ├── dashboard.html
    │   ├── eventos.html
    │   ├── inscricoes.html
    │   ├── layout.html
    │   ├── login.html
    │   └── participantes.html
    │
    ├── app.py          (Aplicação principal Flask)
    ├── database.py     (Script para inicializar o DB)
    └── eventos.db      (Banco de dados - gerado)
👨‍💻 Autor Thiago Henrique Xavier Macedo
