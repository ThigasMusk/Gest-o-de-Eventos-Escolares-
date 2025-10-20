CREATE TABLE IF NOT EXISTS Usuarios (
    id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_usuario VARCHAR(50) NOT NULL UNIQUE,
    senha VARCHAR(100) NOT NULL,
    nome_completo VARCHAR(100)
);

-- Tabela de Eventos
CREATE TABLE IF NOT EXISTS Eventos (
    id_evento INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo VARCHAR(150) NOT NULL,
    descricao TEXT,
    data_hora_inicio DATETIME NOT NULL,
    local VARCHAR(100),
    vagas_totais INTEGER NOT NULL DEFAULT 0
);

-- Tabela de Participantes
CREATE TABLE IF NOT EXISTS Participantes (
    id_participante INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_completo VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    telefone VARCHAR(20)
);

-- Tabela de Inscrições (Associação Many-to-Many)
CREATE TABLE IF NOT EXISTS Inscricoes (
    id_inscricao INTEGER PRIMARY KEY AUTOINCREMENT,
    id_evento_fk INTEGER NOT NULL,
    id_participante_fk INTEGER NOT NULL,
    data_hora_inscricao DATETIME NOT NULL,
    FOREIGN KEY (id_evento_fk) REFERENCES Eventos (id_evento) ON DELETE CASCADE,
    FOREIGN KEY (id_participante_fk) REFERENCES Participantes (id_participante) ON DELETE CASCADE,
    -- Impede que o mesmo participante se inscreva duas vezes no mesmo evento
    UNIQUE(id_evento_fk, id_participante_fk) 
);

-- --- População Inicial (Dados de Exemplo) ---

-- Inserir um usuário administrador padrão
-- (Em um sistema real, a senha seria 'hashed')
INSERT INTO Usuarios (nome_usuario, senha, nome_completo) 
VALUES ('admin', 'admin', 'Administrador do Sistema');

-- Inserir alguns participantes de exemplo
INSERT INTO Participantes (nome_completo, email, telefone) 
VALUES 
('Ana Silva', 'ana.silva@email.com', '62 98888-1001'),
('Bruno Costa', 'bruno.costa@email.com', '62 98888-1002'),
('Carla Dias', 'carla.dias@email.com', '62 98888-1003'),
('Daniel Moreira', 'daniel.m@email.com', '62 98888-1004');

-- Inserir alguns eventos de exemplo
INSERT INTO Eventos (titulo, descricao, data_hora_inicio, local, vagas_totais) 
VALUES 
('Palestra de Robótica', 'Introdução à robótica com Arduino', '2025-11-10 15:00:00', 'Auditório Principal', 50),
('Oficina de Redação', 'Técnicas para o ENEM', '2025-11-12 09:00:00', 'Sala 302', 20),
('Feira de Ciências', 'Apresentação dos projetos do 3º ano', '2025-11-15 08:00:00', 'Ginásio', 200),
('Workshop de Python', 'Primeiros passos na programação', '2025-11-11 14:00:00', 'Laboratório 1', 2); -- Evento com poucas vagas para teste

-- Inserir inscrições de exemplo
INSERT INTO Inscricoes (id_evento_fk, id_participante_fk, data_hora_inscricao) 
VALUES 
(1, 1, '2025-10-18 10:05:00'), -- Ana na Palestra de Robótica
(1, 2, '2025-10-18 11:15:00'), -- Bruno na Palestra de Robótica
(2, 1, '2025-10-19 09:30:00'), -- Ana na Oficina de Redação
(4, 3, '2025-10-20 08:00:00'), -- Carla no Workshop de Python
(4, 4, '2025-10-20 08:10:00'); -- Daniel no Workshop de Python (Lotação máxima atingida)