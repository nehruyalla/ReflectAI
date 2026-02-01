import sqlite3
import json
from datetime import datetime, timedelta
import os
import logging

logger = logging.getLogger(__name__)

DB_NAME = "journal.db"

def get_db_connection():
    """
    Establishes a connection to the SQLite database.

    Returns:
        sqlite3.Connection: The database connection with Row factory enabled.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    Initializes the database schema.
    
    Creates 'entries' and 'profile' tables if they do not exist.
    Also executes migrations to ensure schema is up-to-date.
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            content TEXT NOT NULL,
            tags TEXT,           -- JSON list
            sentiment REAL,
            reflection TEXT,
            title TEXT,          -- New: Title with emoji
            ai_summary TEXT,     -- New: Goal-oriented summary
            energy_level INTEGER, -- 1-10
            stress_level INTEGER, -- 1-10
            what_helped TEXT,
            entry_quote TEXT
        )
    ''')
    conn.commit()
    conn.close()
    
    # Run migration strictly after ensure table exists
    migrate_db()
    
    # Init Profile Table
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            name TEXT,
            gender TEXT,
            age INTEGER,
            relationship_status TEXT,
            about TEXT
        )
    ''')
    conn.commit()
    conn.close()

def get_profile():
    """
    Retrieves the user profile.

    Returns:
        dict: The profile data or None if not set.
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM profile WHERE id = 1')
    row = c.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def update_profile(name, gender, age, relationship_status, about):
    """
    Updates the user profile, creating it if it doesn't exist.

    Args:
        name (str): User's name.
        gender (str): User's gender.
        age (int): User's age.
        relationship_status (str): User's relationship status.
        about (str): User's bio or goals.

    Returns:
        dict: The updated profile data.
    """
    conn = get_db_connection()
    c = conn.cursor()
    
    # Upsert logic for single row (id=1)
    c.execute('''
        INSERT INTO profile (id, name, gender, age, relationship_status, about)
        VALUES (1, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            name=excluded.name,
            gender=excluded.gender,
            age=excluded.age,
            relationship_status=excluded.relationship_status,
            about=excluded.about
    ''', (name, gender, age, relationship_status, about))
    
    conn.commit()
    conn.close()
    return get_profile()

def migrate_db():
    """
    Checks for new columns and adds them if missing (Schema Migration).
    
    Ensures backward compatibility by adding 'title', 'ai_summary', etc.
    if they were added in later versions.
    """
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute("PRAGMA table_info(entries)")
        columns = [info[1] for info in c.fetchall()]
        
        if 'title' not in columns:
            logger.info("Migrating DB: Adding 'title' column")
            c.execute("ALTER TABLE entries ADD COLUMN title TEXT")
            
        if 'ai_summary' not in columns:
            logger.info("Migrating DB: Adding 'ai_summary' column")
            c.execute("ALTER TABLE entries ADD COLUMN ai_summary TEXT")

        if 'energy_level' not in columns:
            logger.info("Migrating DB: Adding 'energy_level'")
            c.execute("ALTER TABLE entries ADD COLUMN energy_level INTEGER")

        if 'stress_level' not in columns:
            logger.info("Migrating DB: Adding 'stress_level'")
            c.execute("ALTER TABLE entries ADD COLUMN stress_level INTEGER")

        if 'what_helped' not in columns:
            logger.info("Migrating DB: Adding 'what_helped'")
            c.execute("ALTER TABLE entries ADD COLUMN what_helped TEXT")

        if 'entry_quote' not in columns:
            logger.info("Migrating DB: Adding 'entry_quote'")
            c.execute("ALTER TABLE entries ADD COLUMN entry_quote TEXT")
            
        conn.commit()
    except Exception as e:
        logger.error(f"Migration error: {e}")
    finally:
        conn.close()

def add_entry(content, tags, sentiment, reflection, title=None, ai_summary=None, energy_level=None, stress_level=None, what_helped=None, entry_quote=None):
    """
    Adds a new journal entry to the database.

    Args:
        content (str): The journal text.
        tags (list): List of tags found by AI.
        sentiment (float): Sentiment score.
        reflection (str): AI generated reflection.
        title (str, optional): Generated title.
        ai_summary (str, optional): Generated summary.
        energy_level (int, optional): Energy score (1-10).
        stress_level (int, optional): Stress score (1-10).
        what_helped (str, optional): Key helper identified.
        entry_quote (str, optional): Pull quote from text.
    """
    conn = get_db_connection()
    c = conn.cursor()
    # format date as ISO
    date_str = datetime.now().isoformat()
    
    c.execute('''
        INSERT INTO entries (date, content, tags, sentiment, reflection, title, ai_summary, energy_level, stress_level, what_helped, entry_quote)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (date_str, content, json.dumps(tags), sentiment, reflection, title, ai_summary, energy_level, stress_level, what_helped, entry_quote))
    
    conn.commit()
    conn.close()

def get_entries(limit=50):
    """
    Retrieves the most recent journal entries.

    Args:
        limit (int): Maximum number of entries to return.

    Returns:
        list[dict]: List of entries with tags parsed as list.
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM entries ORDER BY date DESC LIMIT ?', (limit,))
    rows = c.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        results.append(dict(row))
        # Parse tags from JSON string back to list for API
        if results[-1]['tags']:
            try:
                results[-1]['tags'] = json.loads(results[-1]['tags'])
            except:
                results[-1]['tags'] = []
    return results

def get_entry(entry_id):
    """
    Fetches a single entry by ID.

    Args:
        entry_id (int): The ID of the entry.

    Returns:
        dict: The entry dict with parsed tags, or None if not found.
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM entries WHERE id = ?', (entry_id,))
    row = c.fetchone()
    conn.close()
    
    if row:
        result = dict(row)
        if result['tags']:
            try:
                result['tags'] = json.loads(result['tags'])
            except:
                result['tags'] = []
        return result
    return None

def get_historical_context(current_tags):
    """
    Finds statistics about specific tags in the user's history.

    Args:
        current_tags (list): Tags to analyze.

    Returns:
        str: A summary string of historical tag performance (count, sentiment).
    """
    if not current_tags:
        return "No tags to analyze history for."
        
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute('SELECT date, tags, sentiment FROM entries')
    rows = c.fetchall()
    conn.close()
    
    tag_stats = {}
    
    for row in rows:
        row_tags = []
        try:
            row_tags = json.loads(row['tags'])
        except:
            continue
            
        for tag in row_tags:
            if tag in current_tags:
                if tag not in tag_stats:
                    tag_stats[tag] = {'count': 0, 'sentiment_sum': 0.0, 'last_seen': row['date']}
                
                tag_stats[tag]['count'] += 1
                tag_stats[tag]['sentiment_sum'] += row['sentiment']
                if row['date'] > tag_stats[tag]['last_seen']:
                    tag_stats[tag]['last_seen'] = row['date']
    
    summary_parts = []
    for tag, stats in tag_stats.items():
        avg_sentiment = stats['sentiment_sum'] / stats['count']
        # Calculate days since
        last_date = datetime.fromisoformat(stats['last_seen'])
        days_ago = (datetime.now() - last_date).days
        
        summary_parts.append(
            f"Tag '{tag}': Avg Sentiment {avg_sentiment:.2f}, last seen {days_ago} days ago."
        )
    
    if not summary_parts:
        return "No historical context found for these tags."
        
    return " | ".join(summary_parts[:3]) # Limit to top 3 to avoid overflow

def get_analytics_sentiment():
    """
    Returns sentiment scores over time for analytics charts.

    Returns:
        list[dict]: List of {date, sentiment} objects.
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT date, sentiment FROM entries ORDER BY date ASC')
    rows = c.fetchall()
    conn.close()
    return [{"date": row['date'], "sentiment": row['sentiment']} for row in rows]

def get_analytics_tags():
    """
    Returns frequency of all tags.

    Returns:
        list[dict]: List of top 20 tags with counts.
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT tags FROM entries')
    rows = c.fetchall()
    conn.close()
    
    tag_counts = {}
    for row in rows:
        try:
            ts = json.loads(row['tags'])
            for t in ts:
                tag_counts[t] = tag_counts.get(t, 0) + 1
        except:
            pass
            
    # sort by count desc
    sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
    return [{"name": k, "value": v} for k, v in sorted_tags[:20]]

def get_streak():
    """
    Calculates the current streak of consecutive days with at least one entry.

    Returns:
        int: The number of consecutive days (streak).
    """
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('SELECT date FROM entries ORDER BY date DESC')
    rows = c.fetchall()
    conn.close()
    
    if not rows:
        return 0
        
    dates = set()
    for r in rows:
        # iso format: 2023-10-27T10:00:00
        d_str = r['date'].split('T')[0]
        dates.add(d_str)
        
    # Convert to datetime objects and sort
    sorted_dates = sorted([datetime.strptime(d, "%Y-%m-%d").date() for d in dates], reverse=True)
    
    if not sorted_dates:
        return 0
        
    today = datetime.now().date()
    streak = 0
    
    current_check = today
    
    # If we haven't journaled today yet, we check if we journaled yesterday to determine if streak is still valid
    if sorted_dates[0] == today:
        pass # We journaled today, streak checks start from today
    elif sorted_dates[0] == (today - timedelta(days=1)):
        # Journaled yesterday, so streak is active but waiting for today
        current_check = sorted_dates[0] 
    else:
        # Last entry was older than yesterday, streak broken
        return 0
        
    for d in sorted_dates:
        if d == current_check:
            streak += 1
            current_check -= timedelta(days=1)
        else:
            break
            
    return streak

def get_recent_entries_summary(limit=3):
    """
    Returns a lightweight summaries of recent entries for the home page.

    Args:
        limit (int): Number of entries to return.

    Returns:
        list[dict]: List of entry summaries (id, date, preview, title, summary).
    """
    conn = get_db_connection()
    c = conn.cursor()
    # Now selecting title and ai_summary as well
    c.execute('SELECT id, date, content, title, ai_summary FROM entries ORDER BY date DESC LIMIT ?', (limit,))
    rows = c.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        # Create a preview snippet
        content = row['content']
        preview = content[:100] + "..." if len(content) > 100 else content
        
        # Fallback if title/summary not prevalent (e.g. old entries)
        title = row['title'] if row['title'] else "Journal Entry"
        summary = row['ai_summary'] if row['ai_summary'] else preview
        
        results.append({
            "id": row['id'],
            "date": row['date'],
            "preview": preview,
            "title": title,
            "summary": summary
        })
    return results

def get_recent_entries_journey(limit=7):
    """
    Returns recent entries with full metadata for the Journey Strip visualization.

    Args:
        limit (int): Number of entries.

    Returns:
        list[dict]: Detailed entry data including wellness metrics (energy, stress).
    """
    conn = get_db_connection()
    c = conn.cursor()
    # Ensure columns exist before querying to avoid error if migration partly failed
    # But for MVP assume they are there from migrate_db
    try:
        c.execute('''
            SELECT id, date, content, sentiment, title, ai_summary, 
                   energy_level, stress_level, what_helped, entry_quote, tags
            FROM entries 
            ORDER BY date DESC 
            LIMIT ?
        ''', (limit,))
        rows = c.fetchall()
    except Exception as e:
        logger.error(f"Error fetching journey entries: {e}")
        conn.close()
        return []

    conn.close()
    
    results = []
    for row in rows:
        tags = []
        if row['tags']:
            try:
                tags = json.loads(row['tags'])
            except:
                tags = []
                
        results.append({
            "id": row['id'],
            "date": row['date'],
            "sentiment": row['sentiment'],
            "title": row['title'],
            "energy_level": row['energy_level'],
            "stress_level": row['stress_level'],
            "what_helped": row['what_helped'],
            "entry_quote": row['entry_quote'],
            "tags": tags
        })
    return results
