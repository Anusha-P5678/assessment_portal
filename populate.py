from pymongo import MongoClient
from datetime import datetime, timedelta

client = MongoClient("mongodb://localhost:27017/")
db = client.assessment_db   

db.users.delete_many({})

db.users.insert_one({
    "email": "user@demo.com",
    "password": "user123",
    "name": "user"
})

print("User inserted")

db.subjects.delete_many({})

subjects = db.subjects.insert_many([
    {"name": "Mathematics"},
    {"name": "Science"},
    {"name": "English"}
])

math_id = str(subjects.inserted_ids[0])
science_id = str(subjects.inserted_ids[1])

print("Subjects inserted")

db.exams.delete_many({}) 

exam = db.exams.insert_one({
    "name": "Math Midterm",
    "subject_id": math_id,
    "time": 30,  # minutes
    "total_questions": 25,
    "start_date": datetime.now() - timedelta(days=1),
    "end_date": datetime.now() + timedelta(days=7)
})

exam_id = str(exam.inserted_id)
print("Exam inserted")

db.questions.delete_many({"exam_id": exam_id})  

questions = []
for i in range(1, 26):
    questions.append({
        "exam_id": exam_id,
        "question": f"What is {i} + {i}?",
        "options": [str(i), str(i*2), str(i+1), str(i-1)],
        "correct_option": str(i*2)
    })

db.questions.insert_many(questions)
print("Questions inserted")

print("\nDatabase Population Completed")