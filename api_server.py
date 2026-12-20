#!/usr/bin/env python3
"""
SadaHaq Shaadi Matrimony Replica - REST API & Static Server
Runs on port 3012 (proxied by replica.sadahaq.org Nginx) or standalone.
"""

import os
import sys
import json
import sqlite3
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 3012
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "shaadi.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

class ShaadiRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, format, *args):
        # Keep logs clean
        sys.stderr.write(f"[{self.log_date_time_string()}] {self.address_string()} - {format%args}\n")

    def send_json(self, status, payload):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False).encode('utf-8'))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == '/api/health':
            self.send_json(200, {"status": "healthy", "service": "shaadi_matrimony_replica", "port": PORT})
            return

        elif path == '/api/profiles/search':
            gender = query.get('gender', [None])[0]
            religion = query.get('religion', [None])[0]
            city = query.get('city', [None])[0]
            caste = query.get('caste', [None])[0]
            min_age = query.get('min_age', [None])[0]
            max_age = query.get('max_age', [None])[0]

            sql = "SELECT id, full_name, gender, age, height_cm, religion, caste, city, state, education, occupation, annual_income_lakhs, verified FROM profiles WHERE 1=1"
            params = []

            if gender and gender.lower() != 'all':
                sql += " AND LOWER(gender) = LOWER(?)"
                params.append(gender)
            if religion and religion.lower() != 'all':
                sql += " AND LOWER(religion) = LOWER(?)"
                params.append(religion)
            if city and city.lower() != 'all':
                sql += " AND LOWER(city) = LOWER(?)"
                params.append(city)
            if caste and caste.strip():
                sql += " AND LOWER(caste) LIKE LOWER(?)"
                params.append(f"%{caste.strip()}%")
            if min_age:
                try:
                    sql += " AND age >= ?"
                    params.append(int(min_age))
                except ValueError: pass
            if max_age:
                try:
                    sql += " AND age <= ?"
                    params.append(int(max_age))
                except ValueError: pass

            sql += " ORDER BY id DESC"

            try:
                conn = get_db()
                rows = conn.execute(sql, params).fetchall()
                profiles = [dict(r) for r in rows]
                conn.close()
                self.send_json(200, {"success": True, "count": len(profiles), "profiles": profiles})
            except Exception as e:
                self.send_json(500, {"success": False, "error": str(e)})
            return

        elif path.startswith('/api/profiles/'):
            try:
                prof_id = int(path.split('/')[-1])
                conn = get_db()
                row = conn.execute("SELECT * FROM profiles WHERE id = ?", (prof_id,)).fetchone()
                conn.close()
                if row:
                    self.send_json(200, {"success": True, "profile": dict(row)})
                else:
                    self.send_json(404, {"success": False, "error": "Profile not found"})
            except Exception as e:
                self.send_json(400, {"success": False, "error": "Invalid profile ID"})
            return

        elif path == '/api/interests':
            try:
                conn = get_db()
                rows = conn.execute("""
                    SELECT ci.*, p.full_name as candidate_name 
                    FROM connect_interests ci 
                    LEFT JOIN profiles p ON ci.to_profile_id = p.id 
                    ORDER BY ci.id DESC
                """).fetchall()
                interests = [dict(r) for r in rows]
                conn.close()
                self.send_json(200, {"success": True, "interests": interests})
            except Exception as e:
                self.send_json(500, {"success": False, "error": str(e)})
            return

        # Default static file handler
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length)
        data = {}
        if body:
            try:
                data = json.loads(body.decode('utf-8'))
            except Exception:
                self.send_json(400, {"success": False, "error": "Invalid JSON body"})
                return

        if path == '/api/auth/register':
            name = data.get('full_name', '').strip()
            gender = data.get('gender', '').strip()
            age = int(data.get('age', 25))
            religion = data.get('religion', 'Hindu').strip()
            caste = data.get('caste', '').strip()
            city = data.get('city', 'Rohtak').strip()
            state = data.get('state', 'Haryana').strip()
            education = data.get('education', '').strip()
            occupation = data.get('occupation', '').strip()
            income = float(data.get('annual_income_lakhs', 0))
            mobile = data.get('mobile_number', '').strip()
            bio = data.get('bio', '').strip()

            if not name or not mobile:
                self.send_json(400, {"success": False, "message": "Full name and mobile number are mandatory"})
                return

            try:
                conn = get_db()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO profiles (
                        full_name, gender, age, religion, caste, city, state,
                        education, occupation, annual_income_lakhs, mobile_number, bio
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (name, gender, age, religion, caste, city, state, education, occupation, income, mobile, bio))
                conn.commit()
                new_id = cursor.lastrowid
                conn.close()
                self.send_json(201, {"success": True, "profile_id": new_id, "message": "Profile registered successfully"})
            except Exception as e:
                self.send_json(500, {"success": False, "message": str(e)})
            return

        elif path == '/api/interests/send':
            to_id = data.get('to_profile_id')
            sender = data.get('sender_name', 'Verified Citizen')
            msg = data.get('message', 'Interested in matrimonial connection.')

            if not to_id:
                self.send_json(400, {"success": False, "message": "to_profile_id is required"})
                return

            try:
                conn = get_db()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO connect_interests (to_profile_id, sender_name, message)
                    VALUES (?, ?, ?)
                """, (to_id, sender, msg))
                conn.commit()
                interest_id = cursor.lastrowid
                conn.close()
                self.send_json(201, {"success": True, "interest_id": interest_id, "message": "Interest sent successfully"})
            except Exception as e:
                self.send_json(500, {"success": False, "message": str(e)})
            return

        self.send_json(404, {"error": "Endpoint not found"})

def run():
    server = HTTPServer(('0.0.0.0', PORT), ShaadiRequestHandler)
    print(f"================================================================")
    print(f"SadaHaq Shaadi Matrimony Replica Server Started")
    print(f"Listening on: http://0.0.0.0:{PORT}")
    print(f"Database:     {DB_PATH}")
    print(f"================================================================")
    server.serve_forever()

if __name__ == '__main__':
    run()
