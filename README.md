# PostgreSQL Docker Setup

Secure PostgreSQL with unprivileged user, local data persistence, and Python management CLI.

## Quick Start

```bash
# Setup
cp .env.example .env
docker compose up -d

# Create user + database with random password
./manage_db.py --user myapp --database myapp_db --random-password

# Connect
psql -h localhost -p 5432 -U myapp -d myapp_db
```

## Management Script

```bash
# Create/update user & database
./manage_db.py --user <name> --database <name> --password <pass>
./manage_db.py --user <name> --database <name> --random-password

# Delete
./manage_db.py --database <name> --delete-db
./manage_db.py --user <name> --delete-user
./manage_db.py --user <name> --database <name> --delete-user --delete-db
```

## Configuration

Edit `.env`:
```bash
POSTGRES_USER=postgres      # Admin user
POSTGRES_PASSWORD=postgres  # Admin password
POSTGRES_DB=bank           # Default database
POSTGRES_PORT=5432         # Host port
UID=1000                   # Your user ID
GID=1000                   # Your group ID
```

## Features

- Runs as unprivileged user (data owned by you)
- Data persists in `./data/`
- Health checks built-in
- No hardcoded credentials in script
- Secure random password generation

## License

MIT
