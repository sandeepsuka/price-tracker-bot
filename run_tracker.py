from scheduler.scheduler import start_scheduler
from database.db_manager import create_tables

if __name__ == "__main__":
    
    create_tables()

    print("Starting Automated Price Tracker...\n")

    start_scheduler()
