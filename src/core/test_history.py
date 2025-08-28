"""
Test History Database
Stores test results, logs, and metadata
"""

import sqlite3
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

class TestHistory:
    """Manages test history database"""
    
    def __init__(self, db_path: str = "test_history.db"):
        self.db_path = db_path
        self.init_database()
        
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tests table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tests (
                id TEXT PRIMARY KEY,
                description TEXT NOT NULL,
                status TEXT NOT NULL,
                start_time TIMESTAMP NOT NULL,
                end_time TIMESTAMP,
                duration_seconds REAL,
                video_filename TEXT,
                logs TEXT,
                screenshots TEXT,
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def create_test(self, description: str) -> str:
        """Create a new test record and return test ID"""
        test_id = str(uuid.uuid4())[:8]  # Short UUID
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tests (id, description, status, start_time)
            VALUES (?, ?, ?, ?)
        ''', (test_id, description, 'running', datetime.now()))
        
        conn.commit()
        conn.close()
        
        return test_id
        
    def update_test(self, test_id: str, **kwargs):
        """Update test record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build update query dynamically
        fields = []
        values = []
        
        for field, value in kwargs.items():
            if field in ['status', 'end_time', 'duration_seconds', 'video_filename', 
                        'logs', 'screenshots', 'error_message']:
                fields.append(f"{field} = ?")
                if field in ['logs', 'screenshots'] and isinstance(value, list):
                    values.append(json.dumps(value))
                else:
                    values.append(value)
                    
        if fields:
            query = f"UPDATE tests SET {', '.join(fields)} WHERE id = ?"
            values.append(test_id)
            cursor.execute(query, values)
            
        conn.commit()
        conn.close()
        
    def get_test(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Get test by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM tests WHERE id = ?', (test_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if not row:
            return None
            
        # Convert to dict
        columns = [desc[0] for desc in cursor.description]
        test = dict(zip(columns, row))
        
        # Parse JSON fields
        if test['logs']:
            try:
                test['logs'] = json.loads(test['logs'])
            except:
                test['logs'] = []
                
        if test['screenshots']:
            try:
                test['screenshots'] = json.loads(test['screenshots'])
            except:
                test['screenshots'] = []
                
        return test
        
    def get_all_tests(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get all tests (newest first)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM tests 
            ORDER BY start_time DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        conn.close()
        
        tests = []
        for row in rows:
            test = dict(zip(columns, row))
            
            # Parse JSON fields
            if test['logs']:
                try:
                    test['logs'] = json.loads(test['logs'])
                except:
                    test['logs'] = []
                    
            if test['screenshots']:
                try:
                    test['screenshots'] = json.loads(test['screenshots'])
                except:
                    test['screenshots'] = []
                    
            tests.append(test)
            
        return tests
        
    def delete_test(self, test_id: str):
        """Delete a test record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM tests WHERE id = ?', (test_id,))
        
        conn.commit()
        conn.close()
        
    def get_stats(self) -> Dict[str, Any]:
        """Get test statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total tests
        cursor.execute('SELECT COUNT(*) FROM tests')
        total_tests = cursor.fetchone()[0]
        
        # Tests by status
        cursor.execute('''
            SELECT status, COUNT(*) 
            FROM tests 
            GROUP BY status
        ''')
        status_counts = dict(cursor.fetchall())
        
        # Average duration
        cursor.execute('''
            SELECT AVG(duration_seconds) 
            FROM tests 
            WHERE duration_seconds IS NOT NULL
        ''')
        avg_duration = cursor.fetchone()[0] or 0
        
        # Recent tests (last 7 days)
        cursor.execute('''
            SELECT COUNT(*) 
            FROM tests 
            WHERE start_time >= datetime('now', '-7 days')
        ''')
        recent_tests = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_tests': total_tests,
            'status_counts': status_counts,
            'avg_duration_seconds': round(avg_duration, 2),
            'recent_tests': recent_tests
        }
