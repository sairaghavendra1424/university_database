import sqlite3
import random
import datetime

# ----------------- Configuration -----------------
DB_NAME = "university.db"
NUM_STUDENTS = 1200
NUM_INSTRUCTORS = 80
NUM_COURSES = 150
random.seed(42)

# ----------------- Sample data pools -----------------
first_names = ["Alex","Jordan","Taylor","Morgan","Casey","Riley","Jamie","Avery","Cameron","Drew",
               "Sam","Chris","Pat","Skyler","Quinn","Lee","Robin","Elliot","Hayden","Rowan"]
last_names = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez",
              "Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin"]

majors = ["Computer Science","Mathematics","Biology","Psychology","Economics",
          "History","Physics","Chemistry","English","Sociology"]

departments = {
    "Computer Science": "Engineering & CS",
    "Mathematics": "Mathematics",
    "Biology": "Life Sciences",
    "Psychology": "Social Sciences",
    "Economics": "Business & Econ",
    "History": "Humanities",
    "Physics": "Physical Sciences",
    "Chemistry": "Physical Sciences",
    "English": "Humanities",
    "Sociology": "Social Sciences"
}

genders = ["Female","Male","Non-binary","Prefer not to say"]

# ----------------- Helper functions -----------------
def rnd_name():
    return f"{random.choice(first_names)} {random.choice(last_names)}"

def rnd_dob(min_age=17, max_age=40):
    age = random.randint(min_age, max_age)
    year = 2025 - age
    day_of_year = random.randint(1, 365)
    dob = datetime.date(year, 1, 1) + datetime.timedelta(days=day_of_year)
    return dob.isoformat()

# ----------------- Generate data -----------------
def generate_students(n):
    students = []
    for sid in range(1, n+1):
        name = rnd_name()
        gender = random.choice(genders)  # Nominal
        dob = rnd_dob()                  # Interval
        major = random.choice(majors)    # Nominal
        credits = random.randint(0,130)  # Ratio
        # Ordinal: Year level
        if credits < 30: year_level = "Freshman"
        elif credits < 60: year_level = "Sophomore"
        elif credits < 90: year_level = "Junior"
        else: year_level = "Senior"
        gpa = round(random.uniform(0,4),2)  # Ratio
        entry_score = round(random.uniform(200,800),1)  # Interval
        email = f"{name.lower().replace(' ','_')}.{sid}@example.edu"
        students.append((sid, name, gender, dob, major, year_level, credits, gpa, entry_score, email))
    return students

def generate_instructors(n):
    instructors = []
    for iid in range(1, n+1):
        name = rnd_name()
        dept = random.choice(list(set(departments.values())))
        title = random.choice(["Professor","Associate Professor","Assistant Professor","Lecturer"])
        email = f"{name.lower().replace(' ','_')}.{iid}@example.edu"
        instructors.append((iid, name, dept, title, email))
    return instructors

def generate_courses(n, instructors):
    courses = []
    for cid in range(1, n+1):
        major = random.choice(majors)
        dept = departments[major]
        code = f"{major[:4].upper()}{100 + cid%400}"
        credits = random.choice([3,4])
        instr = random.choice(instructors)[0]  # Foreign key
        level = random.choice(["Undergraduate","Graduate"])
        courses.append((cid, code, major, dept, credits, instr, level))
    return courses

def generate_enrollments(students, courses, terms=("2023-Fall","2024-Spring","2024-Fall","2025-Spring")):
    enrollments = []
    seen = set()
    for s in students:
        sid = s[0]
        num_courses = random.randint(3,6)
        chosen = random.sample(courses, num_courses)
        for c in chosen:
            cid = c[0]
            term = random.choice(terms)
            key = (sid, cid, term)
            if key in seen: continue
            seen.add(key)
            grade = round(random.uniform(0,4),2)  # Ratio
            enrollments.append((sid, cid, term, grade))
    return enrollments

# ----------------- Generate -----------------
students = generate_students(NUM_STUDENTS)
instructors = generate_instructors(NUM_INSTRUCTORS)
courses = generate_courses(NUM_COURSES, instructors)
enrollments = generate_enrollments(students, courses)

# ----------------- Create SQLite DB -----------------
conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()
cur.executescript("""
PRAGMA foreign_keys = ON;

CREATE TABLE Students(
    student_id INTEGER PRIMARY KEY,
    name TEXT,
    gender TEXT,
    date_of_birth TEXT,
    major TEXT,
    year_level TEXT,
    credits_earned INTEGER,
    gpa REAL,
    entry_score REAL,
    email TEXT UNIQUE
);

CREATE TABLE Instructors(
    instructor_id INTEGER PRIMARY KEY,
    name TEXT,
    department TEXT,
    title TEXT,
    email TEXT UNIQUE
);

CREATE TABLE Courses(
    course_id INTEGER PRIMARY KEY,
    code TEXT UNIQUE,
    major TEXT,
    department TEXT,
    credits INTEGER,
    instructor_id INTEGER,
    level TEXT,
    FOREIGN KEY(instructor_id) REFERENCES Instructors(instructor_id)
);

CREATE TABLE Enrollments(
    student_id INTEGER,
    course_id INTEGER,
    term TEXT,
    grade REAL,
    PRIMARY KEY(student_id, course_id, term),
    FOREIGN KEY(student_id) REFERENCES Students(student_id),
    FOREIGN KEY(course_id) REFERENCES Courses(course_id)
);
""")

# Insert data
cur.executemany("INSERT INTO Students VALUES (?,?,?,?,?,?,?,?,?,?)", students)
cur.executemany("INSERT INTO Instructors VALUES (?,?,?,?,?)", instructors)
cur.executemany("INSERT INTO Courses VALUES (?,?,?,?,?,?,?)", courses)
cur.executemany("INSERT INTO Enrollments VALUES (?,?,?,?)", enrollments)

conn.commit()
conn.close()

print(f"Database '{DB_NAME}' created with {len(students)} students, {len(courses)} courses, {len(instructors)} instructors, and {len(enrollments)} enrollments.")
