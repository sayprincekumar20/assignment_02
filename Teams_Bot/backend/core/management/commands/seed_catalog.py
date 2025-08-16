from django.core.management.base import BaseCommand 
from core.models import ApplicationCatalog

DEFAULT= [
    ("Google Chrome", "122.0,123.0,124.0", "Web browser"),
    ("Visual Studio Code", "1.86,1.87,1.88", "Code editor"),
    ("Postman", "10.24,10.25", "API testing"),
    ("Docker Desktop", "4.29,4.30", "Container runtime"),
]

class Command(BaseCommand):
    help = "Seed the application catalog with default applications"

    def handle(self, *args, **kwargs):
        for app_name, version, description in DEFAULT:
            ApplicationCatalog.objects.get_or_create(
                app_name=app_name,
                defaults={
                    'version': version,
                    'description': description
                }
            )
        self.stdout.write(self.style.SUCCESS("Catalog seeded successfully."))