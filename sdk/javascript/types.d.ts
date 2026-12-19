export interface Verse {
  sadr: string;
  ajuz: string;
}

export interface VerseRecord {
  poem_id: number;
  poet_id: number;
  era_id: number;
  meter_id: number;
  verse_index: number;
  sadr: string;
  ajuz: string;
}

export interface Poem {
  id: number;
  slug: string;
  title: string;
  title_norm: string;
  poet_id: number;
  poet_name: string;
  era_id: number;
  era_name: string;
  meter_id: number;
  meter_name: string;
  theme_id: number | null;
  theme_name: string;
  rhyme_id: number;
  rhyme_name: string;
  rhyme_letter: string;
  poem_type_id: number | null;
  poem_type_name: string;
  meter_note: string;
  verse_count: number;
  has_diacritics: boolean;
  is_free_verse: boolean;
  verses: Verse[];
}

export interface Poet {
  id: number;
  slug: string;
  era_id: number;
  era_name: string;
  name: string;
  name_vocalized: string;
  name_norm: string;
  nickname: string;
  dates_hijri: string;
  dates_gregorian: string;
  poem_count: number;
  verse_count: number;
  bio: string;
}

export interface Era {
  id: number;
  slug: string;
  name: string;
  display_order: number;
  poet_count: number;
  poem_count: number;
}

export interface Meter {
  id: number;
  slug: string;
  name: string;
  poem_count: number;
}

export interface Theme {
  id: number;
  slug: string;
  name: string;
  poem_count: number;
}

export interface Rhyme {
  id: number;
  name: string;
  letter: string;
  poem_count: number;
}

export interface Collection {
  id: number;
  slug: string;
  name: string;
  poem_count: number;
}

export interface Feeling {
  id: number;
  slug: string;
  name: string;
  wheel_term: string | null;
  parent_slug: string | null;
  verse_count: number;
}

export interface FeelingVerse {
  feeling_id: number;
  feeling_slug: string;
  feeling_name: string;
  poem_id: number;
  poet_id: number;
  poet_name: string;
  era_name: string;
  verse_index: number;
  rank_score: number;
  sadr: string;
  ajuz: string;
}

export interface FeaturedVerse {
  id: number;
  poem_id: number;
  poet_id: number;
  era_id: number;
  verse_index: number;
  verse_count: number;
  sadr: string;
  ajuz: string;
  poet_name: string;
  era_name: string;
  category: string;
  tag: string;
}

export interface ReleaseAsset {
  name: string;
  size_bytes: number;
  size_mb: number;
  sha256: string;
  download_url: string;
}

export interface DatasetManifest {
  project: string;
  release_tag: string;
  generated_at_utc: string;
  repository: string;
  counts: {
    verses: number;
    poems: number;
    poets: number;
    eras: number;
    meters: number;
    rhymes: number;
    themes: number;
    poem_types: number;
    collections: number;
    collection_poems: number;
    feelings: number;
    feeling_verses: number;
    featured_verses: number;
  };
  assets: ReleaseAsset[];
}

export declare function stripDiacritics(text: string): string;
export declare function normalizeArabic(text: string): string;
export declare function packArabic(text: string): Uint8Array;
export declare function unpackArabic(data: Uint8Array, offset?: number, length?: number): string;
export declare function decodeBio(blob: Uint8Array | null | undefined): string;
export declare function parseVerses(body: string): Verse[];
export declare function streamJsonl<T = Poem>(filePath: string): AsyncGenerator<T, void, unknown>;
