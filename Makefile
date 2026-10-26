.PHONY: migrations migrate  run downgrade clear

MSG = $(or $(message),$(m),new_migration)

# Run Alembic to generate a new migration automatically
migrations:
	alembic revision --autogenerate -m "$(MSG)"

# Apply the latest Alembic migrations to your database
migrate:
	alembic upgrade head
# Start the FastAPI server using the built-in FastAPI CLI
run dev:
	uvicorn app.main:app --reload --port 8000

downgrade:
	alembic downgrade -1

clear:
	# This command will drop all tables in the database. Use with caution!
	alembic downgrade base
