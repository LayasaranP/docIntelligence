from core.schema import RegisterSchema
from core.config import hash_password, user_collection


def register_user(register_user: RegisterSchema):
    """This function handles user registration by validating the provided data and storing it in the database."""
    try:

        existing_user = user_collection.find_one({"username": register_user.username})
        if existing_user:
            return {"message": "Username already exists"}

        hashed_password = hash_password(register_user.password)

        new_user = {
            "username": register_user.username,
            "email": register_user.email,
            "password": hashed_password,
            "pricing_plan": register_user.pricing_plan
        }

        user_collection.insert_one(new_user)

        return {"message": "User registered successfully"}

    except Exception as e:
        return {
            "message": f"Error occurred during user registration: {str(e)}"
        }
