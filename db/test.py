from database import db,engine,Base
from models import *

# Create
user = User(name = "Saksham",
            email = "Athsham@gmail.com",
            password_hash ="1234")
# db.add(user)
# db.commit() 
# Read
# user_delete = db.query(User).filter(User.email == user.email).first()
# print(user_delete)

# Update

# user.name = "Saksham"
# db.commit()


#  Delete
# db.delete(user_delete)
# db.commit()

Base.metadata.create_all(bind=engine)
print("Tables Created")