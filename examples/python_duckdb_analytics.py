#!/usr/bin/env python3
"""
Query 5.63 million Arabic verses in < 1 second using DuckDB directly over Diwan Al-Arab Parquet!

Install:
    pip install duckdb

Download:
    gh release download v2.0.0 -R Hzifa33/diwan-al-arab -p "*.parquet" -D downloads/
"""

import duckdb

con = duckdb.connect()

print("=== 1. Top 10 Poets by Total Verses ===")
print(
    con.sql(
        """
        SELECT name, era_name, poem_count, verse_count
        FROM 'downloads/poets.parquet'
        ORDER BY verse_count DESC
        LIMIT 10
        """
    )
)

print("\n=== 2. Poem Distribution by Literary Era ===")
print(
    con.sql(
        """
        SELECT era_name,
               COUNT(*) AS poems,
               SUM(verse_count) AS verses,
               ROUND(AVG(verse_count), 1) AS avg_verses
        FROM 'downloads/poems.parquet'
        GROUP BY era_name
        ORDER BY poems DESC
        """
    )
)

print("\n=== 3. Top 10 Arabic Poetic Meters (البحور العروضية) ===")
print(
    con.sql(
        """
        SELECT meter_name, COUNT(*) AS poems
        FROM 'downloads/poems.parquet'
        WHERE meter_name != 'غير مصنّف'
        GROUP BY meter_name
        ORDER BY poems DESC
        LIMIT 10
        """
    )
)

print("\n=== 4. Top Curated Feeling Verses (أطلس المشاعر) ===")
print(
    con.sql(
        """
        SELECT feeling_name, poet_name, sadr, ajuz
        FROM 'downloads/feeling_verses.parquet'
        ORDER BY rank_score DESC
        LIMIT 8
        """
    )
)

print("\n=== 5. Search Verses Containing 'الليل' and 'النجوم' ===")
print(
    con.sql(
        """
        SELECT v.poem_id, p.poet_name, v.sadr, v.ajuz
        FROM 'downloads/verses.parquet' v
        JOIN 'downloads/poems.parquet' p ON p.id = v.poem_id
        WHERE v.sadr LIKE '%الليل%' AND v.ajuz LIKE '%النجوم%'
        LIMIT 5
        """
    )
)
