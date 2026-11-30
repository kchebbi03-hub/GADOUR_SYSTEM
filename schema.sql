-- schema.sql : Base de Données SQLite pour GADOUR

-- 1. Table des Demandes d'Outils (Module 1 & 2)
CREATE TABLE IF NOT EXISTS tool_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    operator_name TEXT NOT NULL,
    workstation TEXT NOT NULL,
    tool_requested TEXT NOT NULL,
    quantity INTEGER DEFAULT 1,
    priority TEXT CHECK(priority IN ('Low', 'Normal', 'Urgent')) DEFAULT 'Normal',
    status TEXT CHECK(status IN ('Pending', 'Assigned', 'In delivery', 'Delivered', 'Failed')) DEFAULT 'Pending',
    request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    assigned_at TIMESTAMP,
    completed_at TIMESTAMP
);

-- 2. Table des Pannes et Diagnostics (Module 3)
CREATE TABLE IF NOT EXISTS maintenance_tickets (
    ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id TEXT NOT NULL,
    workstation TEXT NOT NULL,
    failure_description TEXT NOT NULL,
    symptoms TEXT,
    error_code TEXT,
    priority TEXT CHECK(priority IN ('Low', 'Medium', 'High', 'Critical')) DEFAULT 'Medium',
    status TEXT CHECK(status IN ('Pending', 'In Progress', 'Resolved', 'Failed')) DEFAULT 'Pending',
    ai_suggestion TEXT,
    self_fix_allowed BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Table des Logs de Connaissance et RAG (Module 4)
CREATE TABLE IF NOT EXISTS knowledge_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_text TEXT NOT NULL,
    retrieved_source TEXT,
    response_text TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Table des Interactions Vocales (Voice Agent Transcript)
CREATE TABLE IF NOT EXISTS voice_interactions (
    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    speaker TEXT NOT NULL, -- 'Operator' ou 'Gadour'
    message TEXT NOT NULL,
    context_type TEXT, -- 'Tool_Request', 'Failure_Diagnosis', 'General'
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
