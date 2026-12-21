from items import Armor, Item, ItemId, ItemIdBase, MeleeWeapon
from stats import DiceRollDef


class ItemFactory:
  @staticmethod
  def createItem(item_id: ItemIdBase) -> Item:
    return ITEM_BLUEPRINT_REGISTRY[item_id].deep_copy()

ITEM_BLUEPRINT_REGISTRY: dict[ItemIdBase, Item] = {
    ItemId.Weapon.MACE: MeleeWeapon(ItemId.Weapon.MACE, "Mace", DiceRollDef(d4=1), 0),
    ItemId.Armor.RING: Armor(ItemId.Armor.RING, "Ring armor", 3)
}


