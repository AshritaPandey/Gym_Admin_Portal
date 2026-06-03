# Diagnostic/Test Script for Gym Portal Database Connection
# Run this to verify Python can communicate with your local MySQL instance.

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure console encoding for Windows stdout
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

try:
    import mysql.connector
    print("[SUCCESS] 'mysql-connector-python' is installed.")
except ImportError:
    print("[ERROR] 'mysql-connector-python' is NOT installed. Run 'pip install mysql-connector-python'")
    sys.exit(1)

try:
    import config
    print(f"Loaded config: Host={config.DB_HOST}, User={config.DB_USER}, Port={config.DB_PORT}")
except ImportError:
    print("[ERROR] config.py not found.")
    sys.exit(1)

print("\nAttempting connection to MySQL server...")
try:
    # 1. Test raw connection to MySQL server
    conn = mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD
    )
    print("[SUCCESS] Connected to MySQL server successfully!")
    cursor = conn.cursor()
    
    # Check MySQL version
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()[0]
    print(f"MySQL Server Version: {version}")
    
    # 2. Test DatabaseManager
    print("\nInitializing DatabaseManager and checking tables...")
    from db_manager import DatabaseManager
    db = DatabaseManager()
    
    # Fetch and print summary statistics
    stats = db.get_summary_stats()
    print("\nDatabase initialized and verified successfully!")
    print(f"--- Quick Stats ---")
    print(f"Total Registered Members: {stats['total_members']}")
    print(f"Active Members:           {stats['active_members']}")
    print(f"Today's Gym Check-ins:   {stats['today_checkins']}")
    print(f"Hired Coaches/Trainers:   {stats['total_trainers']}")
    print(f"Gym Subscription Plans:   {stats['total_plans']}")
    print(f"-------------------")
    
    cursor.close()
    conn.close()
    print("\nEverything is fully operational and configured correctly!")
    
except mysql.connector.Error as err:
    print(f"\n[ERROR] Database Connection Error: {err}")
    print("\nTroubleshooting tips:")
    print("1. Is your MySQL server actually running? Check XAMPP, WampServer, or Services.msc.")
    print("2. Are the host, port, username, and password correct in config.py?")
    print("3. Does your MySQL root user have access permissions from localhost?")
except Exception as e:
    print(f"\n[ERROR] Unexpected error: {e}")
