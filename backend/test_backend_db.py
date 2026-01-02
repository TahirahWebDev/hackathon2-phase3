from sqlmodel import Session, select
from src.database.database import engine
from src.models.user import User
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_users_with_backend_method():
    """Check users using the same method as the backend."""
    with Session(engine) as session:
        try:
            # Use the same query as in the UserService
            statement = select(User.email)
            result = session.exec(statement)
            users = result.all()
            
            if users:
                print(f"Found {len(users)} users in database:")
                for user in users:
                    print(f"  - {user}")
            else:
                print("No users found in database using backend method")
                
            # Try to create a test user to see if there are any constraints issues
            print("\nTesting user creation...")
            from src.services.user_service import UserService
            import uuid
            
            test_email = f"test_{str(uuid.uuid4())[:8]}@example.com"
            try:
                user = UserService.create_user(
                    session=session,
                    email=test_email,
                    password="testpassword123"
                )
                print(f"Successfully created test user: {user.email}")
                
                # Now try to create the same user again to trigger the conflict
                try:
                    UserService.create_user(
                        session=session,
                        email=test_email,
                        password="testpassword123"
                    )
                    print("ERROR: Should have failed to create duplicate user")
                except ValueError as e:
                    print(f"Correctly caught duplicate user error: {e}")
                    
                # Clean up - delete the test user
                session.delete(user)
                session.commit()
                print("Cleaned up test user")
                
            except Exception as e:
                print(f"Error during test: {e}")
                
        except Exception as e:
            print(f"Error querying users: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    check_users_with_backend_method()