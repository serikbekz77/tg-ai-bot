-- Migration: Convert enum columns to VARCHAR strings
-- This fixes the enum value mismatch issue
-- Run: Get-Content migration_convert_enums_to_strings.sql | docker exec -i Vectra_db psql -U postgres -d Vectra_bot

-- Step 1: Convert state column from enum to VARCHAR
DO $$ 
BEGIN
    -- Check if state is an enum type
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'state' 
        AND udt_name = 'userstate'
    ) THEN
        ALTER TABLE users ALTER COLUMN state TYPE VARCHAR(50) USING state::text;
        RAISE NOTICE 'Converted state column from enum to VARCHAR';
    ELSE
        RAISE NOTICE 'State column is already VARCHAR or does not exist';
    END IF;
END $$;

-- Step 2: Convert language column from enum to VARCHAR (if it exists as enum)
DO $$ 
BEGIN
    -- Check if language is an enum type
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'language' 
        AND udt_name = 'userlanguage'
    ) THEN
        ALTER TABLE users ALTER COLUMN language TYPE VARCHAR(20) USING language::text;
        RAISE NOTICE 'Converted language column from enum to VARCHAR';
    ELSE
        RAISE NOTICE 'Language column is already VARCHAR or does not exist';
    END IF;
END $$;

-- Verify the changes
SELECT column_name, data_type, udt_name 
FROM information_schema.columns 
WHERE table_name = 'users' 
AND column_name IN ('state', 'language');

