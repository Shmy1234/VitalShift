CREATE TABLE IF NOT EXISTS workspace(owner text PRIMARY KEY, admin boolean DEFAULT false);
CREATE TABLE IF NOT EXISTS runs(id text PRIMARY KEY, data jsonb NOT NULL);
CREATE TABLE IF NOT EXISTS entries(id uuid PRIMARY KEY DEFAULT gen_random_uuid(), owner text NOT NULL REFERENCES workspace(owner), parent uuid REFERENCES entries(id), name text NOT NULL, run text REFERENCES runs(id), starred boolean DEFAULT false, touched timestamptz DEFAULT now());
CREATE TABLE IF NOT EXISTS limits(key text PRIMARY KEY, used integer NOT NULL);
CREATE TABLE IF NOT EXISTS resets(at timestamptz DEFAULT now());
