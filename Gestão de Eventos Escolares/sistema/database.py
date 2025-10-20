import sqlite3
import os

# --- INÍCIO DA ALTERAÇÃO ---
# Obtém o caminho absoluto para o diretório onde este script (database.py) está
script_dir = os.path.dirname(os.path.abspath(__file__))

# O banco de dados 'eventos.db' será criado na mesma pasta deste script (pasta 'sistema')
DB_NAME = os.path.join(script_dir, 'eventos.db')

# O arquivo SQL está um nível acima ('..'), dentro da pasta 'sql'
SQL_FILE = os.path.join(script_dir, '..', 'sql', 'create_populate.sql') 
# --- FIM DA ALTERAÇÃO ---


def criar_banco():
    # Verifica se o banco de dados já existe
    if os.path.exists(DB_NAME):
        print(f"O banco de dados '{DB_NAME}' já existe. Nenhuma ação foi tomada.")
        return

    try:
        # Mensagem de debug para vermos o caminho completo
        print(f"Tentando ler o arquivo SQL em: {SQL_FILE}") 

        # Lê o script SQL
        with open(SQL_FILE, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Conecta ao banco (ele será criado) e executa o script
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.executescript(sql_script) # 'executescript' roda múltiplos comandos
        
        conn.commit()
        conn.close()
        
        print(f"Banco de dados '{DB_NAME}' criado e populado com sucesso!")
        
    except sqlite3.Error as e:
        print(f"Erro ao criar o banco de dados: {e}")
    except FileNotFoundError:
        print(f"Erro CRÍTICO: Arquivo SQL '{SQL_FILE}' não encontrado.")
        print("Por favor, verifique se a sua estrutura de pastas está exatamente assim:")
        print("Gestão de Eventos Escolares/")
        print("├── sql/")
        print("│   └── create_populate.sql")
        print("└── sistema/")
        print("    └── database.py")
    except Exception as e:
        print(f"Um erro inesperado ocorreu: {e}")

if __name__ == '__main__':
    criar_banco()