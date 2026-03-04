-- QUICK FIX: Add language_selection to userstate enum
-- Run this immediately to fix the error:
-- docker exec -it Vectra_db psql -U postgres -d Vectra_bot -c "ALTER TYPE userstate ADD VALUE IF NOT EXISTS 'language_selection';"

-- However, PostgreSQL doesn't support IF NOT EXISTS for ADD VALUE
-- So we need to check first:

DO $$ 
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_enum 
        WHERE enumlabel = 'language_selection' 
        AND enumtypid = (SELECT oid FROM pg_type WHERE typname = 'userstate')
    ) THEN
        ALTER TYPE userstate ADD VALUE 'language_selection';
        RAISE NOTICE 'Added language_selection to userstate enum';
    ELSE
        RAISE NOTICE 'language_selection already exists';
    END IF;
END $$;

