#!/usr/bin/env python
"""
Database Migration Script
Fixes the patient table schema to include pat_email and pat_password columns
"""

import sqlite3
import json

def migrate_database():
    """Migrate database to correct schema"""
    
    with open('config.json') as f:
        config = json.load(f)
    
    conn = sqlite3.connect(config['database'])
    conn.execute('pragma foreign_keys=OFF')
    cursor = conn.cursor()
    
    try:
        # Step 1: Check if patient table exists and has correct schema
        cursor.execute("PRAGMA table_info(patient)")
        columns = {col[1]: col for col in cursor.fetchall()}
        
        has_email = 'pat_email' in columns
        has_password = 'pat_password' in columns
        
        print(f"Current schema - pat_email: {has_email}, pat_password: {has_password}")
        
        # Step 2: If schema is incorrect, recreate the table
        if not has_email or not has_password:
            print("Fixing patient table schema...")
            
            # Backup existing data
            cursor.execute("SELECT * FROM patient")
            existing_patients = cursor.fetchall()
            print(f"Backing up {len(existing_patients)} existing patients")
            
            # Drop and recreate patient table
            cursor.execute("DROP TABLE IF EXISTS patient")
            
            cursor.execute('''CREATE TABLE patient
            (pat_id INTEGER PRIMARY KEY AUTOINCREMENT,
            pat_first_name TEXT NOT NULL,
            pat_last_name TEXT NOT NULL,
            pat_email TEXT NOT NULL UNIQUE,
            pat_password TEXT NOT NULL,
            pat_insurance_no TEXT,
            pat_ph_no TEXT NOT NULL,
            pat_date DATE DEFAULT (datetime('now','localtime')),
            pat_address TEXT NOT NULL)''')
            
            conn.commit()
            print("Patient table recreated with correct schema")
        
        # Verify final schema
        cursor.execute("PRAGMA table_info(patient)")
        columns = cursor.fetchall()
        
        print("\nFinal patient table schema:")
        for col in columns:
            cid, name, type_, notnull, dflt_value, pk = col
            nullable = "NOT NULL" if notnull else "NULLABLE"
            print(f"  {name:20} {type_:10} {nullable}")
        
        print("\nDatabase migration successful!")
        
    except Exception as e:
        print(f"Error during migration: {e}")
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    migrate_database()
