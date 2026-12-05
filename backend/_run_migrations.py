import os
os.system(".venv\\Scripts\\python.exe -m alembic revision --autogenerate -m \"add_profile_fields\"")
os.system(".venv\\Scripts\\python.exe -m alembic upgrade head")
