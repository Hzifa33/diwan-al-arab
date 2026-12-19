-- Diwan Al-Arab (ديوان العرب) — Production MySQL 8.0+ Schema (utf8mb4)

CREATE DATABASE IF NOT EXISTS diwan_al_arab
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE diwan_al_arab;

CREATE TABLE eras (
    id SMALLINT UNSIGNED PRIMARY KEY,
    slug VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(128) NOT NULL UNIQUE,
    display_order SMALLINT UNSIGNED NOT NULL,
    poet_count INT UNSIGNED NOT NULL DEFAULT 0,
    poem_count INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE meters (
    id SMALLINT UNSIGNED PRIMARY KEY,
    slug VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(128) NOT NULL UNIQUE,
    poem_count INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE themes (
    id SMALLINT UNSIGNED PRIMARY KEY,
    slug VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(128) NOT NULL UNIQUE,
    poem_count INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE rhymes (
    id SMALLINT UNSIGNED PRIMARY KEY,
    name VARCHAR(64) NOT NULL UNIQUE,
    letter VARCHAR(32) NOT NULL,
    poem_count INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE poem_types (
    id SMALLINT UNSIGNED PRIMARY KEY,
    slug VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(128) NOT NULL UNIQUE,
    poem_count INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE collections (
    id SMALLINT UNSIGNED PRIMARY KEY,
    slug VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(128) NOT NULL UNIQUE,
    poem_count INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE feelings (
    id SMALLINT UNSIGNED PRIMARY KEY,
    slug VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(128) NOT NULL,
    wheel_term VARCHAR(128) NULL,
    parent_slug VARCHAR(64) NULL,
    verse_count INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE poets (
    id INT UNSIGNED PRIMARY KEY,
    slug VARCHAR(255) NOT NULL UNIQUE,
    era_id SMALLINT UNSIGNED NOT NULL,
    era_name VARCHAR(128) NOT NULL DEFAULT '',
    name VARCHAR(255) NOT NULL,
    name_vocalized VARCHAR(255) NOT NULL,
    name_norm VARCHAR(255) NOT NULL,
    nickname VARCHAR(255) NOT NULL DEFAULT '',
    dates_hijri VARCHAR(128) NOT NULL DEFAULT '',
    dates_gregorian VARCHAR(128) NOT NULL DEFAULT '',
    poem_count INT UNSIGNED NOT NULL DEFAULT 0,
    verse_count INT UNSIGNED NOT NULL DEFAULT 0,
    bio MEDIUMTEXT NOT NULL,
    KEY idx_poets_era (era_id, poem_count DESC),
    FULLTEXT KEY ft_poets_name (name, name_norm)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE poems (
    id INT UNSIGNED PRIMARY KEY,
    slug VARCHAR(255) NOT NULL,
    title VARCHAR(512) NOT NULL,
    poet_id INT UNSIGNED NOT NULL,
    poet_name VARCHAR(255) NOT NULL DEFAULT '',
    era_id SMALLINT UNSIGNED NOT NULL,
    era_name VARCHAR(128) NOT NULL DEFAULT '',
    meter_id SMALLINT UNSIGNED NOT NULL,
    meter_name VARCHAR(128) NOT NULL DEFAULT '',
    theme_id SMALLINT UNSIGNED NULL,
    theme_name VARCHAR(128) NOT NULL DEFAULT '',
    rhyme_id SMALLINT UNSIGNED NOT NULL,
    rhyme_letter VARCHAR(32) NOT NULL DEFAULT '',
    poem_type_name VARCHAR(128) NOT NULL DEFAULT '',
    verse_count INT UNSIGNED NOT NULL,
    has_diacritics TINYINT(1) NOT NULL DEFAULT 0,
    is_free_verse TINYINT(1) NOT NULL DEFAULT 0,
    body MEDIUMTEXT NOT NULL,
    KEY idx_poems_poet (poet_id),
    KEY idx_poems_era_meter (era_id, meter_id),
    KEY idx_poems_theme (theme_id),
    FULLTEXT KEY ft_poems_text (title, body)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE collection_poems (
    collection_id SMALLINT UNSIGNED NOT NULL,
    poem_id INT UNSIGNED NOT NULL,
    PRIMARY KEY (collection_id, poem_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE feeling_verses (
    feeling_id SMALLINT UNSIGNED NOT NULL,
    feeling_slug VARCHAR(64) NOT NULL DEFAULT '',
    feeling_name VARCHAR(128) NOT NULL DEFAULT '',
    poem_id INT UNSIGNED NOT NULL,
    poet_id INT UNSIGNED NOT NULL DEFAULT 0,
    poet_name VARCHAR(255) NOT NULL DEFAULT '',
    era_name VARCHAR(128) NOT NULL DEFAULT '',
    verse_index INT UNSIGNED NOT NULL,
    rank_score INT NOT NULL DEFAULT 0,
    sadr VARCHAR(512) NOT NULL DEFAULT '',
    ajuz VARCHAR(512) NOT NULL DEFAULT '',
    PRIMARY KEY (feeling_id, poem_id),
    KEY idx_feeling_verses_rank (feeling_id, rank_score DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE featured_verses (
    id INT UNSIGNED PRIMARY KEY,
    poem_id INT UNSIGNED NOT NULL,
    poet_id INT UNSIGNED NOT NULL,
    era_id SMALLINT UNSIGNED NOT NULL,
    verse_index INT UNSIGNED NOT NULL,
    verse_count INT UNSIGNED NOT NULL DEFAULT 0,
    sadr VARCHAR(512) NOT NULL,
    ajuz VARCHAR(512) NOT NULL,
    poet_name VARCHAR(255) NOT NULL,
    era_name VARCHAR(128) NOT NULL,
    category VARCHAR(128) NOT NULL,
    tag VARCHAR(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
