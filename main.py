from peewee import *
import os

DB_NAME = 'school_peewee.db'
db = SqliteDatabase(DB_NAME)

class BaseModel(Model):
    class Meta:
        database = db

class Student(BaseModel):
    name = CharField()
    surname = CharField()
    age = IntegerField(null=True)
    city = CharField(null=True)

    def __str__(self):
        return f"{self.name} {self.surname} ({self.age}, {self.city})"

class Course(BaseModel):
    name = CharField()
    time_start = CharField()
    time_end = CharField()

    def __str__(self):
        return f"{self.name} ({self.time_start} - {self.time_end})"

class StudentCourse(BaseModel):
    student = ForeignKeyField(Student, backref='courses')
    course = ForeignKeyField(Course, backref='students')

    class Meta:
        primary_key = CompositeKey('student', 'course')

class SchoolDatabasePeewee:
    def __init__(self, db_path=DB_NAME):
        self.db = SqliteDatabase(db_path)

    def connect_and_create_tables(self):
        self.db.connect()
        self.db.create_tables([Student, Course, StudentCourse], safe=True)

    def populate_data(self):
        if Student.select().count() == 0:
            courses = [
                {'name': 'python', 'time_start': '21.07.21', 'time_end': '21.08.21'},
                {'name': 'java', 'time_start': '13.07.21', 'time_end': '16.08.21'}
            ]
            for c in courses:
                Course.create(**c)

        if Student.select().count() == 0:
            students = [
                {'name': 'Max', 'surname': 'Brooks', 'age': 24, 'city': 'Spb'},
                {'name': 'John', 'surname': 'Stones', 'age': 15, 'city': 'Spb'},
                {'name': 'Andy', 'surname': 'Wings', 'age': 45, 'city': 'Manchester'},
                {'name': 'Kate', 'surname': 'Brooks', 'age': 34, 'city': 'Spb'}
            ]
            for s in students:
                Student.create(**s)

        if StudentCourse.select().count() == 0:
            python_course = Course.get(Course.name == 'python')
            java_course = Course.get(Course.name == 'java')

            students = [
                (Student.get(Student.name == 'Max', Student.surname == 'Brooks'), python_course),
                (Student.get(Student.name == 'John', Student.surname == 'Stones'), python_course),
                (Student.get(Student.name == 'Andy', Student.surname == 'Wings'), python_course),
                (Student.get(Student.name == 'Kate', Student.surname == 'Brooks'), java_course)
            ]

            for student, course in students:
                StudentCourse.create(student=student, course=course)

    def get_students_over_30(self):
        return Student.select().where(Student.age > 30)

    def get_students_by_course(self, course_name):
        return (Student
                .select()
                .join(StudentCourse)
                .join(Course)
                .where(Course.name == course_name))

    def get_students_by_course_and_city(self, course_name, city):
        return (Student
                .select()
                .join(StudentCourse)
                .join(Course)
                .where((Course.name == course_name) & (Student.city == city)))

    def close(self):
        if not self.db.is_closed():
            self.db.close()

def main():
    db_manager = SchoolDatabasePeewee()
    db_manager.connect_and_create_tables()
    db_manager.populate_data()

    print("1. Все студенты старше 30 лет:")
    for student in db_manager.get_students_over_30():
        print(student)

    print("\n2. Все студенты, которые проходят курс по python:")
    for student in db_manager.get_students_by_course('python'):
        print(student)

    print("\n3. Все студенты, которые проходят курс по python и из Spb:")
    for student in db_manager.get_students_by_course_and_city('python', 'Spb'):
        print(student)

    db_manager.close()

def test_peewee_functionality():
    test_db = SqliteDatabase(':memory:')
    db_manager = SchoolDatabasePeewee(':memory:')
    db_manager.db = test_db
    db_manager.connect_and_create_tables()
    db_manager.populate_data()

    assert Student.select().count() == 4
    assert Course.select().count() == 2
    assert StudentCourse.select().count() == 4

    over_30 = list(db_manager.get_students_over_30())
    assert len(over_30) == 2
    assert any(s.name == 'Andy' for s in over_30)
    assert any(s.name == 'Kate' for s in over_30)

    python_students = list(db_manager.get_students_by_course('python'))
    assert len(python_students) == 3

    spb_python = list(db_manager.get_students_by_course_and_city('python', 'Spb'))
    assert len(spb_python) == 2
    names = [s.name for s in spb_python]
    assert 'Max' in names and 'John' in names

    print("✅ Все тесты ORM Peewee пройдены успешно!")

if __name__ == "__main__":
    main()
    test_peewee_functionality()