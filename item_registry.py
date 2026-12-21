from effect import HealEffect, HealPotionEffect, StatChange
from item_components import ThrowableComponent
from items import Armor, Item, ItemId, ItemIdBase, MeleeWeapon, Potion, ThrowingWeapon
from stats import DiceRollDef, Stat
from status_effects import PoisonStatusEffect, RegenStatusEffect


class ItemFactory:
  @staticmethod
  def createItem(item_id: ItemIdBase) -> Item:
    return ITEM_BLUEPRINT_REGISTRY[item_id].deep_copy()

ITEM_BLUEPRINT_REGISTRY: dict[ItemIdBase, Item] = {
    ItemId.Weapon.MACE: MeleeWeapon(ItemId.Weapon.MACE, "Mace", DiceRollDef(d4=1), 0, DiceRollDef(d4=1), 2),
    ItemId.Weapon.LONG_SWORD: MeleeWeapon(ItemId.Weapon.LONG_SWORD, "Long sword", DiceRollDef(d4=2), 0, DiceRollDef(d4=1), 1),
    ItemId.Weapon.DAGGER: MeleeWeapon(ItemId.Weapon.DAGGER, "Dagger", DiceRollDef(d6=1), 0, DiceRollDef(d4=3), 5),
    ItemId.Weapon.TWO_HANDED_SWORD: MeleeWeapon(ItemId.Weapon.TWO_HANDED_SWORD, "Two handed sword", DiceRollDef(d4=3), 0, DiceRollDef(d4=2), 1),
    ItemId.Weapon.SPEAR: MeleeWeapon(ItemId.Weapon.SPEAR, "Spear", DiceRollDef(d4=1), 2, DiceRollDef(d6=1), 3),
    ItemId.Weapon.ROCK: MeleeWeapon(ItemId.Weapon.ROCK, "Rock", DiceRollDef(d4=1), 0, DiceRollDef(d10=1), 7),

    ItemId.Weapon.SHURIKEN: ThrowingWeapon(ItemId.Weapon.SHURIKEN, "Shuriken", DiceRollDef(d4=1), 5, 0),
    ItemId.Weapon.DART: Item(ItemId.Weapon.DART, 1, "Dart", [ThrowableComponent(PoisonStatusEffect(3, 5), 5)]),

    ItemId.Armor.LEATHER: Armor(ItemId.Armor.LEATHER, "Leather armor", 2),
    ItemId.Armor.RING: Armor(ItemId.Armor.RING, "Ring mail", 3),
    ItemId.Armor.STUDDED_LEATHER: Armor(ItemId.Armor.STUDDED_LEATHER, "Studded leather armor", 3),
    ItemId.Armor.SCALE: Armor(ItemId.Armor.SCALE, "Scale mail", 4),
    ItemId.Armor.CHAIN: Armor(ItemId.Armor.CHAIN, "Chain mail", 5),
    ItemId.Armor.SPLINT: Armor(ItemId.Armor.SPLINT, "Splint mail", 6),
    ItemId.Armor.BANDED: Armor(ItemId.Armor.BANDED, "Banded mail", 6),
    ItemId.Armor.PLATE: Armor(ItemId.Armor.PLATE, "Plate mail", 7),

    ItemId.Potion.REGENERATION: Potion(ItemId.Potion.REGENERATION, "Regeneration potion", RegenStatusEffect(1, 10)),
    ItemId.Potion.GREATER_REGENERATION: Potion(ItemId.Potion.REGENERATION, "Greater regeneration potion", RegenStatusEffect(2, 10)),
    ItemId.Potion.HEALING: Potion(ItemId.Potion.HEALING, "Healing potion", HealPotionEffect(1)),
    ItemId.Potion.GREATER_HEALING: Potion(ItemId.Potion.GREATER_HEALING, "Greater healing potion", HealPotionEffect(2)),
    ItemId.Potion.POISON: Potion(ItemId.Potion.POISON, "Poison potion", PoisonStatusEffect(1, 5)),
    ItemId.Potion.GAIN_STRENGHT: Potion(ItemId.Potion.GAIN_STRENGHT, "Strenght potion", StatChange(Stat.STRENGHT, 1)),
}

# list of tuple(cost, probability, id)
# expects to be sorted by cost
LOOT_REGISTRY: tuple[tuple[int, float, ItemIdBase], ...] = (
  (19, 0.05, ItemId.Armor.PLATE),
  (16, 0.10, ItemId.Potion.GREATER_HEALING),
  (16, 0.10, ItemId.Potion.GREATER_REGENERATION),
  (12, 0.10, ItemId.Armor.SPLINT),
  (12, 0.10, ItemId.Armor.BANDED),
  (9, 0.10, ItemId.Weapon.TWO_HANDED_SWORD),
  (7, 0.12, ItemId.Weapon.SPEAR),
  (7, 0.12, ItemId.Armor.CHAIN),
  (5, 0.11, ItemId.Weapon.LONG_SWORD),
  (5, 0.10, ItemId.Potion.GAIN_STRENGHT),
  (5, 0.10, ItemId.Weapon.DART),
  (4, 0.13, ItemId.Armor.SCALE),
  (4, 0.20, ItemId.Weapon.DAGGER),
  (4, 0.10, ItemId.Weapon.SHURIKEN),
  (3, 0.33, ItemId.Potion.REGENERATION),
  (3, 0.20, ItemId.Potion.POISON),
  (3, 0.10, ItemId.Armor.LEATHER),
  (3, 0.07, ItemId.Armor.RING),
  (3, 0.11, ItemId.Weapon.MACE),
  (3, 0.15, ItemId.Armor.STUDDED_LEATHER),
  (2, 0.22, ItemId.Weapon.ROCK),
  (2, 0.40, ItemId.Potion.HEALING),
)

