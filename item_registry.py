from effect import (
  DamageEffect,
  DiscoverMapEffect,
  EnchantWeaponEffect,
  HealPotionEffect,
  NothingEffect,
  StatChange,
  SummonMonsterEffect,
  TeleportEffect,
)
from item_components import ThrowableComponent
from items import (
  Armor,
  Item,
  ItemId,
  ItemIdBase,
  MeleeWeapon,
  Potion,
  Scroll,
  ThrowingWeapon,
  Wand,
)
from stats import DiceRollDef, Stat
from status_effects import (
  FreezeStatusEffect,
  PoisonStatusEffect,
  RegenStatusEffect,
  SleepStatusEffect,
)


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
    ItemId.Potion.HARMING: Potion(ItemId.Potion.HARMING, "Harming potion", DamageEffect(DiceRollDef(d8=1), 2)),

    ItemId.Scroll.FREEZE: Scroll(ItemId.Scroll.FREEZE, "Scroll of freeze", FreezeStatusEffect(6)),
    ItemId.Scroll.SLEEP: Scroll(ItemId.Scroll.SLEEP, "Scroll of sleep", SleepStatusEffect(4)),
    ItemId.Scroll.ENCHANT_ARMOR: Scroll(ItemId.Scroll.ENCHANT_ARMOR, "Scroll of enchant armor", StatChange(Stat.AC, 1)),
    ItemId.Scroll.TELEPORT: Scroll(ItemId.Scroll.TELEPORT, "Scroll of teleport", TeleportEffect()),
    ItemId.Scroll.ENCHANT_WEAPON: Scroll(ItemId.Scroll.ENCHANT_WEAPON, "Scroll of enchant weapon", EnchantWeaponEffect(1), False),
    ItemId.Scroll.SUMMON: Scroll(ItemId.Scroll.SUMMON, "Summoning scroll", SummonMonsterEffect(8)),
    # ItemId.Scroll.REMOVE_CURSE: Scroll(ItemId.Scroll.REMOVE_CURSE, "Blessed scroll"),
    ItemId.Scroll.DISCOVER_MAP: Scroll(ItemId.Scroll.DISCOVER_MAP, "Revealing scroll", DiscoverMapEffect()),

    ItemId.Wand.LIGHTNING: Wand(ItemId.Wand.LIGHTNING, "Lightning wand", DamageEffect(DiceRollDef(d6=4), 3), 3),
    ItemId.Wand.FIRE: Wand(ItemId.Wand.FIRE, "Fire wand", DamageEffect(DiceRollDef(d6=4), 3), 3),
    ItemId.Wand.COLD: Wand(ItemId.Wand.COLD, "Cold wand", DamageEffect(DiceRollDef(d6=4), 3), 3),
    ItemId.Wand.MAGIC_MISSILE: Wand(ItemId.Wand.MAGIC_MISSILE, "Magic Missile wand", DamageEffect(DiceRollDef(d4=1), 1), 10),
    ItemId.Wand.NOTHING: Wand(ItemId.Wand.NOTHING, "Nothing wand", NothingEffect(), 10),
    ItemId.Wand.TELEPORT: Wand(ItemId.Wand.TELEPORT, "Teleport wand", TeleportEffect(), 5),
}

# list of tuple(cost, probability, id)
# expects to be sorted by cost
LOOT_REGISTRY: tuple[tuple[int, float, ItemIdBase], ...] = (
  (19, 0.05, ItemId.Armor.PLATE),

  (16, 0.10, ItemId.Potion.GREATER_HEALING),
  (16, 0.10, ItemId.Potion.GREATER_REGENERATION),
  (16, 0.12, ItemId.Scroll.SLEEP),
  (16, 0.07, ItemId.Scroll.FREEZE),

  (12, 0.10, ItemId.Armor.SPLINT),
  (12, 0.10, ItemId.Armor.BANDED),
  (12, 0.08, ItemId.Wand.LIGHTNING),
  (12, 0.08, ItemId.Wand.FIRE),
  (12, 0.08, ItemId.Wand.COLD),

  (9, 0.10, ItemId.Weapon.TWO_HANDED_SWORD),

  (7, 0.12, ItemId.Weapon.SPEAR),
  (7, 0.12, ItemId.Armor.CHAIN),
  (7, 0.08, ItemId.Scroll.ENCHANT_ARMOR),
  (7, 0.15, ItemId.Wand.MAGIC_MISSILE),

  (6, 0.10, ItemId.Wand.TELEPORT),
  (6, 0.10, ItemId.Scroll.DISCOVER_MAP),

  (5, 0.08, ItemId.Potion.HARMING),
  (5, 0.11, ItemId.Weapon.LONG_SWORD),
  (5, 0.10, ItemId.Potion.GAIN_STRENGHT),
  (5, 0.10, ItemId.Weapon.DART),
  (5, 0.12, ItemId.Scroll.ENCHANT_WEAPON),
  (5, 0.15, ItemId.Scroll.TELEPORT),

  (4, 0.13, ItemId.Armor.SCALE),
  (4, 0.20, ItemId.Weapon.DAGGER),
  (4, 0.10, ItemId.Weapon.SHURIKEN),
  (4, 0.05, ItemId.Wand.NOTHING),

  (3, 0.33, ItemId.Potion.REGENERATION),
  (3, 0.20, ItemId.Potion.POISON),
  (3, 0.08, ItemId.Scroll.SUMMON),
  (3, 0.10, ItemId.Armor.LEATHER),
  (3, 0.07, ItemId.Armor.RING),
  (3, 0.11, ItemId.Weapon.MACE),
  (3, 0.15, ItemId.Armor.STUDDED_LEATHER),

  (2, 0.22, ItemId.Weapon.ROCK),
  (2, 0.40, ItemId.Potion.HEALING),
)

