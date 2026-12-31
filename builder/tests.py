from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from .checks import calculate_total, check_compatibility
from .models import Component, ComponentCategory, PCBuild, BuildItem


class BuildChecksTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="tester", password="test-pass-123")
        cpu_cat = ComponentCategory.objects.create(name="Процессоры", code="cpu")
        board_cat = ComponentCategory.objects.create(name="Материнские платы", code="motherboard")
        self.cpu = Component.objects.create(
            category=cpu_cat, name="CPU AM5", price=Decimal("20000"),
            specifications={"socket": "AM5"}
        )
        self.board = Component.objects.create(
            category=board_cat, name="Board AM5", price=Decimal("15000"),
            specifications={"socket": "AM5"}
        )
        self.build = PCBuild.objects.create(user=user, name="Test build", budget=Decimal("50000"))
        BuildItem.objects.create(build=self.build, component=self.cpu, quantity=1)
        BuildItem.objects.create(build=self.build, component=self.board, quantity=1)

    def test_total_price(self):
        self.assertEqual(calculate_total(self.build), Decimal("35000"))

    def test_matching_socket_is_compatible(self):
        self.assertTrue(check_compatibility(self.build)["is_compatible"])
