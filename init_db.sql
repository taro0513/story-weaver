-- 故事編織者數據庫初始化腳本

-- 啟用 pgvector 擴展（用於未來的語義搜索）
CREATE EXTENSION IF NOT EXISTS vector;

-- 啟用 UUID 擴展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 世界狀態表
CREATE TABLE world_states (
    id SERIAL PRIMARY KEY,
    world_name VARCHAR(255) NOT NULL,
    current_era VARCHAR(255) NOT NULL,
    active_factions JSONB DEFAULT '[]',
    key_characters JSONB DEFAULT '{}',
    important_locations JSONB DEFAULT '{}',
    ongoing_conflicts JSONB DEFAULT '[]',
    established_rules JSONB DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 故事線表
CREATE TABLE storylines (
    id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    color VARCHAR(20) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 事件表
CREATE TABLE timeline_events (
    event_id VARCHAR(50) PRIMARY KEY,
    storyline_id VARCHAR(100) REFERENCES storylines(id) ON DELETE SET NULL,
    timestamp VARCHAR(255) NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT NOT NULL,
    characters_involved JSONB DEFAULT '[]',
    locations JSONB DEFAULT '[]',
    consequences JSONB DEFAULT '[]',
    facts_established JSONB DEFAULT '[]',
    tags JSONB DEFAULT '[]',
    position JSONB DEFAULT '{"x": 100, "y": 100}',
    embedding vector(1536),  -- 為 OpenAI embeddings 預留（可選）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 事件連接表（圖關係）
CREATE TABLE event_connections (
    id SERIAL PRIMARY KEY,
    from_event_id VARCHAR(50) REFERENCES timeline_events(event_id) ON DELETE CASCADE,
    to_event_id VARCHAR(50) REFERENCES timeline_events(event_id) ON DELETE CASCADE,
    connection_type VARCHAR(50) DEFAULT 'leads_to',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(from_event_id, to_event_id)
);

-- 不可變事實表
CREATE TABLE immutable_facts (
    id SERIAL PRIMARY KEY,
    fact TEXT NOT NULL,
    source_event_id VARCHAR(50) REFERENCES timeline_events(event_id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 創建索引以提高查詢性能
CREATE INDEX idx_events_storyline ON timeline_events(storyline_id);
CREATE INDEX idx_events_type ON timeline_events(event_type);
CREATE INDEX idx_events_timestamp ON timeline_events(timestamp);
CREATE INDEX idx_events_tags ON timeline_events USING GIN (tags);
CREATE INDEX idx_events_characters ON timeline_events USING GIN (characters_involved);
CREATE INDEX idx_connections_from ON event_connections(from_event_id);
CREATE INDEX idx_connections_to ON event_connections(to_event_id);

-- 全文搜索索引
CREATE INDEX idx_events_description_fts ON timeline_events USING GIN (to_tsvector('english', description));
CREATE INDEX idx_events_title_fts ON timeline_events USING GIN (to_tsvector('english', title));

-- 向量相似度搜索索引（如果使用 embeddings）
CREATE INDEX idx_events_embedding ON timeline_events USING ivfflat (embedding vector_cosine_ops);

-- 更新時間戳觸發器函數
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 為各表添加更新時間戳觸發器
CREATE TRIGGER update_world_states_updated_at BEFORE UPDATE ON world_states
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_storylines_updated_at BEFORE UPDATE ON storylines
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_events_updated_at BEFORE UPDATE ON timeline_events
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 插入默認故事線
INSERT INTO storylines (id, name, color, description) VALUES
    ('main', '主線劇情', '#58a6ff', '主要故事線'),
    ('side1', '支線:北方戰爭', '#f85149', '北方地區的戰爭事件'),
    ('side2', '支線:商會陰謀', '#3fb950', '商業陰謀相關事件');

-- 插入默認世界狀態
INSERT INTO world_states (
    world_name,
    current_era,
    active_factions,
    key_characters,
    important_locations,
    ongoing_conflicts,
    established_rules
) VALUES (
    '埃爾迪亞大陸',
    '新紀元 第1年',
    '["白銀騎士團", "紅蓮法師塔", "翡翠商會", "暗影刺客工會"]'::jsonb,
    '{"亞瑟·聖光": "白銀騎士團團長", "梅林·星辰": "紅蓮法師塔塔主"}'::jsonb,
    '{"聖光堡壘": "白銀騎士團總部", "世界樹": "連接天地的巨樹"}'::jsonb,
    '["各勢力爭奪創世寶石", "魔物大軍入侵"]'::jsonb,
    '["魔法能量來自世界樹", "玩家是穿越者擁有重生能力"]'::jsonb
);

-- 創建視圖：事件及其連接數
CREATE VIEW event_stats AS
SELECT 
    e.event_id,
    e.title,
    e.storyline_id,
    e.event_type,
    COUNT(DISTINCT ec1.id) as outgoing_connections,
    COUNT(DISTINCT ec2.id) as incoming_connections,
    e.created_at
FROM timeline_events e
LEFT JOIN event_connections ec1 ON e.event_id = ec1.from_event_id
LEFT JOIN event_connections ec2 ON e.event_id = ec2.to_event_id
GROUP BY e.event_id, e.title, e.storyline_id, e.event_type, e.created_at;

COMMENT ON TABLE timeline_events IS '故事時間線事件表';
COMMENT ON TABLE storylines IS '故事線配置表';
COMMENT ON TABLE event_connections IS '事件之間的連接關係';
COMMENT ON TABLE immutable_facts IS '已確立的不可變事實';
COMMENT ON COLUMN timeline_events.embedding IS 'OpenAI embedding 向量（用於語義搜索）';
