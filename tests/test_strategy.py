import unittest

from smart_organizer.strategy import (
    ExtensionStrategy,
    get_category_for_extension,
)


class TestStrategy(unittest.TestCase):
    def test_get_category_known_extensions(self) -> None:
        self.assertEqual(get_category_for_extension(".pdf"), "Documents")
        self.assertEqual(get_category_for_extension("jpg"), "Images")

    def test_get_category_unknown_extension(self) -> None:
        self.assertEqual(get_category_for_extension(".unknown"), "Other")

    def test_extension_strategy_categorize(self) -> None:
        strategy = ExtensionStrategy()
        self.assertEqual(
            strategy.categorize(__import__("pathlib").Path("a.mp3")), "Audio"
        )
