import random

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.account.models import UserProfile
from apps.network.models import Follow, Post

User = get_user_model()

USERS = [
    {"username": "alice",     "email": "alice@example.com",
        "first_name": "Alice",   "last_name": "Silva"},
    {"username": "bob",       "email": "bob@example.com",
        "first_name": "Bob",     "last_name": "Souza"},
    {"username": "carol",     "email": "carol@example.com",
        "first_name": "Carol",   "last_name": "Pereira"},
    {"username": "david",     "email": "david@example.com",
        "first_name": "David",   "last_name": "Costa"},
    {"username": "eva",       "email": "eva@example.com",
        "first_name": "Eva",     "last_name": "Martins"},
]

POST_CONTENTS = [
    "Acabei de terminar um livro incrível sobre machine learning!",
    "Alguém tem dicas de recursos para aprender Django do zero?",
    "Hoje aprendi sobre decorators em Python. Que conceito poderoso!",
    "Compartilhando meu projeto de TCC: sistema de recomendação de cursos.",
    "Dica do dia: use `select_related` para evitar N+1 queries no Django.",
    "Estou estudando para a certificação AWS. Algum colega passou por isso?",
    "Finalizei meu primeiro projeto com React + Django REST Framework.",
    "Quem mais usa Notion para organizar os estudos? Vale muito!",
    "Recém descobri o Obsidian para notas. Mudou minha vida.",
    "Revisando algoritmos de ordenação hoje. Saudades da faculdade!",
    "Minha stack favorita em 2025: Python, Django, HTMX e Tailwind.",
    "Qual editor vocês usam? Migrei pro Neovim e não volto mais.",
]


class Command(BaseCommand):
    help = "Popula o banco com usuários e posts de exemplo"

    def add_arguments(self, parser):
        parser.add_argument(
            "--posts",
            type=int,
            default=3,
            help="Quantidade de posts por usuário (padrão: 3)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Remove os dados de seed antes de recriar",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["clear"]:
            self._clear()

        users = self._seed_users()
        self._seed_follows(users)
        self._seed_posts(users, options["posts"])

        self.stdout.write(self.style.SUCCESS(
            f"Seed concluído: {len(users)} usuários, "
            f"{len(users) * options['posts']} posts."
        ))

    def _clear(self):
        usernames = [u["username"] for u in USERS]
        Post.objects.filter(user__username__in=usernames).delete()
        Follow.objects.filter(follower__username__in=usernames).delete()
        UserProfile.objects.filter(user__username__in=usernames).delete()
        User.objects.filter(username__in=usernames).delete()
        self.stdout.write("Dados anteriores removidos.")

    def _seed_users(self):
        users = []
        for data in USERS:
            user, created = User.objects.get_or_create(
                username=data["username"],
                defaults={
                    "email": data["email"],
                    "first_name": data["first_name"],
                    "last_name": data["last_name"],
                },
            )
            if created:
                user.set_password("senha@123")
                user.save()

            UserProfile.objects.get_or_create(
                user=user,
                defaults={"bio": f"Olá, sou {data['first_name']}!"},
            )

            status = "criado" if created else "já existia"
            self.stdout.write(f"  Usuário {user.username} ({status})")
            users.append(user)
        return users

    def _seed_follows(self, users):
        created = 0
        for follower in users:
            others = [u for u in users if u != follower]
            targets = random.sample(others, k=random.randint(1, len(others)))
            for followed in targets:
                _, was_created = Follow.objects.get_or_create(
                    follower=follower,
                    followed=followed,
                )
                if was_created:
                    created += 1
        self.stdout.write(f"  {created} follows criados.")

    def _seed_posts(self, users, posts_per_user):
        created = 0
        contents = POST_CONTENTS.copy()
        random.shuffle(contents)
        content_pool = contents * \
            ((posts_per_user * len(users) // len(contents)) + 1)

        idx = 0
        for user in users:
            for _ in range(posts_per_user):
                Post.objects.create(
                    user=user,
                    content=content_pool[idx % len(content_pool)],
                )
                idx += 1
                created += 1
        self.stdout.write(f"  {created} posts criados.")
