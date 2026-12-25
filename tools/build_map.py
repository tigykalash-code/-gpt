#!/usr/bin/env python3
"""Generate the Infinite Library datapack for Minecraft Java 26.3."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def compact_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def sign_command(x: int, z: int, lines: list[str], rotation: int = 8) -> str:
    padded = (lines + [""] * 4)[:4]
    messages = []
    for line in padded:
        component = compact_json({"text": line, "color": "black"})
        escaped = component.replace("\\", "\\\\").replace("'", "\\'")
        messages.append("'" + escaped + "'")
    message_list = ",".join(messages)
    return (
        f"setblock {x} -59 {z} minecraft:dark_oak_sign[rotation={rotation}]"
        "{front_text:{messages:[" + message_list + '],color:"black",has_glowing_text:1b},'
        'back_text:{messages:[\'{"text":""}\',\'{"text":""}\',\'{"text":""}\',\'{"text":""}\'],'
        'color:"black",has_glowing_text:0b},is_waxed:1b}'
    )


def room_shell(x1: int, x2: int, z1: int, z2: int, open_west: bool, open_east: bool) -> list[str]:
    c = [
        f"fill {x1} -59 {z1} {x2} -46 {z2} air",
        f"fill {x1} -60 {z1} {x2} -60 {z2} polished_deepslate",
        f"fill {x1} -47 {z1} {x2} -47 {z2} dark_oak_planks",
        f"fill {x1} -59 {z1} {x2} -48 {z1} deepslate_bricks",
        f"fill {x1} -59 {z2} {x2} -48 {z2} deepslate_bricks",
        f"fill {x1} -59 {z1} {x1} -48 {z2} deepslate_bricks",
        f"fill {x2} -59 {z1} {x2} -48 {z2} deepslate_bricks",
    ]
    if open_west:
        c.append(f"fill {x1} -59 -2 {x1} -56 2 air")
    if open_east:
        c.append(f"fill {x2} -59 -2 {x2} -56 2 air")
    for x in (x1 + 2, x2 - 2):
        for z in (z1 + 2, z2 - 2):
            c.append(f"fill {x} -59 {z} {x} -48 {z} dark_oak_log")
    for x in range(x1 + 5, x2 - 4, 7):
        c.append(f"setblock {x} -48 0 lantern")
    c.extend([
        f"fill {x1 + 3} -60 0 {x2 - 3} -60 0 dark_oak_planks",
        f"fill {x1 + 3} -59 -14 {x2 - 3} -59 -14 bookshelf",
        f"fill {x1 + 3} -59 14 {x2 - 3} -59 14 bookshelf",
    ])
    return c


def corridor(x1: int, x2: int) -> list[str]:
    c = [
        f"fill {x1} -59 -4 {x2} -46 4 air",
        f"fill {x1} -60 -4 {x2} -60 4 polished_deepslate",
        f"fill {x1} -47 -4 {x2} -47 4 dark_oak_planks",
        f"fill {x1} -59 -4 {x2} -48 -4 deepslate_bricks",
        f"fill {x1} -59 4 {x2} -48 4 deepslate_bricks",
        f"fill {x1} -60 -1 {x2} -60 1 dark_oak_planks",
    ]
    for x in range(x1 + 3, x2, 5):
        c.append(f"setblock {x} -48 0 lantern")
    return c


def gate(x: int) -> list[str]:
    return [f"fill {x} -59 -2 {x} -56 2 polished_deepslate_bricks"]


def pedestal_lever(x: int, z: int) -> list[str]:
    return [
        f"setblock {x} -59 {z} polished_andesite",
        f"setblock {x} -58 {z} minecraft:lever[face=floor,facing=north,powered=false]",
    ]


def make_pack(output: Path) -> None:
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    def write(rel: str, content: str) -> None:
        path = output / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.rstrip() + "\n", encoding="utf-8")

    pack_meta = {
        "pack": {
            "description": "Бесконечная библиотека | Minecraft Java 26.3",
            "min_format": [121, 0],
            "max_format": [121, 0],
        }
    }
    write("pack.mcmeta", json.dumps(pack_meta, ensure_ascii=False, indent=2))
    write("data/minecraft/tags/function/load.json", compact_json({"values": ["library:load"]}))
    write("data/minecraft/tags/function/tick.json", compact_json({"values": ["library:tick"]}))

    write("data/library/function/load.mcfunction", "\n".join([
        "scoreboard objectives add lb_state dummy",
        "scoreboard objectives add lb_pages dummy",
        "scoreboard players add #built lb_state 0",
        "execute unless score #built lb_state matches 1 run function library:build/start",
    ]))

    start = [
        "scoreboard players set #built lb_state 1",
        "scoreboard players set #archive lb_state 0",
        "scoreboard players set #memory lb_state 0",
        "scoreboard players set #stacks lb_state 0",
        "scoreboard players set #clock lb_state 0",
        "scoreboard players set #ending lb_state 0",
        "scoreboard players set #secret_hint lb_state 0",
        "gamerule advance_time false",
        "gamerule advance_weather false",
        "gamerule spawn_mobs false",
        "gamerule spawn_monsters false",
        "gamerule keep_inventory true",
        "difficulty peaceful",
        "time set midnight",
        "weather clear",
        "setworldspawn 0 -59 0",
        "function library:build/atrium",
        "function library:build/archive",
        "function library:build/memories",
        "function library:build/stacks",
        "function library:build/observatory",
        "function library:build/garden",
        "function library:build/corridors",
    ]
    write("data/library/function/build/start.mcfunction", "\n".join(start))

    atrium = room_shell(-16, 16, -16, 16, False, True)
    atrium += [
        "fill -7 -59 -7 7 -59 7 red_carpet",
        "fill -1 -59 -15 1 -59 15 dark_oak_planks",
        "fill -5 -59 -5 5 -59 5 dark_oak_planks",
        "fill -13 -59 -12 -13 -55 -8 bookshelf",
        "fill 13 -59 -12 13 -55 -8 bookshelf",
        "fill -13 -59 8 -13 -55 12 bookshelf",
        "fill 13 -59 8 13 -55 12 bookshelf",
        "fill -3 -59 -2 3 -59 -2 chiseled_quartz_block",
        "setblock 0 -59 -3 lectern[facing=south,has_book=false]",
        "fill -1 -57 -10 1 -57 -10 sea_lantern",
        "setblock -12 -59 11 amethyst_block",
        "setblock 11 -59 -11 sea_lantern",
        sign_command(-10, 2, ["ЗАПИСКА 01", "Библиотека уже", "заметила тебя.", "— Ирис"]),
        sign_command(10, -10, ["ЗАПИСКА 02", "Здесь хранятся", "незаконченные", "моменты."]),
        sign_command(8, 11, ["ЗАПИСКА 03", "Ищи книгу", "без названия.", "— Ирис"]),
    ]
    write("data/library/function/build/atrium.mcfunction", "\n".join(atrium))

    archive = room_shell(46, 78, -16, 16, True, True)
    for x in (49, 53, 75):
        archive += [
            f"fill {x} -59 -11 {x} -55 -8 bookshelf",
            f"fill {x} -59 2 {x} -55 11 bookshelf",
        ]
    for x in (55, 63, 71):
        archive += pedestal_lever(x, -5)
    archive += [
        "setblock 48 -59 12 amethyst_block",
        sign_command(55, -8, ["ЛУНА", "Помнит ночь.", "Включи меня.", ""]),
        sign_command(63, -8, ["ПЕРО", "Помнит автора.", "Оставь в тени.", ""]),
        sign_command(71, -8, ["КЛЮЧ", "Помнит дверь.", "Включи меня.", ""]),
        sign_command(50, 13, ["ЗАПИСКА 04", "Зажги первую", "и последнюю", "память."]),
        sign_command(74, 13, ["ЗАПИСКА 05", "Пустая страница", "не означает, что", "тебе нечего сказать."]),
    ]
    write("data/library/function/build/archive.mcfunction", "\n".join(archive))

    memories = room_shell(91, 123, -16, 16, True, True)
    for x, glass in ((97, "blue_stained_glass"), (105, "orange_stained_glass"),
                     (113, "purple_stained_glass"), (121, "green_stained_glass")):
        memories += [
            f"fill {x} -59 -1 {x} -52 1 {glass}",
            f"setblock {x} -51 0 sea_lantern",
            *pedestal_lever(x, -6),
        ]
    memories += [
        "fill 94 -59 10 96 -59 12 purpur_block",
        sign_command(97, -9, ["НАЧАЛО", "Сначала тишина.", "Оставь выключенным.", ""]),
        sign_command(105, -9, ["ВСТРЕЧА", "Затем появляется", "другой голос.", "Включи."]),
        sign_command(113, -9, ["ОБЕЩАНИЕ", "Вспомни, что было", "сказано. Включи.", ""]),
        sign_command(121, -9, ["ПРОДОЛЖЕНИЕ", "Не торопись.", "Оставь выключенным.", ""]),
        sign_command(119, 13, ["ЗАПИСКА 06", "Встреча и обещание", "живут в середине", "воспоминания."]),
    ]
    write("data/library/function/build/memories.mcfunction", "\n".join(memories))

    stacks = room_shell(136, 172, -18, 18, True, True)
    for x in (140, 146, 152, 158, 164, 168):
        if x in (146, 158):
            stacks.append(f"fill {x} -59 -13 {x} -55 -4 bookshelf")
            stacks.append(f"fill {x} -59 3 {x} -55 14 bookshelf")
        else:
            stacks.append(f"fill {x} -59 -14 {x} -55 14 bookshelf")
    for x in (145, 154, 163):
        stacks += pedestal_lever(x, 11)
    stacks += [
        "setblock 141 -59 -12 amethyst_block",
        sign_command(145, 14, ["ПЕРВЫЙ РЯД", "Включи.", "Первый голос", "не врёт."]),
        sign_command(154, 14, ["ВТОРОЙ РЯД", "Повторяет чужое.", "Оставь", "выключенным."]),
        sign_command(163, 14, ["ТРЕТИЙ РЯД", "Включи.", "Он помнит", "продолжение."]),
        sign_command(139, -15, ["ЗАПИСКА 09", "Ответ приходит", "из первого и", "третьего ряда."]),
    ]
    write("data/library/function/build/stacks.mcfunction", "\n".join(stacks))

    observatory = room_shell(185, 217, -16, 16, True, True)
    observatory += [
        "fill 192 -59 -11 210 -59 -11 copper_block",
        "fill 192 -59 11 210 -59 11 copper_block",
        "fill 192 -59 -11 192 -59 11 copper_block",
        "fill 210 -59 -11 210 -59 11 copper_block",
        "fill 198 -59 -7 204 -59 7 amethyst_block",
        "fill 199 -58 -6 203 -58 6 purple_stained_glass",
    ]
    for x in (192, 200, 208, 214):
        observatory += pedestal_lever(x, 9)
    observatory += [
        "setblock 190 -59 -12 amethyst_block",
        sign_command(192, 12, ["ЛУЧ I", "Крайний свет.", "Включи.", ""]),
        sign_command(200, 12, ["ЛУЧ II", "Сохрани тишину.", "Выключен.", ""]),
        sign_command(208, 12, ["ЛУЧ III", "Сохрани тишину.", "Выключен.", ""]),
        sign_command(214, 12, ["ЛУЧ IV", "Крайний свет.", "Включи.", ""]),
        sign_command(202, -13, ["ЗАПИСКА 11", "Время не просит", "вернуть всё назад.", "Оно просит выбрать."]),
    ]
    write("data/library/function/build/observatory.mcfunction", "\n".join(observatory))

    garden = room_shell(230, 262, -16, 16, True, False)
    garden += [
        "fill 233 -59 -13 259 -59 13 moss_block",
        "fill 239 -59 -4 253 -59 4 water",
        "fill 241 -58 -2 251 -58 2 air",
        "fill 234 -59 -12 258 -59 -12 moss_carpet",
        "fill 234 -59 12 258 -59 12 moss_carpet",
        "fill 234 -59 -12 234 -59 12 azalea_leaves",
        "fill 258 -59 -12 258 -59 12 azalea_leaves",
        "setblock 246 -59 0 lectern[facing=south,has_book=false]",
        "setblock 238 -59 -7 polished_andesite",
        "setblock 254 -59 -7 polished_andesite",
        "setblock 246 -59 8 polished_andesite",
        "setblock 238 -58 -7 minecraft:stone_button[face=floor,facing=north,powered=false]",
        "setblock 254 -58 -7 minecraft:stone_button[face=floor,facing=north,powered=false]",
        "setblock 246 -58 8 minecraft:stone_button[face=floor,facing=north,powered=false]",
        "setblock 237 -55 -7 sea_lantern",
        "setblock 255 -55 -7 sea_lantern",
        "setblock 246 -55 9 sea_lantern",
        sign_command(238, -10, ["ПРОСНУТЬСЯ", "Вернуться домой", "и дописать свою", "историю."]),
        sign_command(254, -10, ["ХРАНИТЕЛЬ", "Остаться рядом", "с Ирис и помочь", "библиотеке."]),
        sign_command(246, 12, ["ПУСТАЯ СТРАНИЦА", "Найди четыре", "скрытых фрагмента", "и выбери сама."]),
        sign_command(247, -14, ["ПОСЛЕДНЯЯ ЗАПИСКА", "Ты не потерял", "последнюю страницу.", "Ты её не написал."]),
    ]
    write("data/library/function/build/garden.mcfunction", "\n".join(garden))

    corridors = []
    for x1, x2 in ((17, 45), (80, 90), (125, 135), (174, 184), (219, 229)):
        corridors += corridor(x1, x2)
    for x in (79, 124, 173, 218):
        corridors += gate(x)
    write("data/library/function/build/corridors.mcfunction", "\n".join(corridors))

    tick = [
        "execute as @a[tag=!lib_arrived] run gamemode adventure @s",
        "execute as @a[tag=!lib_arrived] run tp @s 0.5 -59 0.5",
        'execute as @a[tag=!lib_arrived] run title @s title {"text":"БЕСКОНЕЧНАЯ БИБЛИОТЕКА","color":"gold","bold":true}',
        'execute as @a[tag=!lib_arrived] run title @s subtitle {"text":"Книга без названия","color":"gray"}',
        "execute as @a[tag=!lib_arrived] run tag @s add lib_arrived",
        "execute as @a[x=-12,y=-59,z=11,distance=..2,tag=!lib_page_1] run function library:notes/page_1",
        "execute as @a[x=48,y=-59,z=12,distance=..2,tag=!lib_page_2] run function library:notes/page_2",
        "execute as @a[x=117,y=-59,z=12,distance=..2,tag=!lib_page_3] run function library:notes/page_3",
        "execute as @a[x=141,y=-59,z=-12,distance=..2,tag=!lib_page_4] run function library:notes/page_4",
        "execute unless score #archive lb_state matches 1 if block 55 -58 -5 minecraft:lever[face=floor,facing=north,powered=true] unless block 63 -58 -5 minecraft:lever[face=floor,facing=north,powered=true] if block 71 -58 -5 minecraft:lever[face=floor,facing=north,powered=true] run function library:puzzles/archive",
        "execute unless score #memory lb_state matches 1 unless block 97 -58 -6 minecraft:lever[face=floor,facing=north,powered=true] if block 105 -58 -6 minecraft:lever[face=floor,facing=north,powered=true] if block 113 -58 -6 minecraft:lever[face=floor,facing=north,powered=true] unless block 121 -58 -6 minecraft:lever[face=floor,facing=north,powered=true] run function library:puzzles/memories",
        "execute unless score #stacks lb_state matches 1 if block 145 -58 11 minecraft:lever[face=floor,facing=north,powered=true] unless block 154 -58 11 minecraft:lever[face=floor,facing=north,powered=true] if block 163 -58 11 minecraft:lever[face=floor,facing=north,powered=true] run function library:puzzles/stacks",
        "execute unless score #clock lb_state matches 1 if block 192 -58 9 minecraft:lever[face=floor,facing=north,powered=true] unless block 200 -58 9 minecraft:lever[face=floor,facing=north,powered=true] unless block 208 -58 9 minecraft:lever[face=floor,facing=north,powered=true] if block 214 -58 9 minecraft:lever[face=floor,facing=north,powered=true] run function library:puzzles/clock",
        "execute unless score #ending lb_state matches 1 if block 246 -58 8 minecraft:stone_button[face=floor,facing=north,powered=true] if entity @a[scores={lb_pages=4..}] run function library:endings/secret",
        "execute unless score #ending lb_state matches 1 if block 246 -58 8 minecraft:stone_button[face=floor,facing=north,powered=true] unless entity @a[scores={lb_pages=4..}] unless score #secret_hint lb_state matches 1 run function library:endings/locked",
        "execute unless score #ending lb_state matches 1 if block 238 -58 -7 minecraft:stone_button[face=floor,facing=north,powered=true] run function library:endings/wake",
        "execute unless score #ending lb_state matches 1 if block 254 -58 -7 minecraft:stone_button[face=floor,facing=north,powered=true] run function library:endings/keeper",
    ]
    write("data/library/function/tick.mcfunction", "\n".join(tick))

    puzzle_functions = {
        "archive": [
            "scoreboard players set #archive lb_state 1",
            "fill 79 -59 -2 79 -56 2 air",
            'title @a title {"text":"АРХИВ ОТКРЫТ","color":"gold"}',
            'tellraw @a {"text":"Где-то между полками щёлкнул замок. Путь дальше открыт.","color":"gray"}',
            "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 0.7 1.15",
        ],
        "memories": [
            "scoreboard players set #memory lb_state 1",
            "fill 124 -59 -2 124 -56 2 air",
            'title @a title {"text":"ВОСПОМИНАНИЕ ВОССТАНОВЛЕНО","color":"aqua"}',
            'tellraw @a {"text":"Четыре огня сложились в одно воспоминание. Проход открыт.","color":"gray"}',
            "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 0.7 1.25",
        ],
        "stacks": [
            "scoreboard players set #stacks lb_state 1",
            "fill 173 -59 -2 173 -56 2 air",
            'title @a title {"text":"ТИШИНА ОТВЕТИЛА","color":"light_purple"}',
            'tellraw @a {"text":"Первый и третий голоса совпали. Коридор больше не повторяется.","color":"gray"}',
            "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 0.7 0.9",
        ],
        "clock": [
            "scoreboard players set #clock lb_state 1",
            "fill 218 -59 -2 218 -56 2 air",
            'title @a title {"text":"ВРЕМЯ ВСПОМНИЛО ПУТЬ","color":"gold"}',
            'tellraw @a {"text":"Крайние лучи загорелись. Впереди — последняя страница.","color":"gray"}',
            "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 0.7 1.4",
        ],
    }
    for name, commands in puzzle_functions.items():
        write(f"data/library/function/puzzles/{name}.mcfunction", "\n".join(commands))

    note_functions = {
        "page_1": "Не всё, что забыто, потеряно. Некоторые вещи ждут, пока о них снова вспомнят.",
        "page_2": "Я записывал идеи на полях тетради. Потом решил, что они слишком странные.",
        "page_3": "У каждой истории есть читатель. Но ей нужен и тот, кто решится её написать.",
        "page_4": "Я больше не ищу идеальное начало. Я хочу написать следующее предложение.",
    }
    for idx, message in enumerate(note_functions.values(), start=1):
        write(f"data/library/function/notes/page_{idx}.mcfunction", "\n".join([
            f"tag @s add lib_page_{idx}",
            "scoreboard players add @s lb_pages 1",
            f"tellraw @s {compact_json({'text': 'Найден фрагмент истории: ' + message, 'color': 'light_purple'})}",
            "playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 0.5 1.3",
        ]))

    ending_functions = {
        "wake": [
            "scoreboard players set #ending lb_state 1",
            'title @a title {"text":"ПРОБУЖДЕНИЕ","color":"gold","bold":true}',
            'title @a subtitle {"text":"Пустая страница — место, с которого можно начать.","color":"white"}',
            'tellraw @a {"text":"Миша возвращается домой. Утренний свет ложится на раскрытую тетрадь. Теперь он знает, с чего начать.","color":"gold"}',
            "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 0.8 1.2",
        ],
        "keeper": [
            "scoreboard players set #ending lb_state 1",
            'title @a title {"text":"ХРАНИТЕЛЬ БИБЛИОТЕКИ","color":"aqua","bold":true}',
            'title @a subtitle {"text":"Некоторые истории становятся местом, куда можно вернуться.","color":"white"}',
            'tellraw @a {"text":"Миша остаётся рядом с Ирис и помогает восстановить каталог. Теперь библиотека открыта для новых читателей.","color":"aqua"}',
            "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 0.8 0.9",
        ],
        "secret": [
            "scoreboard players set #ending lb_state 1",
            'title @a title {"text":"ПУСТАЯ СТРАНИЦА","color":"light_purple","bold":true}',
            'title @a subtitle {"text":"Истории не обязательно знать конец.","color":"white"}',
            'tellraw @a {"text":"Собрав четыре фрагмента, Миша понимает: он может продолжить историю позже. Книга остаётся открытой.","color":"light_purple"}',
            "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 0.8 1.5",
        ],
        "locked": [
            "scoreboard players set #secret_hint lb_state 1",
            'tellraw @a {"text":"На странице не хватает четырёх фрагментов. Вспомни боковые ниши предыдущих залов.","color":"gray"}',
        ],
    }
    for name, commands in ending_functions.items():
        write(f"data/library/function/endings/{name}.mcfunction", "\n".join(commands))

    # A small manifest makes the pack easy to identify in generated artifacts.
    write("INFINITE_LIBRARY.txt", "Бесконечная библиотека — datapack для Minecraft Java 26.3\nData pack version: 121.0\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("dist/datapack"))
    args = parser.parse_args()
    make_pack(args.output.resolve())
    print(f"Datapack generated: {args.output.resolve()}")


if __name__ == "__main__":
    main()
