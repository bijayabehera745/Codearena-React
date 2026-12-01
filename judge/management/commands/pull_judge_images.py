import docker
from django.core.management.base import BaseCommand
from judge.tasks import IMAGES


class Command(BaseCommand):
    help = 'Fetch the language images on the worker daemon before accepting jobs.'

    def handle(self, *args, **options):
        client = docker.from_env()
        try:
            for image in IMAGES.values():
                try:
                    client.images.get(image)
                except docker.errors.ImageNotFound:
                    client.images.pull(image)
                self.stdout.write(f'Ready: {image}')
        finally:
            client.close()
