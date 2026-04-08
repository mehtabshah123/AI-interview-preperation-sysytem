import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv
import json

load_dotenv()

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASS = os.getenv('DB_PASS', 'postgres')
DB_NAME = os.getenv('DB_NAME', 'ai_interview_db')

def setup_database():
    print("Attempting to connect to default postgres database to create target DB if not exists...")
    try:
        conn = psycopg2.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database='postgres')
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        with conn.cursor() as cur:
            cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{DB_NAME}'")
            exists = cur.fetchone()
            if not exists:
                cur.execute(f'CREATE DATABASE "{DB_NAME}"')
                print(f"Database {DB_NAME} created successfully.")
            else:
                print(f"Database {DB_NAME} already exists.")
        conn.close()
    except Exception as e:
        print(f"Warning: Could not connect to default postgres db to create it. It might already exist or postgres is not running. Error: {e}")

def seed_data():
    setup_database()
    
    print(f"Connecting to {DB_NAME} to initialize tables and data...")
    try:
        conn = psycopg2.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
        with conn.cursor() as cur:
            # Execute schema string
            with open('database.sql', 'r') as f:
                cur.execute(f.read())
            
            # Fetch IDs for roles and levels
            cur.execute("SELECT id, role_name FROM roles")
            roles = {row[1]: row[0] for row in cur.fetchall()}
            
            cur.execute("SELECT id, level_name FROM levels")
            levels = {row[1]: row[0] for row in cur.fetchall()}
            
            # Sample questions
            questions = [
                # SE - Beginner
                (roles['Software Engineer'], levels['Beginner'], 'Technical', "What is the difference between a list and a tuple in Python?", None, None),
                (roles['Software Engineer'], levels['Beginner'], 'HR', "Tell me about yourself and why you're interested in this role.", None, None),
                
                # SE - Intermediate
                (roles['Software Engineer'], levels['Intermediate'], 'Technical', "Explain how asynchronous programming works in JavaScript or Python.", None, None),
                (roles['Software Engineer'], levels['Intermediate'], 'HR', "Describe a time when you had to learn a new technology quickly.", None, None),
                
                # Data Analyst - Beginner
                (roles['Data Analyst'], levels['Beginner'], 'Technical', "What are the common differences between SQL and NoSQL databases?", None, None),
                (roles['Data Analyst'], levels['Beginner'], 'HR', "Why are you interested in data analysis?", None, None),
                
                # Data Analyst - Intermediate
                (roles['Data Analyst'], levels['Intermediate'], 'Technical', "Explain what a p-value is in the context of hypothesis testing.", None, None),
                (roles['Data Analyst'], levels['Intermediate'], 'HR', "Tell me about a time you found an unexpected insight in data.", None, None),
                
                # CODING ROUND QUESTIONS (Technical)
                (roles['Software Engineer'], levels['Beginner'], 'Coding', "Write a Python function `is_palindrome(s)` that checks if a given string is a palindrome. Return True or False.", None, None),
                (roles['Software Engineer'], levels['Intermediate'], 'Coding', "Write a Python function `nth_fibonacci(n)` that returns the nth Fibonacci number optimally.", None, None),
                (roles['Software Engineer'], levels['Beginner'], 'Coding', "Write a Python function `fizzbuzz(n)` that returns a list of FizzBuzz results from 1 to n.", None, None),
                (roles['Data Analyst'], levels['Beginner'], 'Coding', "Write a SQL query to find the second highest salary from an Employee table.", None, None),
                (roles['Data Analyst'], levels['Intermediate'], 'Coding', "Write a Python pandas script to group a dataframe by category and calculate the mean of sales.", None, None)
            ]
            
            # --- 20+ APTITUDE QUESTIONS (Logic, English, Coding-MCQ) ---
            aptitude_q = [
                # Math / Logic
                ("If a train travels 60 miles per hour, how far will it travel in 45 minutes?", ["30 miles", "45 miles", "50 miles", "60 miles"], "45 miles"),
                ("A project takes 10 days for 5 workers. How many days would it take for 8 workers?", ["4.5 days", "6.25 days", "7.5 days", "8 days"], "6.25 days"),
                ("What is 15% of 200 plus 25% of 100?", ["40", "45", "50", "55"], "55"),
                ("If the probability of rain is 30% on Saturday and 40% on Sunday, what is the probability it rains on both days?", ["12%", "35%", "70%", "88%"], "12%"),
                ("Complete the series: 2, 6, 12, 20, ?", ["30", "32", "28", "36"], "30"),
                ("A is the father of B, but B is not the son of A. What is their relationship?", ["Uncle and Nephew", "Father and Daughter", "Grandfather and Grandson", "No relation"], "Father and Daughter"),
                ("If RED is coded as 27, what is the code for BLUE?", ["35", "40", "42", "45"], "40"),
                ("How many degrees are in a right angle?", ["45", "90", "180", "360"], "90"),
                ("Which number should come next in the pattern: 37, 34, 31, 28?", ["25", "26", "27", "24"], "25"),
                ("Look at this series: 36, 34, 30, 28, 24... What number should come next?", ["20", "22", "23", "26"], "22"),
                # English
                ("Choose the synonym for 'Lucid':", ["Confusing", "Clear", "Dark", "Murky"], "Clear"),
                ("Choose the antonym for 'Obsolete':", ["Old", "Current", "Ancient", "Broken"], "Current"),
                ("She _____ to the store yesterday.", ["Go", "Goes", "Went", "Gonned"], "Went"),
                ("Identify the correctly spelled word:", ["Accommodate", "Acommodate", "Accomodate", "Acomodate"], "Accommodate"),
                ("The project was completed ____ schedule.", ["In", "On", "At", "Above"], "On"),
                # Coding / Tech MCQs
                ("What will be the output of `print(2 ** 3)` in Python?", ["5", "6", "8", "9"], "8"),
                ("Which of the following is NOT a core Python data type?", ["List", "Dictionary", "Array", "Tuple"], "Array"),
                ("What does HTML stand for?", ["Hyper Text Markup Language", "Home Tool Markup Language", "Hyperlinks and Text Markup Language", "Hyper Tool Markup Language"], "Hyper Text Markup Language"),
                ("Which status code means 'Not Found'?", ["200", "403", "404", "500"], "404"),
                ("In SQL, what statement is used to extract data from a database?", ["SELECT", "GET", "OPEN", "EXTRACT"], "SELECT")
            ]
            
            for q_text, options, ans in aptitude_q:
                questions.append((roles['Software Engineer'], levels['Beginner'], 'Aptitude', q_text, json.dumps(options), ans))
                # Optionally add to Intermediate as well, or just keep them pooled under Beginner/SE for simplicity.
                
            # Check if questions already exist to prevent duplicates
            cur.execute("SELECT COUNT(*) FROM questions")
            count = cur.fetchone()[0]
            if count == 0:
                cur.executemany("""
                    INSERT INTO questions (role_id, level_id, round_type, question_text, options, correct_answer)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, questions)
                print(f"Inserted {len(questions)} sample questions.")
            else:
                print(f"Questions table already has data ({count} rows).")
                
            conn.commit()
            print("Database setup and seeding complete.")
    except Exception as e:
        print(f"Error seeding database: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

if __name__ == '__main__':
    seed_data()
