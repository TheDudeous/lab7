from sqlalchemy import ForeignKey, Index, String, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# Повышенное задание 1. Две связанные модели SQLAlchemy.
class StudyGroup(Base):
    __tablename__ = "study_groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[str] = mapped_column(String(20), unique=True)

    students: Mapped[list["Student"]] = relationship(back_populates="group")


class Student(Base):
    __tablename__ = "students"

    # Повышенное задание 4. Индекс по полю, используемому при поиске.
    __table_args__ = (Index("ix_students_full_name", "full_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    group_id: Mapped[int] = mapped_column(ForeignKey("study_groups.id"))

    group: Mapped["StudyGroup"] = relationship(back_populates="students")


def main():
    engine = create_engine("sqlite:///lab7_orm.db")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        group_number = "221341"
        group = session.scalar(
            select(StudyGroup).where(StudyGroup.number == group_number)
        )

        if group is None:
            group = StudyGroup(
                number=group_number,
                students=[
                    Student(full_name="Анна Иванова"),
                    Student(full_name="Павел Петров"),
                ],
            )
            session.add(group)
            session.commit()

        # Поиск по точному совпадению с индексированным полем.
        name_to_find = "Анна Иванова"
        query = (
            select(Student)
            .where(Student.full_name == name_to_find)
            .order_by(Student.id)
        )
        students = session.scalars(query).all()

        print(f"Поиск студента: {name_to_find}")
        if students:
            for student in students:
                print(f"{student.full_name} — группа {student.group.number}")
        else:
            print("Студент не найден.")

        plan = session.execute(
            text("""
                EXPLAIN QUERY PLAN
                SELECT id, full_name, group_id
                FROM students
                WHERE full_name = :full_name
                ORDER BY id
            """),
            {"full_name": name_to_find},
        )

        print("\nПлан выполнения запроса:")
        for _, _, _, detail in plan:
            print(detail)


if __name__ == "__main__":
    main()
