import os
import uuid
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Load environment variables
load_dotenv()

def test_database():
    """Test database operations directly."""
    DATABASE_URL = os.getenv("DATABASE_URL")
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Generate a test email
    test_email = f"test_{str(uuid.uuid4())[:8]}@example.com"
    
    with SessionLocal() as session:
        try:
            # Check if any users exist at all
            result = session.execute(text("SELECT COUNT(*) FROM \"user\""))
            count = result.fetchone()[0]
            print(f"Total users in database: {count}")
            
            # Check if our specific test email exists (though it shouldn't)
            result = session.execute(text("SELECT id, email FROM \"user\" WHERE email = :email"), {"email": test_email})
            user = result.fetchone()
            if user:
                print(f"User already exists with email: {user[1]}")
            else:
                print(f"Email {test_email} is not in the database")
                
            # Check for any duplicate emails
            result = session.execute(text("SELECT email, COUNT(*) FROM \"user\" GROUP BY email HAVING COUNT(*) > 1"))
            duplicates = result.fetchall()
            if duplicates:
                print("Duplicate emails found:")
                for dup in duplicates:
                    print(f"  {dup[0]}: {dup[1]} occurrences")
            else:
                print("No duplicate emails found")
                
            # Show all emails if there are any
            if count > 0:
                result = session.execute(text("SELECT id, email, created_at FROM \"user\" LIMIT 10"))
                users = result.fetchall()
                print("\nFirst 10 users in database:")
                for user in users:
                    print(f"  ID: {user[0]}, Email: {user[1]}, Created: {user[2]}")
                
        except Exception as e:
            print(f"Error querying database: {e}")

if __name__ == "__main__":
    test_database()