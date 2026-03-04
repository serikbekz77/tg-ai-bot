-- Manual migration script to add language column to users table
-- Run this if automatic migration doesn't work:
-- docker exec -it Vectra_db psql -U postgres -d Vectra_bot -f /path/to/migration_add_language.sql
-- Or copy-paste these commands into psql

-- Step 1: Create the userlanguage enum type (if it doesn't exist)
DO $$ BEGIN
    CREATE TYPE userlanguage AS ENUM ('kazakh', 'russian', 'english');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Step 2: Add language column to users table (if it doesn't exist)
DO $$ BEGIN
    ALTER TABLE users ADD COLUMN language userlanguage;
EXCEPTION
    WHEN duplicate_column THEN null;
END $$;

-- Step 3: Add 'language_selection' to userstate enum (if it doesn't exist)
-- This MUST be run in a separate transaction (PostgreSQL limitation)
DO $$ 
DECLARE
    enum_exists boolean;
    enum_type_oid oid;
BEGIN
    -- Get the enum type OID
    SELECT oid INTO enum_type_oid FROM pg_type WHERE typname = 'userstate';
    
    IF enum_type_oid IS NOT NULL THEN
        -- Check if value exists
        SELECT EXISTS (
            SELECT 1 FROM pg_enum 
            WHERE enumlabel = 'language_selection' 
            AND enumtypid = enum_type_oid
        ) INTO enum_exists;
        
        IF NOT enum_exists THEN
            ALTER TYPE userstate ADD VALUE 'language_selection';
            RAISE NOTICE 'Added language_selection to userstate enum';
        ELSE
            RAISE NOTICE 'language_selection already exists in userstate enum';
        END IF;
    ELSE
        RAISE NOTICE 'userstate enum type does not exist yet';
    END IF;
EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE 'Error adding enum value: %', SQLERRM;
END $$;

-- Verify the changes
SELECT column_name, data_type, udt_name 
FROM information_schema.columns 
WHERE table_name = 'users' AND column_name = 'language';

SELECT enumlabel 
FROM pg_enum 
WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname = 'userstate')
ORDER BY enumsortorder;

