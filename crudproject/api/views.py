from django.shortcuts import render

# Create your views here.
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Student
import xml.etree.ElementTree as ET


def xml_response(data, status=200):
    return HttpResponse(data, content_type="application/xml", status=status)


@csrf_exempt
def students(request):

    # ================= CREATE =================
    if request.method == "POST":
        try:
            tree = ET.fromstring(request.body)

            name = tree.find("name").text
            email = tree.find("email").text
            age = int(tree.find("age").text)

            student = Student.objects.create(
                name=name,
                email=email,
                age=age
            )

            response = f"""
            <response>
                <status>success</status>
                <message>Student created</message>
                <id>{student.id}</id>
            </response>
            """
            return xml_response(response)

        except Exception as e:
            return xml_response(f"<error>{str(e)}</error>", 400)


    # ================= READ ALL =================
    elif request.method == "GET":
        students = Student.objects.all()
        xml = "<students>"

        for s in students:
            xml += f"""
                <student>
                    <id>{s.id}</id>
                    <name>{s.name}</name>
                    <email>{s.email}</email>
                    <age>{s.age}</age>
                </student>
            """

        xml += "</students>"
        return xml_response(xml)

    return xml_response("<error>Invalid request</error>", 405)


# ================= READ ONE / UPDATE / DELETE =================
@csrf_exempt
def student_detail(request, id):

    try:
        student = Student.objects.get(id=id)
    except Student.DoesNotExist:
        return xml_response("<error>Student not found</error>", 404)

    # READ ONE
    if request.method == "GET":
        xml = f"""
        <student>
            <id>{student.id}</id>
            <name>{student.name}</name>
            <email>{student.email}</email>
            <age>{student.age}</age>
        </student>
        """
        return xml_response(xml)

    # UPDATE
    elif request.method == "PUT":
        try:
            tree = ET.fromstring(request.body)

            student.name = tree.find("name").text
            student.email = tree.find("email").text
            student.age = int(tree.find("age").text)
            student.save()

            return xml_response("""
                <response>
                    <status>success</status>
                    <message>Student updated</message>
                </response>
            """)

        except Exception as e:
            return xml_response(f"<error>{str(e)}</error>", 400)

    # DELETE
    elif request.method == "DELETE":
        student.delete()
        return xml_response("""
            <response>
                <status>success</status>
                <message>Student deleted</message>
            </response>
        """)

    return xml_response("<error>Invalid request</error>", 405)