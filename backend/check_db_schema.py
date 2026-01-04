"""
Script to check and update the database schema
"""
from src.database import engine
from src.models.base import BaseSQLModel
from sqlalchemy import inspect
import sys

def check_and_update_schema():
    print("Checking database schema...")
    
    # Get the current table names
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"Existing tables: {tables}")
    
    # Print the columns for the users table if it exists
    if "users" in tables:
        columns = inspector.get_columns("users")
        print("\nColumns in 'users' table:")
        for col in columns:
            print(f"  - {col['name']}: {col['type']} (nullable: {col['nullable']})")
    
    print("\nRecreating tables to ensure schema matches models...")
    
    # Drop and recreate all tables to ensure they match the models
    BaseSQLModel.metadata.drop_all(engine)
    print("All tables dropped.")
    
    # Create all tables based on the current models
    BaseSQLModel.metadata.create_all(engine)
    print("All tables recreated based on current models.")
    
    # Verify the new schema
    tables = inspector.get_table_names()
    print(f"\nNew table structure: {tables}")
    
    if "users" in tables:
        columns = inspector.get_columns("users")
        print("\nColumns in 'users' table after update:")
        for col in columns:
            print(f"  - {col['name']}: {col['type']} (nullable: {col['nullable']})")
    
    print("\nDatabase schema has been updated to match the current models.")

if __name__ == "__main__":
    check_and_update_schema()