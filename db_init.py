from application.models import db, User
from datetime import date

def initialize_database():

    db.create_all()


    admin_user = User.query.filter_by(username="admin@example.com").first()
    if not admin_user:
        admin_user = User(
            username="admin@example.com",
            full_name="Administrator",
            qualification="Master's Degree", 
            dob=date(2022, 5, 5),
            type="admin",
        )
 
        admin_user.set_password("admin123")
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created with username: 'admin@example.com' and password: 'admin123'")
    else:
        print("Admin user already exists.")