-- Diwan Al-Arab (ديوان العرب) — SQL Cookbook
-- Works directly on `diwan-al-arab-plain.db`

-- 1. Instant full-body Arabic search across 5.63M verses (diacritic-insensitive)
SELECT p.id, pt.name AS poet, e.name AS era, p.title, p.verse_count
FROM poems_body_fts f
JOIN poems p  ON p.id = f.rowid
JOIN poets pt ON pt.id = p.poet_id
JOIN eras e   ON e.id = p.era_id
WHERE poems_body_fts MATCH 'علي AND قدر AND اهل AND العزم'
LIMIT 15;

-- 2. Top 20 most prolific poets in Arabic literature
SELECT pt.name, e.name AS era, pt.poem_count, pt.verse_count
FROM poets pt
JOIN eras e ON e.id = pt.era_id
ORDER BY pt.verse_count DESC
LIMIT 20;

-- 3. Literary eras ranked chronologically
SELECT display_order, name, poet_count, poem_count
FROM eras
ORDER BY display_order ASC;

-- 4. Most popular poetic meters (البحور العروضية)
SELECT name, poem_count
FROM meters
WHERE poem_count > 0
ORDER BY poem_count DESC
LIMIT 15;

-- 5. Find vocalized classical poems on a specific meter (الكامل) and rhyme (الميم)
SELECT p.id, pt.name AS poet, p.title, p.verse_count
FROM poems p
JOIN poets pt ON pt.id = p.poet_id
JOIN meters m ON m.id = p.meter_id
JOIN rhymes r ON r.id = p.rhyme_id
WHERE m.name = 'الكامل'
  AND r.letter = 'م'
  AND p.has_diacritics = 1
  AND p.is_free_verse = 0
ORDER BY p.verse_count DESC
LIMIT 20;

-- 6. Browse the 16 curated literary anthologies (المختارات الأدبية)
SELECT id, slug, name, poem_count
FROM collections
ORDER BY id ASC;

-- 7. Explore top verses mapped to a specific emotion in the 127-emotion Feelings Atlas
SELECT fl.name AS feeling, pt.name AS poet, p.title, fv.verse_index, fv.rank_score
FROM feeling_verses fv
JOIN feelings fl ON fl.id = fv.feeling_id
JOIN poems p ON p.id = fv.poem_id
JOIN poets pt ON pt.id = p.poet_id
WHERE fl.slug = 'haneen'
ORDER BY fv.rank_score DESC
LIMIT 10;

-- 8. Random masterpiece ("بيت اليوم" / Verse of the Day)
SELECT sadr, ajuz, poet_name, era_name, category, tag
FROM featured_verses
ORDER BY RANDOM()
LIMIT 1;
