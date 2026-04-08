CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS roles (
    id SERIAL PRIMARY KEY,
    role_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS levels (
    id SERIAL PRIMARY KEY,
    level_name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    role_id INTEGER REFERENCES roles(id) ON DELETE CASCADE,
    level_id INTEGER REFERENCES levels(id) ON DELETE CASCADE,
    round_type VARCHAR(50) NOT NULL, -- 'Aptitude', 'Technical', 'HR'
    question_text TEXT NOT NULL,
    options JSON,
    correct_answer TEXT
);

CREATE TABLE IF NOT EXISTS results (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    role_id INTEGER REFERENCES roles(id) ON DELETE CASCADE,
    level_id INTEGER REFERENCES levels(id) ON DELETE CASCADE,
    mode VARCHAR(50) DEFAULT 'Full',
    overall_score FLOAT,
    status VARCHAR(50), -- e.g., 'Completed', 'In Progress'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS answers (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    question_id INTEGER REFERENCES questions(id) ON DELETE CASCADE,
    result_id INTEGER REFERENCES results(id) ON DELETE CASCADE,
    user_answer TEXT,
    code_answer TEXT,
    is_correct BOOLEAN, -- Used for MCQ and Code Analysis
    confidence_score FLOAT,
    communication_score FLOAT,
    technical_score FLOAT,
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample roles
INSERT INTO roles (role_name) VALUES ('Software Engineer') ON CONFLICT DO NOTHING;
INSERT INTO roles (role_name) VALUES ('Data Analyst') ON CONFLICT DO NOTHING;

-- Insert sample levels
INSERT INTO levels (level_name) VALUES ('Beginner') ON CONFLICT DO NOTHING;
INSERT INTO levels (level_name) VALUES ('Intermediate') ON CONFLICT DO NOTHING;
INSERT INTO levels (level_name) VALUES ('Advanced') ON CONFLICT DO NOTHING;
