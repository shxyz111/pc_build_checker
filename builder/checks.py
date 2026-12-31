from decimal import Decimal


def _items_for(build):
    return list(build.items.select_related("component", "component__category"))


def calculate_total(build):
    return sum(
        (item.component.price * item.quantity for item in _items_for(build)),
        start=Decimal("0.00"),
    )


def check_compatibility(build):
    items = _items_for(build)
    components = [item.component for item in items]
    by_code = {component.category.code.lower(): component for component in components}
    errors = []
    warnings = []

    cpu = by_code.get("cpu")
    motherboard = by_code.get("motherboard")
    ram = by_code.get("ram")
    storage = by_code.get("storage")

    if cpu and motherboard:
        cpu_socket = cpu.specifications.get("socket")
        board_socket = motherboard.specifications.get("socket")
        if cpu_socket and board_socket and cpu_socket != board_socket:
            errors.append(
                f"Несовместимый сокет: процессор {cpu_socket}, материнская плата {board_socket}."
            )
        elif not cpu_socket or not board_socket:
            warnings.append("Не удалось проверить сокет: заполните характеристики CPU и материнской платы.")

    if motherboard and ram:
        board_memory = motherboard.specifications.get("memory_type")
        ram_memory = ram.specifications.get("memory_type")
        if board_memory and ram_memory and board_memory != ram_memory:
            errors.append(
                f"Несовместимая память: плата поддерживает {board_memory}, модуль имеет {ram_memory}."
            )
        elif not board_memory or not ram_memory:
            warnings.append("Не удалось проверить тип памяти: заполните memory_type.")

    if motherboard and storage:
        supported = motherboard.specifications.get("storage_interfaces")
        interface = storage.specifications.get("interface")
        if supported is not None and interface and interface not in supported:
            errors.append(
                f"Интерфейс накопителя {interface} не указан среди поддерживаемых платой: {', '.join(supported)}."
            )
        elif supported is None or not interface:
            warnings.append("Не удалось проверить интерфейс накопителя: заполните характеристики.")

    return {"errors": errors, "warnings": warnings, "is_compatible": not errors}


def build_report(build):
    total = calculate_total(build)
    compatibility = check_compatibility(build)
    return {
        **compatibility,
        "total": total,
        "budget": build.budget,
        "remaining": build.budget - total,
        "over_budget": total - build.budget,
        "within_budget": total <= build.budget,
        "budget_usage_percent": (
            round(float(total / build.budget * 100), 1) if build.budget else None
        ),
    }
