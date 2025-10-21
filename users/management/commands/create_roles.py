from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Crea los grupos (roles) necesarios para el sistema"

    def handle(self, *args, **options):
        """
        Crea los siguientes roles:
        - Super Admin Mayorista
        - Super Admin Proveedor
        - Proveedor
        - Kam
        - Super Kam
        """
        roles = [
            "Super Admin Mayorista",
            "Super Admin Proveedor",
            "Proveedor",
            "Kam",
            "Super Kam",
        ]

        created_count = 0
        existing_count = 0

        for role_name in roles:
            group, created = Group.objects.get_or_create(name=role_name)
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"✓ Rol creado: {role_name}"))
            else:
                existing_count += 1
                self.stdout.write(self.style.WARNING(f"○ Rol ya existe: {role_name}"))

        self.stdout.write("\n" + "=" * 50)
        self.stdout.write(self.style.SUCCESS("\nResumen:"))
        self.stdout.write(f"  Roles creados: {created_count}")
        self.stdout.write(f"  Roles existentes: {existing_count}")
        self.stdout.write(f"  Total de roles: {len(roles)}\n")
