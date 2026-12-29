from pathlib import Path
import ast


def test_config_syntax_and_clubs():
    here = Path(__file__).resolve()
    config_path = next(
        p / "config.py" for p in [here.parent, *here.parents] if (p / "config.py").exists()
    )
    tree = ast.parse(config_path.read_text(encoding="utf-8"))
    names = {
        node.targets[0].id
        for node in tree.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
    }
    assert "CLUBS" in names