# Initial database schema for the PC Build Checker project.
import django.core.validators
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="ComponentCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True, verbose_name="Название")),
                ("code", models.SlugField(max_length=30, unique=True, verbose_name="Код")),
                ("description", models.TextField(blank=True, verbose_name="Описание")),
            ],
            options={"verbose_name": "Категория комплектующих", "verbose_name_plural": "Категории комплектующих", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="PCBuild",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, verbose_name="Название сборки")),
                ("budget", models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(0)], verbose_name="Бюджет")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Создана")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Обновлена")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="pc_builds", to=settings.AUTH_USER_MODEL, verbose_name="Пользователь")),
            ],
            options={"verbose_name": "Сборка ПК", "verbose_name_plural": "Сборки ПК", "ordering": ["-updated_at"]},
        ),
        migrations.CreateModel(
            name="Component",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=180, verbose_name="Название")),
                ("manufacturer", models.CharField(blank=True, max_length=100, verbose_name="Производитель")),
                ("price", models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(0)], verbose_name="Цена")),
                ("specifications", models.JSONField(blank=True, default=dict, verbose_name="Характеристики")),
                ("is_active", models.BooleanField(default=True, verbose_name="Активен")),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="components", to="builder.componentcategory", verbose_name="Категория")),
            ],
            options={"verbose_name": "Комплектующее", "verbose_name_plural": "Комплектующие", "ordering": ["category__name", "name"]},
        ),
        migrations.CreateModel(
            name="CompatibilityRule",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("specification", models.CharField(max_length=80, verbose_name="Проверяемая характеристика")),
                ("description", models.TextField(verbose_name="Описание правила")),
                ("is_active", models.BooleanField(default=True, verbose_name="Активно")),
                ("category_a", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="rules_as_a", to="builder.componentcategory", verbose_name="Первая категория")),
                ("category_b", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="rules_as_b", to="builder.componentcategory", verbose_name="Вторая категория")),
            ],
            options={"verbose_name": "Правило совместимости", "verbose_name_plural": "Правила совместимости"},
        ),
        migrations.CreateModel(
            name="BuildItem",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity", models.PositiveIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)], verbose_name="Количество")),
                ("build", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="builder.pcbuild", verbose_name="Сборка")),
                ("component", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="build_items", to="builder.component", verbose_name="Комплектующее")),
            ],
            options={"verbose_name": "Позиция сборки", "verbose_name_plural": "Позиции сборки"},
        ),
        migrations.AddConstraint(
            model_name="builditem",
            constraint=models.UniqueConstraint(fields=("build", "component"), name="unique_component_in_build"),
        ),
    ]
