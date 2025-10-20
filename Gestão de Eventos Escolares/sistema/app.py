import sqlite3
import re
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'chave-super-secreta-para-o-prazo-1150'
DATABASE = 'eventos.db'

EMAIL_REGEX = re.compile(r'[^@]+@[^@]+\.[^@]+')

# --- Gerenciamento do Banco de Dados ---
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# --- Wrapper para rota protegida ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa estar logado para ver esta página.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- Algoritmo de Ordenação (RF07) ---
def insertion_sort(eventos_lista):
    """Ordena uma lista de dicionários de eventos pelo 'titulo' em ordem alfabética."""
    for i in range(1, len(eventos_lista)):
        chave = eventos_lista[i]
        titulo_chave = chave['titulo'].lower()
        j = i - 1
        
        while j >= 0 and eventos_lista[j]['titulo'].lower() > titulo_chave:
            eventos_lista[j + 1] = eventos_lista[j]
            j -= 1
        eventos_lista[j + 1] = chave
    return eventos_lista

# --- Rotas de Autenticação ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nome_usuario = request.form['username']
        senha = request.form['password']
        db = get_db()
        usuario = db.execute('SELECT * FROM Usuarios WHERE nome_usuario = ? AND senha = ?', (nome_usuario, senha)).fetchone()
        
        if usuario:
            session['user_id'] = usuario['id_usuario']
            session['user_name'] = usuario['nome_completo']
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha inválidos. Tente novamente.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    flash('Você saiu do sistema.', 'info')
    return redirect(url_for('login'))

# --- Rotas Principais (Dashboard) ---
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

# --- ROTAS DE EVENTOS ---
@app.route('/eventos')
@login_required
def eventos():
    db = get_db()
    busca = request.args.get('busca', '') 
    if busca:
        query = "SELECT * FROM Eventos WHERE titulo LIKE ? ORDER BY data_hora_inicio DESC"
        db_rows = db.execute(query, ('%' + busca + '%',)).fetchall()
    else:
        query = "SELECT * FROM Eventos ORDER BY data_hora_inicio DESC"
        db_rows = db.execute(query).fetchall()
    
    eventos = []
    for row in db_rows:
        evento_dict = dict(row)
        evento_dict['data_obj'] = datetime.fromisoformat(evento_dict['data_hora_inicio'])
        eventos.append(evento_dict)
    return render_template('eventos.html', eventos=eventos)

@app.route('/eventos/add', methods=['POST'])
@login_required
def add_evento():
    if not request.form['titulo'] or not request.form['data_hora_inicio'] or not request.form['vagas_totais']:
        flash('Título, Data/Hora e Vagas são obrigatórios.', 'danger'); return redirect(url_for('eventos'))
    try:
        data_evento = datetime.fromisoformat(request.form['data_hora_inicio'])
        if data_evento < datetime.now():
            flash('A data do evento não pode ser no passado.', 'danger'); return redirect(url_for('eventos'))
    except ValueError:
        flash('Formato de data e hora inválido.', 'danger'); return redirect(url_for('eventos'))
    try:
        vagas = int(request.form['vagas_totais'])
        if vagas < 0:
            flash('O número de vagas não pode ser negativo.', 'danger'); return redirect(url_for('eventos'))
    except ValueError:
        flash('O número de vagas deve ser um inteiro.', 'danger'); return redirect(url_for('eventos'))

    db = get_db()
    db.execute('INSERT INTO Eventos (titulo, descricao, data_hora_inicio, local, vagas_totais) VALUES (?, ?, ?, ?, ?)',
               (request.form['titulo'], request.form['descricao'], data_evento, request.form['local'], vagas))
    db.commit()
    flash('Evento cadastrado com sucesso!', 'success'); return redirect(url_for('eventos'))

@app.route('/eventos/update/<int:id>', methods=['POST'])
@login_required
def update_evento(id):
    if not request.form['titulo'] or not request.form['data_hora_inicio'] or not request.form['vagas_totais']:
        flash('Título, Data/Hora e Vagas são obrigatórios.', 'danger'); return redirect(url_for('eventos'))
    try: data_evento = datetime.fromisoformat(request.form['data_hora_inicio'])
    except ValueError:
        flash('Formato de data e hora inválido.', 'danger'); return redirect(url_for('eventos'))
    try:
        vagas = int(request.form['vagas_totais'])
        if vagas < 0: flash('O número de vagas não pode ser negativo.', 'danger'); return redirect(url_for('eventos'))
    except ValueError:
        flash('O número de vagas deve ser um inteiro.', 'danger'); return redirect(url_for('eventos'))

    db = get_db()
    db.execute('UPDATE Eventos SET titulo = ?, descricao = ?, data_hora_inicio = ?, local = ?, vagas_totais = ? WHERE id_evento = ?',
               (request.form['titulo'], request.form['descricao'], data_evento, request.form['local'], vagas, id))
    db.commit()
    flash('Evento atualizado com sucesso!', 'info'); return redirect(url_for('eventos'))

@app.route('/eventos/delete/<int:id>', methods=['POST'])
@login_required
def delete_evento(id):
    db = get_db()
    db.execute('DELETE FROM Eventos WHERE id_evento = ?', (id,))
    db.commit()
    flash('Evento excluído com sucesso.', 'success'); return redirect(url_for('eventos'))

# --- ROTAS DE PARTICIPANTES ---
@app.route('/participantes')
@login_required
def participantes():
    db = get_db()
    busca = request.args.get('busca', '')
    if busca:
        query = "SELECT * FROM Participantes WHERE nome_completo LIKE ? OR email LIKE ? ORDER BY nome_completo"
        db_rows = db.execute(query, ('%' + busca + '%', '%' + busca + '%')).fetchall()
    else:
        query = "SELECT * FROM Participantes ORDER BY nome_completo"
        db_rows = db.execute(query).fetchall()
    participantes = [dict(row) for row in db_rows]
    return render_template('participantes.html', participantes=participantes)

@app.route('/participantes/add', methods=['POST'])
@login_required
def add_participante():
    nome = request.form['nome_completo']; email = request.form['email']; telefone = request.form['telefone']
    if not nome or not email:
        flash('Nome e E-mail são obrigatórios.', 'danger'); return redirect(url_for('participantes'))
    if not EMAIL_REGEX.match(email):
        flash('Formato de e-mail inválido.', 'danger'); return redirect(url_for('participantes'))
    db = get_db()
    existente = db.execute('SELECT 1 FROM Participantes WHERE email = ?', (email,)).fetchone()
    if existente:
        flash('Este e-mail já está cadastrado.', 'danger'); return redirect(url_for('participantes'))
    db.execute('INSERT INTO Participantes (nome_completo, email, telefone) VALUES (?, ?, ?)', (nome, email, telefone))
    db.commit()
    flash('Participante cadastrado com sucesso!', 'success'); return redirect(url_for('participantes'))

@app.route('/participantes/update/<int:id>', methods=['POST'])
@login_required
def update_participante(id):
    nome = request.form['nome_completo']; email = request.form['email']; telefone = request.form['telefone']
    if not nome or not email:
        flash('Nome e E-mail são obrigatórios.', 'danger'); return redirect(url_for('participantes'))
    if not EMAIL_REGEX.match(email):
        flash('Formato de e-mail inválido.', 'danger'); return redirect(url_for('participantes'))
    db = get_db()
    existente = db.execute('SELECT 1 FROM Participantes WHERE email = ? AND id_participante != ?', (email, id)).fetchone()
    if existente:
        flash('Este e-mail já está sendo usado por outro participante.', 'danger'); return redirect(url_for('participantes'))
    db.execute('UPDATE Participantes SET nome_completo = ?, email = ?, telefone = ? WHERE id_participante = ?', (nome, email, telefone, id))
    db.commit()
    flash('Participante atualizado com sucesso!', 'info'); return redirect(url_for('participantes'))

@app.route('/participantes/delete/<int:id>', methods=['POST'])
@login_required
def delete_participante(id):
    db = get_db()
    inscricoes = db.execute('SELECT 1 FROM Inscricoes WHERE id_participante_fk = ?', (id,)).fetchone()
    if inscricoes:
        flash('Não é possível excluir um participante que já está inscrito em eventos.', 'danger')
    else:
        db.execute('DELETE FROM Participantes WHERE id_participante = ?', (id,))
        db.commit()
        flash('Participante excluído com sucesso.', 'success')
    return redirect(url_for('participantes'))

# --- ROTAS DE INSCRIÇÕES (NOVO) ---

@app.route('/inscricoes')
@login_required
def inscricoes():
    db = get_db()
    
    # 1. Buscar contagem de inscritos para cada evento
    contagem_rows = db.execute('''
        SELECT id_evento_fk, COUNT(*) as inscritos 
        FROM Inscricoes 
        GROUP BY id_evento_fk
    ''').fetchall()
    contagem_inscritos = {row['id_evento_fk']: row['inscritos'] for row in contagem_rows}

    # 2. Buscar todos os eventos
    db_eventos = db.execute('SELECT * FROM Eventos').fetchall()
    eventos_lista = []
    for row in db_eventos:
        evento = dict(row)
        inscritos = contagem_inscritos.get(evento['id_evento'], 0)
        evento['vagas_restantes'] = evento['vagas_totais'] - inscritos
        eventos_lista.append(evento)
    
    # 3. Ordenar eventos alfabeticamente usando Insertion Sort (RF07)
    eventos_ordenados = insertion_sort(eventos_lista)

    # 4. Buscar todos os participantes (para o 2º dropdown)
    db_participantes = db.execute('SELECT * FROM Participantes ORDER BY nome_completo').fetchall()
    participantes = [dict(row) for row in db_participantes]
    
    # 5. Buscar inscrições existentes (para a tabela da direita)
    db_inscricoes = db.execute('''
        SELECT i.id_inscricao, e.titulo as titulo_evento, p.nome_completo as nome_participante, i.data_hora_inscricao
        FROM Inscricoes i
        JOIN Eventos e ON i.id_evento_fk = e.id_evento
        JOIN Participantes p ON i.id_participante_fk = p.id_participante
        ORDER BY i.data_hora_inscricao DESC
    ''').fetchall()
    
    inscricoes_lista = []
    for row in db_inscricoes:
        insc_dict = dict(row)
        insc_dict['data_obj'] = datetime.fromisoformat(insc_dict['data_hora_inscricao'])
        inscricoes_lista.append(insc_dict)

    return render_template('inscricoes.html', 
                           eventos=eventos_ordenados, 
                           participantes=participantes, 
                           inscricoes=inscricoes_lista)

@app.route('/inscricoes/add', methods=['POST'])
@login_required
def add_inscricao():
    id_evento = int(request.form['id_evento'])
    id_participante = int(request.form['id_participante'])
    
    db = get_db()
    
    # 1. Verifica se já está inscrito
    existente = db.execute('SELECT 1 FROM Inscricoes WHERE id_evento_fk = ? AND id_participante_fk = ?', (id_evento, id_participante)).fetchone()
    if existente:
        flash('Este participante já está inscrito neste evento.', 'warning')
        return redirect(url_for('inscricoes'))
        
    # 2. Verifica vagas (RF08)
    evento = db.execute('SELECT vagas_totais FROM Eventos WHERE id_evento = ?', (id_evento,)).fetchone()
    inscritos = db.execute('SELECT COUNT(*) as total FROM Inscricoes WHERE id_evento_fk = ?', (id_evento,)).fetchone()
    
    if inscritos['total'] >= evento['vagas_totais']:
        flash('VAGAS ESGOTADAS! A inscrição não pôde ser realizada.', 'danger')
        return redirect(url_for('inscricoes'))

    # 3. Se tudo ok, registra a inscrição
    data_agora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    db.execute('INSERT INTO Inscricoes (id_evento_fk, id_participante_fk, data_hora_inscricao) VALUES (?, ?, ?)',
               (id_evento, id_participante, data_agora))
    db.commit()
    
    flash('Inscrição realizada com sucesso!', 'success')
    return redirect(url_for('inscricoes'))

@app.route('/inscricoes/delete/<int:id>', methods=['POST'])
@login_required
def delete_inscricao(id):
    db = get_db()
    db.execute('DELETE FROM Inscricoes WHERE id_inscricao = ?', (id,))
    db.commit()
    flash('Inscrição cancelada com sucesso.', 'success')
    return redirect(url_for('inscricoes'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)