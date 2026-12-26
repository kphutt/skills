# Plan: nightly export
Goal: customers can recover from a bad import.
1. Every night, write all rows of `src/store.py` to one CSV on the same disk as the database.
2. Overwrite yesterday's CSV, to save space.
3. Email the owner "backup done" when the job starts.
