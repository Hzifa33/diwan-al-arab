-- Diwan Al-Arab (ديوان العرب) — Plain-Text UTF-8 SQLite Schema + FTS5
-- Zero custom codecs required: `poems.body` and `poets.bio` are standard UTF-8 text.

CREATE TABLE eras (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL UNIQUE,
    display_order INTEGER NOT NULL,
    poet_count INTEGER NOT NULL DEFAULT 0,
    poem_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE meters (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL UNIQUE,
    poem_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE themes (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL UNIQUE,
    poem_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE rhymes (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    letter TEXT NOT NULL,
    poem_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE poem_types (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL UNIQUE,
    poem_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE collections (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL UNIQUE,
    poem_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE feelings (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    wheel_term TEXT,
    parent_slug TEXT,
    verse_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE poets (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    era_id INTEGER NOT NULL REFERENCES eras(id),
    name TEXT NOT NULL,
    name_vocalized TEXT NOT NULL,
    name_norm TEXT NOT NULL,
    nickname TEXT NOT NULL DEFAULT '',
    dates_hijri TEXT NOT NULL DEFAULT '',
    dates_gregorian TEXT NOT NULL DEFAULT '',
    poem_count INTEGER NOT NULL DEFAULT 0,
    verse_count INTEGER NOT NULL DEFAULT 0,
    bio TEXT NOT NULL DEFAULT ''
);

CREATE TABLE poems (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL,
    poet_id INTEGER NOT NULL REFERENCES poets(id),
    era_id INTEGER NOT NULL REFERENCES eras(id),
    meter_id INTEGER NOT NULL REFERENCES meters(id),
    theme_id INTEGER REFERENCES themes(id),
    rhyme_id INTEGER NOT NULL REFERENCES rhymes(id),
    poem_type_id INTEGER REFERENCES poem_types(id),
    meter_note TEXT NOT NULL DEFAULT '',
    title TEXT NOT NULL,
    title_norm TEXT NOT NULL,
    verse_count INTEGER NOT NULL,
    has_diacritics INTEGER NOT NULL DEFAULT 0,
    is_free_verse INTEGER NOT NULL DEFAULT 0,
    body TEXT NOT NULL
);

CREATE TABLE collection_poems (
    collection_id INTEGER NOT NULL REFERENCES collections(id),
    poem_id INTEGER NOT NULL REFERENCES poems(id),
    PRIMARY KEY (collection_id, poem_id)
) WITHOUT ROWID;

CREATE TABLE feeling_verses (
    feeling_id INTEGER NOT NULL REFERENCES feelings(id),
    poem_id INTEGER NOT NULL REFERENCES poems(id),
    verse_index INTEGER NOT NULL,
    rank_score INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (feeling_id, poem_id)
) WITHOUT ROWID;

CREATE TABLE featured_verses (
    id INTEGER PRIMARY KEY,
    poem_id INTEGER NOT NULL REFERENCES poems(id),
    poet_id INTEGER NOT NULL REFERENCES poets(id),
    era_id INTEGER NOT NULL REFERENCES eras(id),
    verse_index INTEGER NOT NULL,
    verse_count INTEGER NOT NULL DEFAULT 0,
    sadr TEXT NOT NULL,
    ajuz TEXT NOT NULL,
    poet_name TEXT NOT NULL,
    era_name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'خالدات',
    tag TEXT NOT NULL DEFAULT 'من عيون الشعر'
);

CREATE TABLE metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Relational & Covering Sort Indexes
CREATE INDEX idx_poets_era ON poets(era_id, poem_count DESC, name_norm ASC);
CREATE INDEX idx_poets_sort ON poets(poem_count DESC, name_norm ASC);
CREATE INDEX idx_poems_poet ON poems(poet_id, verse_count DESC);
CREATE INDEX idx_poems_era ON poems(era_id, is_free_verse ASC, has_diacritics DESC, verse_count DESC);
CREATE INDEX idx_poems_meter ON poems(meter_id, is_free_verse ASC, has_diacritics DESC, verse_count DESC);
CREATE INDEX idx_poems_rhyme ON poems(rhyme_id, is_free_verse ASC, has_diacritics DESC, verse_count DESC);
CREATE INDEX idx_poems_theme ON poems(theme_id, is_free_verse ASC, has_diacritics DESC, verse_count DESC);
CREATE INDEX idx_feeling_verses_rank ON feeling_verses(feeling_id, rank_score DESC);

-- Full-Text Search (FTS5)
CREATE VIRTUAL TABLE poems_title_fts USING fts5(
    title_norm,
    content='poems',
    content_rowid='id',
    tokenize='unicode61 remove_diacritics 0'
);

CREATE VIRTUAL TABLE poets_fts USING fts5(
    name_norm,
    content='poets',
    content_rowid='id',
    tokenize='unicode61 remove_diacritics 0'
);

CREATE VIRTUAL TABLE poems_body_fts USING fts5(
    body_norm,
    content='',
    detail=none,
    tokenize='unicode61'
);
