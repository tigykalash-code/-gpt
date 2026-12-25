#!/usr/bin/env python3
"""Generate the Object Zero datapack for Minecraft Java 26.3."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

def write(path: Path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def build(out: Path):
    pack = out / "datapack" / "object_zero"
    fn = pack / "data" / "object_zero" / "function"
    (fn / "story").mkdir(parents=True, exist_ok=True)
    (fn / "puzzles").mkdir(parents=True, exist_ok=True)
    (fn / "endings").mkdir(parents=True, exist_ok=True)
    (fn / "ambient").mkdir(parents=True, exist_ok=True)
    (pack / "data" / "minecraft" / "tags" / "function").mkdir(parents=True, exist_ok=True)

    meta = {"pack":{"pack_format":121,"description":"Объект НУЛЬ — хоррор-приключение для Minecraft Java 26.3","supported_formats":{"min_inclusive":121,"max_inclusive":121}}}
    (pack / "pack.mcmeta").write_text(json.dumps(meta, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")
    for name in ("load","tick"):
        (pack / "data" / "minecraft" / "tags" / "function" / f"{name}.json").write_text(
            json.dumps({"values":[f"object_zero:{name}"]},indent=2)+"\n",encoding="utf-8")

    s = [
      "# One-time construction. Designed for a new superflat world.",
      "gamerule advance_time false","gamerule advance_weather false","gamerule spawn_mobs false",
      "gamerule spawn_phantoms false","gamerule keep_inventory true","gamerule command_block_output false",
      "difficulty normal","time set midnight","weather thunder 999999","worldborder center 0 0",
      "worldborder set 150","setworldspawn 0 64 48","forceload add -64 -64 64 64",
      "scoreboard players set #core oz_state 0"
    ]
    def f(a,b,c,d,e,g,block):
        s.append(f"fill {a} {b} {c} {d} {e} {g} {block}")
    def b(x,y,z,block):
        s.append(f"setblock {x} {y} {z} {block}")
    # Raised terrain on a superflat base.
    for y in range(58,63): f(-58,y,-58,58,y,58,"stone")
    f(-58,63,-58,58,63,58,"coarse_dirt")
    f(-3,63,20,3,63,55,"gravel")
    f(-2,63,20,2,63,55,"coarse_dirt")
    f(-1,63,20,1,63,55,"gravel")
    # Perimeter.
    f(-56,64,-56,-56,68,56,"iron_bars")
    f(56,64,-56,56,68,56,"iron_bars")
    f(-56,64,-56,56,68,-56,"iron_bars")
    f(-56,64,56,-5,68,56,"iron_bars")
    f(5,64,56,56,68,56,"iron_bars")
    f(-5,64,56,5,66,56,"air")
    f(-3,64,-56,3,68,-56,"air")
    f(-5,64,55,-4,68,55,"polished_deepslate")
    f(4,64,55,5,68,55,"polished_deepslate")
    f(-4,64,51,4,64,52,"spruce_planks")
    b(-2,65,51,"soul_lantern"); b(2,65,51,"soul_lantern")
    # Main facility.
    f(-20,63,-18,20,63,18,"polished_deepslate")
    f(-20,64,-18,-20,70,18,"deepslate_bricks")
    f(20,64,-18,20,70,18,"deepslate_bricks")
    f(-20,64,-18,20,70,-18,"deepslate_bricks")
    f(-20,64,18,-3,70,18,"deepslate_bricks")
    f(3,64,18,20,70,18,"deepslate_bricks")
    f(-20,71,-18,20,71,18,"deepslate_tiles")
    for x in (-19,19):
      for z in (-17,17): f(x,64,z,x,71,z,"polished_blackstone_bricks")
    for x in (-20,20):
      for z in (-10,-9,8,9): f(x,67,z,x,69,z,"tinted_glass")
    f(-3,64,18,-3,68,18,"polished_blackstone_bricks")
    f(3,64,18,3,68,18,"polished_blackstone_bricks")
    f(-2,69,18,2,70,18,"iron_block")
    b(0,65,17,"redstone_lamp"); b(-2,65,17,"soul_lantern"); b(2,65,17,"soul_lantern")
    # Wings and central corridor.
    f(-4,64,-15,-4,70,-5,"tuff_bricks")
    f(-4,64,-1,-4,70,12,"tuff_bricks")
    f(4,64,-15,4,70,-5,"tuff_bricks")
    f(4,64,-1,4,70,12,"tuff_bricks")
    f(-18,64,4,-5,70,4,"tuff_bricks")
    f(5,64,4,18,70,4,"tuff_bricks")
    f(-18,64,-15,-5,70,-15,"tuff_bricks")
    f(5,64,-15,18,70,-15,"tuff_bricks")
    for x in (-4,4):
      for z in (-3,6): f(x,64,z,x,68,z,"polished_blackstone_bricks")
    # Archive: shelving, ledgers and work desks.
    for x in (-17,-14,-11,-8):
      f(x,65,-13,x,68,-13,"bookshelf"); f(x,65,-7,x,68,-7,"bookshelf")
    for x in (-15,-10):
      f(x,65,-2,x+2,65,-2,"spruce_planks"); b(x+1,66,-2,"flower_pot")
    b(-17,69,-10,"soul_lantern"); b(-7,69,-10,"soul_lantern")
    b(-15,65,-10,"lectern"); b(-10,65,-10,"lectern")
    # Laboratory benches and glass equipment.
    for x in (7,11,15):
      f(x,65,-13,x+1,65,-11,"iron_block")
      f(x,66,-13,x+1,68,-13,"iron_bars")
      f(x,66,-11,x+1,68,-11,"iron_bars")
    f(7,65,-5,17,65,-5,"smooth_stone")
    f(8,66,-5,16,68,-5,"glass")
    b(8,69,-5,"redstone_lamp"); b(16,69,-5,"redstone_lamp")
    b(7,69,-10,"soul_lantern"); b(17,69,-10,"soul_lantern")
    # Security lobby.
    f(-3,65,10,3,65,10,"spruce_planks")
    f(-2,66,10,2,66,10,"dark_oak_slab")
    b(-2,65,8,"barrel"); b(2,65,8,"barrel")
    b(-17,65,8,"iron_door[facing=east,half=lower]")
    b(-17,66,8,"iron_door[facing=east,half=upper]")
    b(17,65,8,"iron_door[facing=west,half=lower]")
    b(17,66,8,"iron_door[facing=west,half=upper]")
    for x in (-15,-5,5,15): b(x,69,14,"soul_lantern")
    # Locked lift hatch and ladder shaft.
    f(-1,63,-1,1,63,1,"barrier")
    f(2,44,0,2,63,0,"polished_deepslate_bricks")
    f(1,45,0,1,62,0,"ladder[facing=west]")
    # Underground service level.
    f(-18,44,-42,18,44,2,"deepslate_tiles")
    f(-18,45,-42,-18,62,2,"deepslate_bricks")
    f(18,45,-42,18,62,2,"deepslate_bricks")
    f(-18,45,-42,18,62,-42,"deepslate_bricks")
    f(-18,45,2,18,62,2,"deepslate_bricks")
    f(-18,62,-42,18,62,2,"tuff_bricks")
    f(-2,45,-41,2,45,1,"polished_deepslate")
    f(-2,46,-41,-2,52,-5,"tuff_bricks")
    f(2,46,-41,2,52,-5,"tuff_bricks")
    # Side-room access.
    f(-2,46,-14,-2,48,-14,"air"); f(2,46,-14,2,48,-14,"air")
    f(-15,45,-17,-5,45,-5,"polished_deepslate")
    f(5,45,-17,15,45,-5,"polished_deepslate")
    f(-15,46,-17,-15,52,-5,"deepslate_bricks")
    f(15,46,-17,15,52,-5,"deepslate_bricks")
    for x in (-13,-9,9,13):
      f(x,46,-14,x,50,-14,"iron_bars"); b(x,51,-14,"soul_lantern")
    f(-14,46,-8,-7,49,-8,"glass"); f(7,46,-8,14,49,-8,"glass")
    b(-11,45,-11,"barrel"); b(11,45,-11,"barrel")
    b(-13,53,-10,"chain"); b(13,53,-10,"chain")
    # Reactor hall and sealed bulkhead.
    f(-10,45,-42,10,45,-25,"polished_blackstone_bricks")
    f(-10,46,-42,-10,52,-25,"deepslate_bricks")
    f(10,46,-42,10,52,-25,"deepslate_bricks")
    f(-10,46,-42,10,52,-42,"deepslate_bricks")
    f(-10,52,-42,10,52,-25,"tuff_bricks")
    f(-10,46,-25,-5,51,-25,"deepslate_bricks")
    f(5,46,-25,10,51,-25,"deepslate_bricks")
    f(-4,46,-25,4,50,-25,"iron_block")
    # Reactor glass enclosure.
    f(-4,46,-38,4,50,-30,"tinted_glass")
    f(-3,46,-37,3,46,-31,"crying_obsidian")
    f(-2,47,-36,2,49,-32,"air")
    f(-1,46,-35,1,46,-33,"iron_block")
    b(0,47,-34,"sea_lantern")
    for x,z in [(-6,-39),(6,-39),(-6,-29),(6,-29)]:
      f(x,46,z,x,51,z,"polished_blackstone_bricks"); b(x,52,z,"redstone_lamp")
    # Three-lever panel: left ON, centre OFF, right ON.
    f(-5,45,-22,5,45,-20,"smooth_stone")
    for x in (-3,0,3): b(x,46,-21,"lever[face=floor,facing=north,powered=false]")
    b(-5,47,-21,"soul_lantern"); b(5,47,-21,"soul_lantern")
    # Two finale choices.
    f(-8,45,-40,-4,45,-36,"gold_block")
    f(4,45,-40,8,45,-36,"red_nether_bricks")
    b(-6,46,-38,"sea_lantern"); b(6,46,-38,"soul_lantern")
    for x,z in [(-16,-36),(16,-36),(-16,-16),(16,-16),(0,-40)]: b(x,53,z,"chain")
    # Exit arch.
    f(-4,64,-53,-3,68,-53,"polished_blackstone_bricks")
    f(3,64,-53,4,68,-53,"polished_blackstone_bricks")
    f(-3,68,-53,3,69,-53,"redstone_lamp")
    f(-2,64,-53,2,67,-53,"air")
    # Exterior light poles.
    for x,z in [(-8,28),(8,28),(-8,44),(8,44),(-28,0),(28,0),(-30,32),(30,32)]:
      f(x,64,z,x,67,z,"stripped_spruce_log"); b(x,68,z,"soul_lantern")
    # Irregular spruce forest.
    trees = [(-42,-43),(-32,-46),(-20,-43),(-8,-48),(12,-47),(27,-44),(42,-40),
      (-45,-25),(-38,-10),(-46,8),(-43,28),(-35,43),(-22,48),(19,47),(35,44),
      (46,24),(43,7),(46,-13),(34,13),(-31,8),(30,-23),(-28,-29),(24,25)]
    for i,(x,z) in enumerate(trees):
      h = 5 + i % 3
      f(x,64,z,x,64+h,z,"spruce_log[axis=y]")
      for dy,rad in ((h-2,2),(h-1,2),(h,1)):
        f(x-rad,64+dy,z-rad,x+rad,64+dy,z+rad,"spruce_leaves[persistent=true]")
    for x,z in [(-40,17),(-34,-2),(38,-18),(29,39),(-24,37),(42,33)]:
      f(x,64,z,x+3,64,z,"spruce_log[axis=x]")
      b(x+1,65,z+1,"cobweb")
    # Abandoned forest cabin and radio mast.
    f(-38,63,17,-30,63,25,"spruce_planks")
    f(-38,64,17,-38,68,25,"stripped_spruce_log")
    f(-30,64,17,-30,68,25,"stripped_spruce_log")
    f(-38,64,17,-30,68,17,"spruce_planks")
    f(-38,64,25,-30,68,25,"spruce_planks")
    f(-38,69,17,-30,69,25,"spruce_slab[type=top]")
    f(-35,64,25,-33,66,25,"air")
    b(-34,65,21,"barrel"); b(-32,65,19,"soul_lantern")
    f(-28,64,20,-28,74,20,"iron_bars")
    b(-28,75,20,"lightning_rod"); b(-28,67,20,"redstone_lamp")
    write(fn / "setup.mcfunction", s)

    write(fn / "load.mcfunction", [
      "scoreboard objectives add oz_state dummy",
      "scoreboard objectives add oz_logs dummy",
      "scoreboard objectives add oz_end dummy",
      "scoreboard players add #init oz_state 0",
      "scoreboard players add #core oz_state 0",
      "execute unless score #init oz_state matches 1 run function object_zero:setup",
      "scoreboard players set #init oz_state 1"
    ])
    write(fn / "join.mcfunction", [
      "tag @s add oz_ready","scoreboard players set @s oz_logs 0","scoreboard players set @s oz_end 0",
      "gamemode adventure @s","clear @s","give @s minecraft:torch 2","give @s minecraft:compass 1",
      "tp @s 0 64 48","title @s times 20 80 30",
      'title @s title {"text":"ОБЪЕКТ НУЛЬ","color":"dark_red","bold":true}',
      'title @s subtitle {"text":"Экспедиция началась. Не сходи с маршрута.","color":"gray"}',
      'tellraw @s {"text":"[РАДИО] Станция, ответьте... Приём? Ворота открыты. Внутри должны быть журналы смены.","color":"gray"}',
      'tellraw @s {"text":"ЦЕЛЬ: найди три записи в корпусе, затем спустись на технический уровень.","color":"gold"}'
    ])
    write(fn / "tick.mcfunction", [
      "execute as @a[tag=!oz_ready] run function object_zero:join",
      "execute as @a[x=-17,y=64,z=-14,dx=8,dy=7,dz=12,tag=!oz_log_archive] run function object_zero:story/log_archive",
      "execute as @a[x=7,y=64,z=-14,dx=9,dy=7,dz=12,tag=!oz_log_lab] run function object_zero:story/log_lab",
      "execute as @a[x=-2,y=64,z=6,dx=4,dy=7,dz=8,tag=!oz_log_security] run function object_zero:story/log_security",
      "execute as @a[scores={oz_logs=3..},tag=!oz_hatch_seen] run function object_zero:puzzles/open_hatch",
      "execute as @a[x=-16,y=45,z=-34,dx=8,dy=7,dz=7,tag=!oz_log_basement] run function object_zero:story/log_basement",
      "execute if score #core oz_state matches 0 if block -3 46 -21 minecraft:lever[face=floor,facing=north,powered=true] if block 0 46 -21 minecraft:lever[face=floor,facing=north,powered=false] if block 3 46 -21 minecraft:lever[face=floor,facing=north,powered=true] run function object_zero:puzzles/open_core",
      "execute as @a[x=-3,y=45,z=-37,dx=6,dy=7,dz=6,tag=!oz_heartbeat] run function object_zero:ambient/heartbeat",
      "execute as @a[x=-8,y=45,z=-40,dx=4,dy=3,dz=4,tag=!oz_ending] run function object_zero:endings/preserve",
      "execute as @a[x=4,y=45,z=-40,dx=4,dy=3,dz=4,tag=!oz_ending] run function object_zero:endings/shutdown"
    ])
    records = {
      "log_archive": [
        "tag @s add oz_log_archive","scoreboard players add @s oz_logs 1",
        'title @s actionbar {"text":"АРХИВ: запись 01/03","color":"gold"}',
        'tellraw @s {"text":"[ДНЕВНИК АРХИВА] 04:10. Внешняя связь пропала второй раз за неделю. На всех мониторах одна и та же пустая комната — хотя камеры смотрят в разные коридоры.","color":"gray"}',
        'tellraw @s {"text":"На полях: «Не отвечайте голосу из громкоговорителей. Он повторяет слова с задержкой».","color":"dark_gray"}'],
      "log_lab": [
        "tag @s add oz_log_lab","scoreboard players add @s oz_logs 1",
        'title @s actionbar {"text":"ЛАБОРАТОРИЯ: запись 02/03","color":"gold"}',
        'tellraw @s {"text":"[ОТЧЁТ ЛАБОРАТОРИИ] Эксперимент остановлен. Сигнал появляется в записях за несколько минут до того, как его слышит персонал.","color":"gray"}',
        'tellraw @s {"text":"Последняя строка: «В комнате наблюдения кто-то стоит спиной к стеклу. Камера показывает пустоту».","color":"dark_gray"}'],
      "log_security": [
        "tag @s add oz_log_security","scoreboard players add @s oz_logs 1",
        'title @s actionbar {"text":"ПОСТ ОХРАНЫ: запись 03/03","color":"gold"}',
        'tellraw @s {"text":"[ЖУРНАЛ ОХРАНЫ] Доступ к нижнему уровню закрыт. Для доступа нужно собрать три отчёта и проверить панель внизу.","color":"gray"}',
        'tellraw @s {"text":"Кодовая подсказка оставлена в журнале дежурного инженера. Не включайте все тумблеры сразу.","color":"dark_gray"}',
        'tellraw @s {"text":"Щёлкает реле. Где-то под полом открывается замок.","color":"dark_red"}'],
      "log_basement": [
        "tag @s add oz_log_basement",
        'title @s actionbar {"text":"ТЕХНИЧЕСКИЙ УРОВЕНЬ: запись 04","color":"gold"}',
        'tellraw @s {"text":"[ЗАПИСКА ИНЖЕНЕРА] Панель реактора: левый тумблер — ВКЛЮЧИТЬ, средний — ВЫКЛЮЧИТЬ, правый — ВКЛЮЧИТЬ.","color":"gray"}',
        'tellraw @s {"text":"Когда питание восстановится, не стой у стекла. Система наблюдения не рассчитана на присутствие человека.","color":"dark_gray"}']
    }
    for name, lines in records.items(): write(fn / "story" / f"{name}.mcfunction", lines)
    write(fn / "puzzles" / "open_hatch.mcfunction", [
      "fill -1 63 -1 1 63 1 air","tag @s add oz_hatch_seen",
      'tellraw @s {"text":"Замок щёлкнул. В центральном коридоре открылся спуск по лестнице.","color":"dark_red"}',
      "playsound minecraft:block.iron_trapdoor.open ambient @s ~ ~ ~ 0.9 0.7"])
    write(fn / "puzzles" / "open_core.mcfunction", [
      "scoreboard players set #core oz_state 1","fill -4 46 -25 4 50 -25 air",
      'title @a title {"text":"ПИТАНИЕ ВОССТАНОВЛЕНО","color":"dark_red","bold":true}',
      'title @a subtitle {"text":"За стеклом что-то изменилось.","color":"gray"}',
      "playsound minecraft:entity.warden.heartbeat ambient @a ~ ~ ~ 0.8 0.65",
      'tellraw @a {"text":"ПАНЕЛЬ: питание подано. Доступ к реакторному залу открыт. Решение за тобой.","color":"gold"}'])
    write(fn / "ambient" / "heartbeat.mcfunction", [
      "tag @s add oz_heartbeat","playsound minecraft:entity.warden.heartbeat ambient @s ~ ~ ~ 0.8 0.6",
      "playsound minecraft:ambient.cave ambient @s ~ ~ ~ 0.7 0.7",
      "effect give @s minecraft:darkness 2 0 true",
      'tellraw @s {"text":"За стеклом виден силуэт. Он не двигается. Но теперь ты уверен: раньше его там не было.","color":"dark_red"}'])
    write(fn / "endings" / "preserve.mcfunction", [
      "tag @s add oz_ending","scoreboard players set @s oz_end 1",
      'title @s title {"text":"СИГНАЛ СОХРАНЁН","color":"gold","bold":true}',
      'title @s subtitle {"text":"Ты оставил объект под наблюдением.","color":"gray"}',
      'tellraw @s {"text":"РАДИО: «Спасибо, что ответил. Теперь мы знаем, где ты».","color":"dark_red"}',
      "playsound minecraft:block.beacon.activate ambient @s ~ ~ ~ 0.8 0.8"])
    write(fn / "endings" / "shutdown.mcfunction", [
      "tag @s add oz_ending","scoreboard players set @s oz_end 2",
      'title @s title {"text":"ОБЪЕКТ ОТКЛЮЧЁН","color":"green","bold":true}',
      'title @s subtitle {"text":"Тишина. Впервые за много лет.","color":"gray"}',
      'tellraw @s {"text":"Система остановлена. На записи последнего сообщения слышен только обычный ветер.","color":"gray"}',
      "playsound minecraft:block.beacon.deactivate ambient @s ~ ~ ~ 0.8 0.8",
      "weather clear 999999","time set day"])
    write(pack / "data" / "minecraft" / "tags" / "function" / "load.json", ['{"values":["object_zero:load"]}'])
    write(pack / "data" / "minecraft" / "tags" / "function" / "tick.json", ['{"values":["object_zero:tick"]}'])

    (out / "README.txt").write_text(
      "ОБЪЕКТ НУЛЬ — Minecraft Java 26.3\\n\\nГотовое сохранение строится workflow из чистого мира 26.3.\\n"
      "Для ручной установки смотри docs/INSTALL.md. Сюжет — docs/STORY.md.\\n",encoding="utf-8")

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=Path("build/ObjectZero"))
    args=parser.parse_args()
    build(args.output)
    print(f"Generated datapack at {args.output}")
