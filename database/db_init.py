from flask_app.models import Base
from flask_app.db import engine

# Create all tables defined in models
Base.metadata.create_all(bind=engine)

print("✅ Database tables created successfully.")
