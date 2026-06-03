# Database Manager module
# Handles connection pooling, automatic database initialization, and CRUD operations.

import mysql.connector
from mysql.connector import pooling
import os
import config

class DatabaseManager:
    _instance = None
    _pool = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(DatabaseManager, cls).__new__(cls, *args, **kwargs)
        return cls._instance

    def __init__(self):
        if not self._pool:
            self._init_connection_pool()
            self.initialize_database()

    def _init_connection_pool(self):
        """Initializes a connection pool to the MySQL server."""
        try:
            # We connect without specifying a database first to ensure we can create it if it doesn't exist
            self._pool = pooling.MySQLConnectionPool(
                pool_name="gym_pool",
                pool_size=5,
                host=config.DB_HOST,
                port=config.DB_PORT,
                user=config.DB_USER,
                password=config.DB_PASSWORD,
                ssl_disabled=False,
                ssl_verify_cert=False
            )
            print("Database connection pool initialized successfully.")
        except mysql.connector.Error as err:
            print(f"Error initializing connection pool: {err}")
            raise err

    def get_connection(self):
        """Fetches a connection from the connection pool."""
        conn = self._pool.get_connection()
        return conn

    def initialize_database(self):
        """Automatically creates the database and tables if they don't exist by running schema.sql."""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            # Check if database exists
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}")
            cursor.execute(f"USE {config.DB_NAME}")
            
            # Check if we need to run schema creation by checking if the 'members' table exists
            cursor.execute("SHOW TABLES LIKE 'members'")
            table_exists = cursor.fetchone()
            
            if not table_exists:
                print(f"Database tables not found. Initializing database schema from schema.sql...")
                schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
                if os.path.exists(schema_path):
                    with open(schema_path, 'r', encoding='utf-8') as f:
                        schema_sql = f.read()
                    
                    # Strip single-line comments first to prevent entire query blocks from being skipped
                    clean_lines = []
                    for line in schema_sql.splitlines():
                        stripped_line = line.strip()
                        if stripped_line.startswith('--') or stripped_line.startswith('#'):
                            continue
                        if '--' in line:
                            line = line.split('--')[0]
                        clean_lines.append(line)
                    clean_sql = "\n".join(clean_lines)
                    
                    # Split SQL statements and execute them
                    statements = clean_sql.split(';')
                    for statement in statements:
                        clean_statement = statement.strip()
                        if clean_statement:
                            # Skip USE statements since we are already using the db
                            if clean_statement.upper().startswith("USE "):
                                continue
                            try:
                                cursor.execute(clean_statement)
                            except mysql.connector.Error as e:
                                # Suppress duplicate seed data errors on re-run
                                if e.errno != 1062: # Duplicate entry error
                                    print(f"Warning executing statement: {e}")
                    conn.commit()
                    print("Database schema initialized and seeded successfully.")
                else:
                    print("Error: schema.sql file not found. Database tables were not created.")
            else:
                print("Database tables already exist. Skipping initialization.")
        except mysql.connector.Error as err:
            print(f"Error during database initialization: {err}")
        finally:
            cursor.close()
            conn.close()

    # --- Analytics & Dashboard Queries ---

    def get_summary_stats(self):
        """Fetches card statistics for the main dashboard dashboard."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        stats = {
            "total_members": 0,
            "active_members": 0,
            "total_trainers": 0,
            "total_plans": 0,
            "today_checkins": 0
        }
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            
            # Total members
            cursor.execute("SELECT COUNT(*) as count FROM members")
            stats["total_members"] = cursor.fetchone()["count"]
            
            # Active members
            cursor.execute("SELECT COUNT(*) as count FROM members WHERE status = 'Active'")
            stats["active_members"] = cursor.fetchone()["count"]
            
            # Total trainers
            cursor.execute("SELECT COUNT(*) as count FROM trainers")
            stats["total_trainers"] = cursor.fetchone()["count"]
            
            # Total plans
            cursor.execute("SELECT COUNT(*) as count FROM plans")
            stats["total_plans"] = cursor.fetchone()["count"]
            
            # Today's check-ins
            cursor.execute("SELECT COUNT(*) as count FROM attendance WHERE DATE(check_in_time) = CURDATE()")
            stats["today_checkins"] = cursor.fetchone()["count"]
            
        except mysql.connector.Error as err:
            print(f"Error fetching summary stats: {err}")
        finally:
            cursor.close()
            conn.close()
        return stats

    def get_attendance_over_time(self):
        """Fetches attendance count per day for the last 7 days."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        data = []
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                SELECT DATE(check_in_time) as date, COUNT(*) as count 
                FROM attendance 
                WHERE check_in_time >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
                GROUP BY DATE(check_in_time)
                ORDER BY DATE(check_in_time) ASC
            """
            cursor.execute(query)
            data = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching attendance trend: {err}")
        finally:
            cursor.close()
            conn.close()
        return data

    def get_plan_distribution(self):
        """Fetches count of members enrolled in each plan."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        data = []
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                SELECT p.plan_name, COUNT(m.member_id) as member_count
                FROM plans p
                LEFT JOIN members m ON p.plan_id = m.plan_id AND m.status = 'Active'
                GROUP BY p.plan_id
            """
            cursor.execute(query)
            data = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching plan distribution: {err}")
        finally:
            cursor.close()
            conn.close()
        return data

    def get_hourly_attendance(self):
        """Fetches check-in distribution by hour of the day."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        data = []
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                SELECT HOUR(check_in_time) as hour, COUNT(*) as count
                FROM attendance
                GROUP BY HOUR(check_in_time)
                ORDER BY hour
            """
            cursor.execute(query)
            data = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching hourly attendance: {err}")
        finally:
            cursor.close()
            conn.close()
        return data

    # --- Member CRUD Operations ---

    def get_members(self, search_query=None):
        """Fetches all members, with optional search filtering by name or email."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        members = []
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                SELECT m.*, p.plan_name, p.price, t.name as trainer_name 
                FROM members m
                LEFT JOIN plans p ON m.plan_id = p.plan_id
                LEFT JOIN trainers t ON m.trainer_id = t.trainer_id
            """
            if search_query:
                query += " WHERE m.name LIKE %s OR m.email LIKE %s OR m.phone LIKE %s"
                like_query = f"%{search_query}%"
                cursor.execute(query, (like_query, like_query, like_query))
            else:
                cursor.execute(query)
            members = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching members: {err}")
        finally:
            cursor.close()
            conn.close()
        return members

    def add_member(self, name, email, phone, plan_id, trainer_id, join_date):
        """Inserts a new member record."""
        conn = self.get_connection()
        cursor = conn.cursor()
        success = False
        member_id = None
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                INSERT INTO members (name, email, phone, join_date, plan_id, trainer_id, status)
                VALUES (%s, %s, %s, %s, %s, %s, 'Active')
            """
            # Replace empty strings with None for foreign keys
            p_id = int(plan_id) if plan_id else None
            t_id = int(trainer_id) if trainer_id else None
            
            cursor.execute(query, (name, email, phone, join_date, p_id, t_id))
            conn.commit()
            member_id = cursor.lastrowid
            success = True
        except mysql.connector.Error as err:
            print(f"Error adding member: {err}")
            conn.rollback()
            raise err
        finally:
            cursor.close()
            conn.close()
        return success, member_id

    def update_member(self, member_id, name, email, phone, plan_id, trainer_id, status):
        """Updates an existing member's information."""
        conn = self.get_connection()
        cursor = conn.cursor()
        success = False
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                UPDATE members 
                SET name = %s, email = %s, phone = %s, plan_id = %s, trainer_id = %s, status = %s
                WHERE member_id = %s
            """
            p_id = int(plan_id) if plan_id else None
            t_id = int(trainer_id) if trainer_id else None
            
            cursor.execute(query, (name, email, phone, p_id, t_id, status, member_id))
            conn.commit()
            success = True
        except mysql.connector.Error as err:
            print(f"Error updating member: {err}")
            conn.rollback()
            raise err
        finally:
            cursor.close()
            conn.close()
        return success

    def delete_member(self, member_id):
        """Deletes a member from the database."""
        conn = self.get_connection()
        cursor = conn.cursor()
        success = False
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            cursor.execute("DELETE FROM members WHERE member_id = %s", (member_id,))
            conn.commit()
            success = True
        except mysql.connector.Error as err:
            print(f"Error deleting member: {err}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()
        return success

    # --- Plan & Trainer Operations ---

    def get_plans(self):
        """Fetches all membership plans."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        plans = []
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            cursor.execute("SELECT * FROM plans")
            plans = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching plans: {err}")
        finally:
            cursor.close()
            conn.close()
        return plans

    def add_plan(self, plan_name, duration_months, price, description):
        """Creates a new gym subscription plan."""
        conn = self.get_connection()
        cursor = conn.cursor()
        success = False
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                INSERT INTO plans (plan_name, duration_months, price, description)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (plan_name, duration_months, price, description))
            conn.commit()
            success = True
        except mysql.connector.Error as err:
            print(f"Error adding plan: {err}")
            conn.rollback()
            raise err
        finally:
            cursor.close()
            conn.close()
        return success

    def get_trainers(self):
        """Fetches all trainers."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        trainers = []
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            cursor.execute("SELECT * FROM trainers")
            trainers = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching trainers: {err}")
        finally:
            cursor.close()
            conn.close()
        return trainers

    def add_trainer(self, name, email, phone, specialty):
        """Hires a new personal trainer."""
        conn = self.get_connection()
        cursor = conn.cursor()
        success = False
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                INSERT INTO trainers (name, email, phone, specialty)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (name, email, phone, specialty))
            conn.commit()
            success = True
        except mysql.connector.Error as err:
            print(f"Error hiring trainer: {err}")
            conn.rollback()
            raise err
        finally:
            cursor.close()
            conn.close()
        return success

    # --- Attendance Check-in Operations ---

    def get_member_by_id(self, member_id):
        """Fetches single member details for QR check-in display."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        member = None
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                SELECT m.*, p.plan_name, p.price, t.name as trainer_name 
                FROM members m
                LEFT JOIN plans p ON m.plan_id = p.plan_id
                LEFT JOIN trainers t ON m.trainer_id = t.trainer_id
                WHERE m.member_id = %s
            """
            cursor.execute(query, (member_id,))
            member = cursor.fetchone()
        except mysql.connector.Error as err:
            print(f"Error fetching member details: {err}")
        finally:
            cursor.close()
            conn.close()
        return member

    def check_in_member(self, member_id):
        """Logs a member check-in in the database. Returns (success_bool, message_string, member_dict)."""
        member = self.get_member_by_id(member_id)
        if not member:
            return False, "❌ Member not found! Please check the QR code or register the member.", None

        if member["status"] != "Active":
            return False, f"⚠️ Check-in Denied! member '{member['name']}' has an Inactive membership.", member

        # Insert check-in log
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            
            # Double check-in throttle: let's see if checked in within the last 5 minutes to prevent duplicates
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM attendance 
                WHERE member_id = %s AND check_in_time >= DATE_SUB(NOW(), INTERVAL 5 MINUTE)
            """, (member_id,))
            if cursor.fetchone()[0] > 0:
                return True, f"ℹ️ Already checked in! '{member['name']}' checked in less than 5 minutes ago.", member

            # Log check-in
            cursor.execute("INSERT INTO attendance (member_id) VALUES (%s)", (member_id,))
            conn.commit()
            return True, f"✅ Check-in Success! Welcome, {member['name']}.", member
        except mysql.connector.Error as err:
            print(f"Error logging check-in: {err}")
            conn.rollback()
            return False, "❌ Database error during check-in.", member
        finally:
            cursor.close()
            conn.close()

    def get_recent_attendance(self, limit=10):
        """Fetches the most recent check-in logs."""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        logs = []
        try:
            cursor.execute(f"USE {config.DB_NAME}")
            query = """
                SELECT a.attendance_id, a.check_in_time, m.name as member_name, m.member_id, p.plan_name
                FROM attendance a
                JOIN members m ON a.member_id = m.member_id
                LEFT JOIN plans p ON m.plan_id = p.plan_id
                ORDER BY a.check_in_time DESC
                LIMIT %s
            """
            cursor.execute(query, (limit,))
            logs = cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"Error fetching recent attendance logs: {err}")
        finally:
            cursor.close()
            conn.close()
        return logs
