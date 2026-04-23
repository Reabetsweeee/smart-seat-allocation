import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import Session, Participant, Allocation

# Clear existing data
Allocation.objects.all().delete()
Participant.objects.all().delete()
Session.objects.all().delete()

# Create sessions
s1 = Session.objects.create(name="Python Basics", capacity=3, department_limit=2)
s2 = Session.objects.create(name="Data Analysis", capacity=2, department_limit=1)
s3 = Session.objects.create(name="Agile Workshop", capacity=4, department_limit=2)

# Create participants
p1 = Participant.objects.create(name="Thembiso", department="Engineering", email="thembiso@test.com")
p2 = Participant.objects.create(name="Alice", department="Finance", email="alice@test.com")
p3 = Participant.objects.create(name="Bob", department="Engineering", email="bob@test.com")
p4 = Participant.objects.create(name="Carol", department="Finance", email="carol@test.com")
p5 = Participant.objects.create(name="David", department="Marketing", email="david@test.com")
p6 = Participant.objects.create(name="Eve", department="Engineering", email="eve@test.com")

print("Seed data created successfully.")
print(f"Sessions: {Session.objects.count()}")
print(f"Participants: {Participant.objects.count()}")