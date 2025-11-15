#!/usr/bin/env python3
"""
PostgreSQL user and database management script.
Uses docker compose exec to manage PostgreSQL without requiring credentials.
"""
import argparse
import secrets
import string
import subprocess
import sys


def run_psql_command(sql_command: str) -> tuple[bool, str]:
    """Execute a PostgreSQL command via docker compose exec."""
    cmd = [
        "docker", "compose", "exec", "-T", "db",
        "sh", "-c",
        f'PGPASSWORD=$POSTGRES_PASSWORD psql -U $POSTGRES_USER -d postgres -c "{sql_command}"'
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stdout + result.stderr


def user_exists(username: str) -> bool:
    """Check if a PostgreSQL user exists."""
    sql = f"SELECT 1 FROM pg_roles WHERE rolname='{username}'"
    success, output = run_psql_command(sql)
    return success and "(1 row)" in output


def create_user(username: str, password: str) -> bool:
    """Create a PostgreSQL user."""
    sql = f"CREATE USER {username} WITH PASSWORD '{password}'"
    success, output = run_psql_command(sql)
    if success:
        print(f"User '{username}' created successfully")
        return True
    print(f"Failed to create user: {output}", file=sys.stderr)
    return False


def reset_password(username: str, password: str) -> bool:
    """Reset a PostgreSQL user's password."""
    sql = f"ALTER USER {username} WITH PASSWORD '{password}'"
    success, output = run_psql_command(sql)
    if success:
        print(f"Password for user '{username}' updated successfully")
        return True
    print(f"Failed to update password: {output}", file=sys.stderr)
    return False


def database_exists(dbname: str) -> bool:
    """Check if a PostgreSQL database exists."""
    sql = f"SELECT 1 FROM pg_database WHERE datname='{dbname}'"
    success, output = run_psql_command(sql)
    return success and "(1 row)" in output


def create_database(dbname: str, owner: str) -> bool:
    """Create a PostgreSQL database."""
    sql = f"CREATE DATABASE {dbname} OWNER {owner}"
    success, output = run_psql_command(sql)
    if success:
        print(f"Database '{dbname}' created successfully with owner '{owner}'")
        return True
    print(f"Failed to create database: {output}", file=sys.stderr)
    return False


def grant_privileges(username: str, dbname: str) -> bool:
    """Grant all privileges on a database to a user."""
    sql = f"GRANT ALL PRIVILEGES ON DATABASE {dbname} TO {username}"
    success, output = run_psql_command(sql)
    if success:
        print(f"Granted all privileges on '{dbname}' to '{username}'")
        return True
    print(f"Failed to grant privileges: {output}", file=sys.stderr)
    return False


def delete_user(username: str) -> bool:
    """Delete a PostgreSQL user."""
    sql = f"DROP USER IF EXISTS {username}"
    success, output = run_psql_command(sql)
    if success:
        print(f"User '{username}' deleted successfully")
        return True
    print(f"Failed to delete user: {output}", file=sys.stderr)
    return False


def delete_database(dbname: str) -> bool:
    """Delete a PostgreSQL database."""
    sql = f"DROP DATABASE IF EXISTS {dbname}"
    success, output = run_psql_command(sql)
    if success:
        print(f"Database '{dbname}' deleted successfully")
        return True
    print(f"Failed to delete database: {output}", file=sys.stderr)
    return False


def generate_random_password(length: int = 20) -> str:
    """Generate a secure random password."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def main():
    parser = argparse.ArgumentParser(
        description="Manage PostgreSQL users and databases via docker compose"
    )
    parser.add_argument("--user", help="PostgreSQL username")
    parser.add_argument("--password", help="User password")
    parser.add_argument("--database", help="Database name")
    parser.add_argument("--random-password", action="store_true",
                       help="Generate and use a random password")
    parser.add_argument("--delete-user", action="store_true",
                       help="Delete the specified user")
    parser.add_argument("--delete-db", action="store_true",
                       help="Delete the specified database")

    args = parser.parse_args()

    # Handle deletion operations
    if args.delete_user and args.delete_db:
        if not args.user or not args.database:
            print("Error: --user and --database required for deletion", file=sys.stderr)
            sys.exit(1)
        # Delete database first (user might own it)
        delete_database(args.database)
        delete_user(args.user)
        return

    if args.delete_user:
        if not args.user:
            print("Error: --user required for deletion", file=sys.stderr)
            sys.exit(1)
        delete_user(args.user)
        return

    if args.delete_db:
        if not args.database:
            print("Error: --database required for deletion", file=sys.stderr)
            sys.exit(1)
        delete_database(args.database)
        return

    # Handle create/update operations
    if not args.user or not args.database:
        print("Error: --user and --database required", file=sys.stderr)
        sys.exit(1)

    # Determine password
    if args.random_password:
        password = generate_random_password()
        print(f"Generated random password: {password}")
    elif args.password:
        password = args.password
    else:
        print("Error: --password or --random-password required", file=sys.stderr)
        sys.exit(1)

    # Ensure user exists
    if user_exists(args.user):
        print(f"User '{args.user}' already exists")
        reset_password(args.user, password)
    else:
        if not create_user(args.user, password):
            sys.exit(1)

    # Ensure database exists
    if database_exists(args.database):
        print(f"Database '{args.database}' already exists")
    else:
        if not create_database(args.database, args.user):
            sys.exit(1)

    # Grant privileges
    grant_privileges(args.user, args.database)

    print(f"\nSetup complete:")
    print(f"  User: {args.user}")
    print(f"  Database: {args.database}")
    if args.random_password:
        print(f"  Password: {password}")
    else:
        print(f"  Password: (set)")


if __name__ == "__main__":
    main()
