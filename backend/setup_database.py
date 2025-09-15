#!/usr/bin/env python3
"""
Database Setup Script for Carbon-Aware Scheduler
Run this script to manually create PostgreSQL tables if the automatic setup fails.
"""

import psycopg

def setup_database():
    """Create database tables and insert initial data"""
    
    # PostgreSQL connection parameters
    DB_CONFIG = {
        'host': 'localhost',
        'port': 5432,
        'dbname': 'carbon_scheduler',
        'user': 'postgres',
        'password': 'Activ@2025'
    }
    
    try:
        # Connect to PostgreSQL
        print("🔌 Connecting to PostgreSQL...")
        conn = psycopg.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Read and execute the SQL script
        print("📋 Reading SQL initialization script...")
        with open('init_postgres.sql', 'r') as file:
            sql_script = file.read()
        
        print("🏗️  Creating database tables...")
        cursor.execute(sql_script)
        conn.commit()
        
        # Verify tables were created
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        
        tables = cursor.fetchall()
        print("\n✅ Database setup completed successfully!")
        print("📊 Created tables:")
        for table in tables:
            print(f"   - {table[0]}")
        
        # Show some data
        cursor.execute("SELECT COUNT(*) FROM cloud_regions;")
        region_count = cursor.fetchone()[0]
        print(f"\n🌍 Initialized {region_count} cloud regions")
        
        cursor.close()
        conn.close()
        
        print("\n🎉 PostgreSQL database is ready for the Carbon-Aware Scheduler!")
        return True
        
    except psycopg.OperationalError as e:
        print(f"❌ Connection failed: {e}")
        print("\n💡 Make sure:")
        print("   1. PostgreSQL server is running")
        print("   2. Database 'carbon-scheduler' exists")
        print("   3. Username and password are correct")
        print("   4. PostgreSQL is accepting connections on localhost:5432")
        return False
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

if __name__ == '__main__':
    print("🌱 Carbon-Aware Scheduler - Database Setup")
    print("=" * 50)
    
    success = setup_database()
    
    if success:
        print("\n🚀 Next steps:")
        print("   1. Start the backend: python simple_app.py")
        print("   2. Open the dashboard: http://localhost:3000")
        print("   3. Schedule some jobs to see the statistics!")
    else:
        print("\n🔧 Troubleshooting needed. Please check your PostgreSQL setup.")
