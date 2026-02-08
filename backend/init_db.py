import sqlite3
from datetime import datetime

def init_database():
    """
    Creates the SQLite database with 3 tables:
    1. users - Teacher accounts
    2. lessons - Saved lesson plans
    3. templates - Lesson templates
    """
    
    # Connect to database (creates file if it doesn't exist)
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    
    print("Creating database tables...")
    
    # ============================================
    # TABLE 1: USERS
    # ============================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            display_name TEXT NOT NULL,
            grade_level TEXT,
            subject TEXT,
            years_experience INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✓ Users table created")
    
    # ============================================
    # TABLE 2: LESSONS
    # ============================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            grade_level TEXT NOT NULL,
            subject TEXT NOT NULL,
            standard_code TEXT NOT NULL,
            learning_objective TEXT NOT NULL,
            duration INTEGER NOT NULL,
            lesson_content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    print("✓ Lessons table created")
    
    # ============================================
    # TABLE 3: TEMPLATES
    # ============================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT NOT NULL,
            prompt_addition TEXT NOT NULL,
            use_cases TEXT
        )
    ''')
    print("✓ Templates table created")
    
    # ============================================
    # INSERT DEMO USERS
    # ============================================
    demo_users = [
        ('teacher1', 'password1', 'Sarah Johnson', '4', 'Math', 4),
        ('teacher2', 'password2', 'Michael Chen', '6', 'English/ELA', 3),
        ('teacher3', 'password3', 'Dr. Emily Rodriguez', '9', 'Science', 6)
    ]
    
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO users (username, password, display_name, grade_level, subject, years_experience)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', demo_users)
        print(f"✓ Inserted {len(demo_users)} demo users")
    else:
        print("⚠ Users already exist, skipping insert")
    
    # ============================================
    # INSERT 5 TEMPLATES
    # ============================================
    templates = [
        (
            'Introducing New Concept',
            'First-time introduction of a new topic or skill',
            'TEMPLATE FOCUS: This is the FIRST TIME students encounter this concept. Emphasize:\n- Strong hook to build curiosity\n- Multiple representations (visual, concrete, abstract)\n- Frequent checks for understanding\n- Scaffold from simple to complex',
            'New vocabulary, new math operations, new scientific principles'
        ),
        (
            'Practice & Review',
            'Reinforcing previously taught content',
            'TEMPLATE FOCUS: Students have ALREADY learned this. Emphasize:\n- Quick review of key points\n- Varied practice problems (easy → challenging)\n- Peer collaboration opportunities\n- Error analysis and correction',
            'Test prep, skill maintenance, spiral review'
        ),
        (
            'Inquiry Investigation',
            'Student-driven exploration and discovery',
            'TEMPLATE FOCUS: Students DISCOVER the concept through investigation. Emphasize:\n- Open-ended driving question\n- Hands-on exploration with data collection\n- Student-generated hypotheses\n- Class discussion to synthesize findings',
            'Science experiments, math explorations, primary source analysis'
        ),
        (
            'Close Reading (ELA)',
            'Deep analysis of complex text',
            'TEMPLATE FOCUS: Multiple readings of ONE text with increasing depth. Emphasize:\n- First read: General understanding\n- Second read: Author\'s craft and structure\n- Third read: Critical analysis\n- Text-dependent questions throughout',
            'Literature analysis, informational text study, poetry'
        ),
        (
            'Lab Experiment (Science)',
            'Hands-on scientific investigation with safety protocols',
            'TEMPLATE FOCUS: Structured scientific method. Emphasize:\n- Clear safety procedures\n- Hypothesis formation\n- Step-by-step procedure\n- Data collection tables\n- Analysis questions connecting to standards',
            'Chemistry labs, physics experiments, biology dissections'
        )
    ]
    
    cursor.execute("SELECT COUNT(*) FROM templates")
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO templates (name, description, prompt_addition, use_cases)
            VALUES (?, ?, ?, ?)
        ''', templates)
        print(f"✓ Inserted {len(templates)} templates")
    else:
        print("⚠ Templates already exist, skipping insert")
    
    # Save changes and close
    conn.commit()
    conn.close()
    
    print("\n✅ Database initialization complete!")
    print("📁 Database file: database.db")
    print("\n👥 Demo accounts created:")
    print("   • teacher1 / password1 (Sarah Johnson - Grade 4 Math)")
    print("   • teacher2 / password2 (Michael Chen - Grade 6 ELA)")
    print("   • teacher3 / password3 (Dr. Emily Rodriguez - Grade 9 Science)")

if __name__ == "__main__":
    init_database()