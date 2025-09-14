

import mysql.connector
from mysql.connector import Error
from flask import Flask, render_template, request, redirect, jsonify
import string
import random


db_config = {
    'host': 'localhost',
    'database': 'recent_link',
    'user': 'root',
    'password': 'Sameer@123' 
}


def get_db_connection():
    
    try:
        connection = mysql.connector.connect(**db_config)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

app = Flask(__name__)


def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))



@app.route('/')
def index():
    return render_template('index.html')

@app.route('/shorten', methods=['POST'])
def shorten():
    long_url = request.json.get('url')
    if not long_url:
        return jsonify({'error': 'URL is required'}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({'error': 'Database connection failed'}), 500

    cursor = conn.cursor()
    
    try:
        while True:
            short_code = generate_short_code()
            
            cursor.execute("SELECT short_code FROM urls WHERE short_code = %s", (short_code,))
            if cursor.fetchone() is None:
                break
        
        cursor.execute("INSERT INTO urls (short_code, long_url) VALUES (%s, %s)", (short_code, long_url))
        conn.commit()

        short_url = request.host_url + short_code
        return jsonify({'short_url': short_url})
    
    except Error as e:
        print(f"Database error: {e}")
        return jsonify({'error': 'An internal error occurred'}), 500
        
    finally:
        
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

@app.route('/<short_code>')
def redirect_to_url(short_code):
    conn = get_db_connection()
    if conn is None:
        return "Database connection failed", 500

    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT long_url FROM urls WHERE short_code = %s", (short_code,))
        result = cursor.fetchone()
        
        if result:
            return redirect(result[0])
        else:
            return "URL not found", 404
            
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

@app.route('/history')
def history():
    conn = get_db_connection()
    if conn is None:
        return "Database connection failed", 500

    cursor = conn.cursor(dictionary=True) 

    try:
        cursor.execute("SELECT long_url, short_code FROM urls ORDER BY created_at DESC LIMIT 10")
        recent_links = cursor.fetchall()
        
        for link in recent_links:
            link['short_url'] = request.host_url + link['short_code']

        return render_template('history.html', links=recent_links)

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

if __name__ == '__main__':
    app.run(debug=True)