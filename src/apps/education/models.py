from django.db import models
from django.contrib.auth import get_user_model

from apps.common.models import BaseModelAbstract

User = get_user_model()


class Teacher(BaseModelAbstract):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_user'
    )

    class Meta:
        verbose_name = "Professor"
        verbose_name_plural = "Professores"


class Class(BaseModelAbstract):
    name = models.CharField(max_length=255)
    description = models.TextField()

    class Meta:
        verbose_name = "Turma"
        verbose_name_plural = "Turmas"


class Student(BaseModelAbstract):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_user'
    )
    classroom = models.ForeignKey(
        Class,
        on_delete=models.SET_NULL,
        null=True,
        related_name='students'
    )

    class Meta:
        verbose_name = "Aluno"
        verbose_name_plural = "Alunos"


class ClassPost(BaseModelAbstract):
    classroom = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='posts'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='class_posts'
    )
    title = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    attachment = models.FileField(upload_to='class_posts/', blank=True, null=True)

    class Meta:
        verbose_name = "Publicação"
        verbose_name_plural = "Publicações"
        ordering = ['-created_at']
