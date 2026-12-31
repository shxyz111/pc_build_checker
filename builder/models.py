from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class ComponentCategory(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)
    code = models.SlugField("Код", max_length=30, unique=True)
    description = models.TextField("Описание", blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Категория комплектующих"
        verbose_name_plural = "Категории комплектующих"

    def __str__(self):
        return self.name


class Component(models.Model):
    category = models.ForeignKey(
        ComponentCategory, on_delete=models.PROTECT,
        related_name="components", verbose_name="Категория"
    )
    name = models.CharField("Название", max_length=180)
    manufacturer = models.CharField("Производитель", max_length=100, blank=True)
    price = models.DecimalField("Цена", max_digits=12, decimal_places=2,
                                validators=[MinValueValidator(0)])
    specifications = models.JSONField("Характеристики", default=dict, blank=True)
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        ordering = ["category__name", "name"]
        verbose_name = "Комплектующее"
        verbose_name_plural = "Комплектующие"

    def __str__(self):
        return self.name


class CompatibilityRule(models.Model):
    category_a = models.ForeignKey(
        ComponentCategory, on_delete=models.CASCADE,
        related_name="rules_as_a", verbose_name="Первая категория"
    )
    category_b = models.ForeignKey(
        ComponentCategory, on_delete=models.CASCADE,
        related_name="rules_as_b", verbose_name="Вторая категория"
    )
    specification = models.CharField("Проверяемая характеристика", max_length=80)
    description = models.TextField("Описание правила")
    is_active = models.BooleanField("Активно", default=True)

    class Meta:
        verbose_name = "Правило совместимости"
        verbose_name_plural = "Правила совместимости"

    def __str__(self):
        return f"{self.category_a} / {self.category_b}: {self.specification}"


class PCBuild(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="pc_builds", verbose_name="Пользователь"
    )
    name = models.CharField("Название сборки", max_length=120)
    budget = models.DecimalField("Бюджет", max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(0)])
    created_at = models.DateTimeField("Создана", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлена", auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Сборка ПК"
        verbose_name_plural = "Сборки ПК"

    def __str__(self):
        return self.name

    @property
    def total_price(self):
        return sum(
            (item.component.price * item.quantity for item in self.items.select_related("component")),
            start=0,
        )

    @property
    def remaining_budget(self):
        return self.budget - self.total_price


class BuildItem(models.Model):
    build = models.ForeignKey(
        PCBuild, on_delete=models.CASCADE,
        related_name="items", verbose_name="Сборка"
    )
    component = models.ForeignKey(
        Component, on_delete=models.PROTECT,
        related_name="build_items", verbose_name="Комплектующее"
    )
    quantity = models.PositiveIntegerField(
        "Количество", default=1, validators=[MinValueValidator(1)]
    )

    class Meta:
        verbose_name = "Позиция сборки"
        verbose_name_plural = "Позиции сборки"
        constraints = [
            models.UniqueConstraint(fields=["build", "component"], name="unique_component_in_build")
        ]

    def __str__(self):
        return f"{self.component} × {self.quantity}"
