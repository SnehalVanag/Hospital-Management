#!/usr/bin/env python
"""
Hospital Management System - Database Initialization
Run this before starting the Flask application to ensure the database schema is correct
"""

import sqlite3
import json
import os


def ensure_database_schema():
    """Ensure database has the correct schema"""
    
    with open('config.json') as f:
        config = json.load(f)
    
    db_file = config['database']
    conn = sqlite3.connect(db_file)
    conn.execute('pragma foreign_keys=ON')
    cursor = conn.cursor()
    
    try:
        # Check if patient table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='patient'")
        table_exists = cursor.fetchone() is not None
        
        if table_exists:
            # Check schema
            cursor.execute("PRAGMA table_info(patient)")
            columns = {col[1]: col for col in cursor.fetchall()}
            
            needs_migration = 'pat_email' not in columns or 'pat_password' not in columns
            
            if needs_migration:
                print("Detected schema mismatch. Migrating database...")
                
                # Drop and recreate the table with correct schema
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
                print("Patient table schema corrected")
        
        # Ensure all tables exist with correct schema
        create_tables(conn)
        conn.commit()
        print("Database schema verified and corrected")
        
    except Exception as e:
        print(f"Error during database initialization: {e}")
        raise
    finally:
        conn.close()


def create_tables(conn):
    """Create all required tables if they don't exist"""
    
    cursor = conn.cursor()
    
    # Patient table
    cursor.execute('''CREATE TABLE IF NOT EXISTS patient
    (pat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    pat_first_name TEXT NOT NULL,
    pat_last_name TEXT NOT NULL,
    pat_email TEXT NOT NULL UNIQUE,
    pat_password TEXT NOT NULL,
    pat_insurance_no TEXT,
    pat_ph_no TEXT NOT NULL,
    pat_date DATE DEFAULT (datetime('now','localtime')),
    pat_address TEXT NOT NULL)''')
    
    # Doctor table
    cursor.execute('''CREATE TABLE IF NOT EXISTS doctor
    (doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_first_name TEXT NOT NULL,
    doc_last_name TEXT NOT NULL,
    doc_ph_no TEXT NOT NULL,
    doc_date DATE DEFAULT (datetime('now','localtime')),
    doc_address TEXT NOT NULL)''')
    
    # Appointment table
    cursor.execute('''CREATE TABLE IF NOT EXISTS appointment
    (app_id INTEGER PRIMARY KEY AUTOINCREMENT,
    pat_id INTEGER NOT NULL,
    doc_id INTEGER NOT NULL,
    appointment_date DATE NOT NULL,
    FOREIGN KEY(pat_id) REFERENCES patient(pat_id),
    FOREIGN KEY(doc_id) REFERENCES doctor(doc_id))''')
    
    # Admin table
    cursor.execute('''CREATE TABLE IF NOT EXISTS admin
    (admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_name TEXT NOT NULL,
    admin_username TEXT NOT NULL UNIQUE,
    admin_email TEXT NOT NULL UNIQUE,
    admin_password TEXT NOT NULL,
    admin_date DATE DEFAULT (datetime('now','localtime')))''')
    
    conn.commit()


def print_schema_info():
    """Print current database schema for verification"""
    
    with open('config.json') as f:
        config = json.load(f)
    
    conn = sqlite3.connect(config['database'])
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("Database Schema Information")
    print("="*60)
    
    tables = ['patient', 'doctor', 'admin', 'appointment']
    
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table})")
        columns = cursor.fetchall()
        
        if columns:
            print(f"\nTable: {table}")
            print("-" * 60)
            for col in columns:
                cid, name, type_, notnull, dflt_value, pk = col
                nullable = "NOT NULL" if notnull else "NULL"
                print(f"  {name:25} {type_:15} {nullable}")
        else:
            print(f"\nTable: {table} - NOT FOUND")
    
    print("\n" + "="*60)
    conn.close()


if __name__ == '__main__':
    print("Initializing Hospital Management System Database...")
    print("-" * 60)
    ensure_database_schema()
    print_schema_info()
    print("\nDatabase initialization complete!")
