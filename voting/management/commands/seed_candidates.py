from django.core.management.base import BaseCommand

from voting.models import Candidate


class Command(BaseCommand):
    help = "Seed default candidates if they do not already exist."

    def handle(self, *args, **kwargs):
        seed_data = [
            {"name": "Avery Stone", "description": "Advocates transparent governance and digital modernization."},
            {"name": "Jordan Lee", "description": "Focuses on education access and infrastructure growth."},
            {"name": "Mina Patel", "description": "Promotes sustainability and community health."},
        ]

        created_count = 0
        for item in seed_data:
            _, created = Candidate.objects.get_or_create(
                name=item["name"],
                defaults={"description": item["description"]},
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Candidates created: {created_count}"))
