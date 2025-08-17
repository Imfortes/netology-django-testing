# Вам необходимо написать тесты для текущей логики приложения.
#
# Заведите фикстуры:
#
# для api-client,
# для фабрики курсов,
# для фабрики студентов.
# В качестве библиотеки для фабрик используйте model_bakery (https://github.com/model-bakers/model_bakery).
#
# Добавьте следующие тест-кейсы:
#
# проверка получения первого курса (retrieve-логика):
# создаем курс через фабрику;
# строим урл и делаем запрос через тестовый клиент;
# проверяем, что вернулся именно тот курс, который запрашивали;
# проверка получения списка курсов (list-логика):
# аналогично — сначала вызываем фабрики, затем делаем запрос и проверяем результат;
# проверка фильтрации списка курсов по id:
# создаем курсы через фабрику, передать ID одного курса в фильтр, проверить результат запроса с фильтром;
# проверка фильтрации списка курсов по name;
# тест успешного создания курса:
# здесь фабрика не нужна, готовим JSON-данные и создаём курс;
# тест успешного обновления курса:
# сначала через фабрику создаём, потом обновляем JSON-данными;
# тест успешного удаления курса.
# Все тесты должны явно проверять код возврата.
#
# Не забывайте использовать декоратор @pytest.mark.django_db, чтобы тесты использовали базу.
#
# Запуск тестов делается через команду:

import pytest
from model_bakery import baker
from rest_framework.test import APIClient
import sys
from pathlib import Path
from students.models import Course, Student
from django.utils import timezone

@pytest.fixture
def client():
    return APIClient()

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def user():
    return User.objects.create_user('admin')

@pytest.fixture
def course_factory():
    def factory(**kwargs):
        return baker.make(Course, **kwargs)
    return factory

@pytest.fixture
def student_factory():
    def factory(**kwargs):
        return baker.make(Student, **kwargs)
    return factory

@pytest.mark.django_db
def test_courses_api(client, course_factory):
    # Arrange
    student = Student.objects.create(
        name="Test Student",
        birth_date=timezone.now().date()
    )

    # Создаем курс и добавляем студента
    course = Course.objects.create(name='Math')
    course.students.add(student)

    # courses = course_factory(_quantity=10)

    # Act
    response = client.get('/api/v1/')

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert course.name == 'Math'

@pytest.mark.django_db
def test_create_course(client):
    student = Student.objects.create(
        name="Test Student",
        birth_date=timezone.now().date()
    )
    response = client.post('/api/v1/courses/', data={'name': 'Language', 'student': student})

    assert response.status_code == 201


@pytest.mark.django_db
def test_retrieve_course(api_client, course_factory):
    # Arrange
    course = course_factory(name='Test Course')
    url = f'/api/v1/courses/{course.id}/'

    # Act
    response = api_client.get(url)

    # Assert
    assert response.status_code == 200
    assert response.data['name'] == course.name


@pytest.mark.django_db
def test_list_courses(api_client, course_factory):
    courses = course_factory(_quantity=3)
    url = f'/api/v1/courses/'

    response = api_client.get(url)

    assert response.status_code == 200
    assert len(response.data) == 3
    for i, course in enumerate(courses):
        assert response.data[i]['name'] == course.name


@pytest.mark.django_db
def test_filter_courses_by_id(api_client, course_factory):
    courses = course_factory(_quantity=3)
    url = f'/api/v1/courses/?id={courses[0].id}'
    response = api_client.get(url)

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['id'] == courses[0].id

@pytest.mark.django_db
def test_filter_courses_by_name(api_client, course_factory):
    courses = course_factory(_quantity=3)
    url = f'/api/v1/courses/?name={courses[0].name}'
    response = api_client.get(url)

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['name'] == courses[0].name

@pytest.mark.django_db
def test_create_course(api_client):
    url = f'/api/v1/courses/'
    data = {'name': 'New Course'}

    response = api_client.post(url, data=data)

    assert response.status_code == 201
    assert Course.objects.count() == 1
    assert Course.objects.get().name == 'New Course'

@pytest.mark.django_db
def update_course(api_client, course):
    course = course_factory(name='Old Name')
    url = f'/api/v1/courses/{course.id}/'
    data = {'name': 'New Name'}

    response = api_client.put(url, data=data)

    assert response.status_code == 200
    course.refresh_from_db()
    assert course.name == 'New Name'


@pytest.mark.django_db
def test_delete_course(api_client, course_factory):
    # Arrange
    course = course_factory()
    url = f'/api/v1/courses/{course.id}/'

    # Act
    response = api_client.delete(url)

    # Assert
    assert response.status_code == 204
    assert Course.objects.count() == 0