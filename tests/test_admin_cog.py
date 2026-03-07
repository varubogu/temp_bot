from __future__ import annotations

import ast
from pathlib import Path


def test_admin_cog_command_handlers_do_not_use_reserved_prefixes() -> None:
    module_path = Path("src/bot/cogs/admin.py")
    tree = ast.parse(module_path.read_text(encoding="utf-8"))

    admin_class = next(
        node
        for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "AdminCog"
    )
    command_methods: list[str] = []

    for node in admin_class.body:
        if not isinstance(node, ast.AsyncFunctionDef):
            continue
        has_command_decorator = any(
            isinstance(decorator, ast.Call)
            and isinstance(decorator.func, ast.Attribute)
            and isinstance(decorator.func.value, ast.Name)
            and decorator.func.value.id == "app_commands"
            and decorator.func.attr == "command"
            for decorator in node.decorator_list
        )
        if has_command_decorator:
            command_methods.append(node.name)

    assert command_methods
    assert all(
        not method_name.startswith(("cog_", "bot_")) for method_name in command_methods
    )
