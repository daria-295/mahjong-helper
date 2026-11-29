from .hand import Hand
from .tiles import Tile
from .meld import MeldType
from .shanten import calculate_chiitoitsu_shanten,calculate_kokushi_shanten,calculate_groups,calculate_shanten

from functools import lru_cache

def get_hand_tiles(hand: Hand) -> list[Tile]:
    tiles = []

    for tile in Tile:
        tiles.extend(
            [tile] * hand.get_count_of_a_tile(tile)
        )

    for meld in hand.melds:
        tiles.extend(meld.tiles)

    return tiles

def analyze_route(
    name: str,
    tiles: list[Tile],
    allowed_tiles: set[Tile],
    melds: list,
    suit: str | None = None,
) -> dict | None:

    fixed_off_route = sum(
        tile not in allowed_tiles
        for meld in melds
        for tile in meld.tiles
    )

    if fixed_off_route:
        return None

    off_route = sum(
        tile not in allowed_tiles
        for tile in tiles
    )

    total = len(tiles)

    return {
        "name": name,
        "suit": suit,
        "off_route_tiles": off_route,
        "fixed_off_route_tiles": fixed_off_route,
        "estimated_discard_cost": off_route,
        "compatibility": (
            (total - off_route) / total if total else 0
        ),
    }

def analyze_yaku_routes(hand: Hand) -> list[dict]:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    hand.validate_hand_size(is_drawn=False)

    tiles = get_hand_tiles(hand)

    routes = []

    tanyao_tiles = {
        tile for tile in Tile
        if tile.value < 27
        and 2 <= tile.value % 9 + 1 <= 8
    }

    route = analyze_route(
        "Tanyao", tiles, tanyao_tiles, hand.melds
    )

    if route:
        routes.append(route)

    suits = {
        "Manzu": range(0, 9),
        "Pinzu": range(9, 18),
        "Souzu": range(18, 27),
    }

    for suit_name, indices in suits.items():

        suit_tiles = {
            tile for tile in Tile
            if tile.value in indices
        }

        honitsu_tiles = suit_tiles | {
            tile for tile in Tile
            if tile.value >= 27
        }

        route = analyze_route(
            "Honitsu",
            tiles,
            honitsu_tiles,
            hand.melds,
            suit_name,
        )

        if route:
            routes.append(route)

        route = analyze_route(
            "Chinitsu",
            tiles,
            suit_tiles,
            hand.melds,
            suit_name,
        )

        if route:
            routes.append(route)

    terminal_honour_tiles = {
        tile for tile in Tile
        if tile.value >= 27 or tile.value % 9 in (0, 8)
    }

    route = analyze_route(
        "Honroutou",
        tiles,
        terminal_honour_tiles,
        hand.melds,
    )

    if route:
        routes.append(route)

    if not any(
        meld.meld_type == MeldType.CHI
        for meld in hand.melds
    ):
        pair_types = sum(
            hand.get_count_of_a_tile(tile) >= 2
            for tile in Tile
        )

        triplet_types = sum(
            hand.get_count_of_a_tile(tile) >= 3
            for tile in Tile
        )

        routes.append({
            "name": "Toitoi",
            "suit": None,
            "off_route_tiles": 0,
            "fixed_off_route_tiles": 0,
            "estimated_discard_cost": 0,
            "compatibility": 1.0,
            "pair_types": pair_types,
            "triplet_types": triplet_types,
        })


    if not hand.melds:
        routes.append({
            "name": "Chiitoitsu",
            "suit": None,
            "shanten": calculate_chiitoitsu_shanten(hand),
        })

        routes.append({
            "name": "Kokushi Musou",
            "suit": None,
            "shanten": calculate_kokushi_shanten(hand),
        })

    routes.sort(
        key=lambda route: (
            route.get("estimated_discard_cost", 0),
            route.get("shanten", 99),
            -route.get("compatibility", 0),
        )
    )

    return routes

def calculate_route_shanten(
    hand: Hand,
    allowed_tiles: set[Tile],
) -> int:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    meld_count = len(hand.melds)
    expected_size = 13 - (3 * meld_count)

    if hand.get_total_tiles() != expected_size:
        raise ValueError("Strategy Shanten requires a 13-tile hand")

    for meld in hand.melds:
        if any(tile not in allowed_tiles for tile in meld.tiles):
            return 99

    tile_counts = hand.get_hand()
    allowed_counts = [0] * len(tile_counts)
    off_route = 0

    for tile in Tile:
        count = tile_counts[tile.value]

        if tile in allowed_tiles:
            allowed_counts[tile.value] = count
        else:
            off_route += count

    groupings = calculate_groups(allowed_counts)
    best_shanten = 99

    for melds, taatsu, pairs in groupings:
        total_melds = melds + meld_count

        if total_melds > 4:
            continue

        effective_taatsu = taatsu + max(0, pairs - 1)
        available_slots = 4 - total_melds
        useful_taatsu = min(effective_taatsu, available_slots)

        has_pair = int(pairs > 0)

        shanten = (8- (2 * total_melds)- useful_taatsu- has_pair+ off_route)

        best_shanten = min(best_shanten, shanten)

    return best_shanten

def calculate_tanyao_shanten(hand: Hand) -> int:
    allowed_tiles = {
        tile for tile in Tile
        if tile.value < 27
        and 2 <= tile.value % 9 + 1 <= 8
    }

    return calculate_route_shanten(hand, allowed_tiles)

def get_suit_tiles(suit: str) -> set[Tile]:
    suit_ranges = {
        "Manzu": range(0, 9),
        "Pinzu": range(9, 18),
        "Souzu": range(18, 27),
    }

    if suit not in suit_ranges:
        raise ValueError("suit must be Manzu, Pinzu or Souzu")

    return {
        tile for tile in Tile
        if tile.value in suit_ranges[suit]
    }

def calculate_honitsu_shanten(hand: Hand, suit: str) -> int:
    allowed_tiles = get_suit_tiles(suit) | {
        tile for tile in Tile if tile.value >= 27
    }

    return calculate_route_shanten(hand, allowed_tiles)

def calculate_chinitsu_shanten(hand: Hand, suit: str) -> int:
    allowed_tiles = get_suit_tiles(suit)

    return calculate_route_shanten(hand, allowed_tiles)

def calculate_honroutou_shanten(hand: Hand) -> int:
    allowed_tiles = {
        tile for tile in Tile
        if tile.value >= 27 or tile.value % 9 in (0, 8)
    }

    return calculate_route_shanten(hand, allowed_tiles)

def calculate_toitoi_shanten(hand: Hand) -> int:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    meld_count = len(hand.melds)
    expected_size = 13 - (3 * meld_count)

    if hand.get_total_tiles() != expected_size:
        raise ValueError("Toitoi Shanten requires a 13-tile hand")

    if any(meld.meld_type == MeldType.CHI for meld in hand.melds):
        return 99

    counts = hand.get_hand()
    best_shanten = 99

    def recurse(index, melds, pairs):
        nonlocal best_shanten

        while index < len(counts) and counts[index] == 0:
            index += 1

        if index == len(counts):
            total_melds = melds + meld_count

            if total_melds > 4:
                return

            useful_taatsu = min(
                max(0, pairs - 1),
                4 - total_melds,
            )

            has_pair = int(pairs > 0)

            shanten = (8- (2 * total_melds)- useful_taatsu- has_pair)

            best_shanten = min(best_shanten, shanten)
            return

        # trying a triplet
        if counts[index] >= 3:
            counts[index] -= 3
            recurse(index, melds + 1, pairs)
            counts[index] += 3

        # trying a pair
        if counts[index] >= 2:
            counts[index] -= 2
            recurse(index, melds, pairs + 1)
            counts[index] += 2

        # leave one tile unused
        counts[index] -= 1
        recurse(index, melds, pairs)
        counts[index] += 1

    recurse(0, 0, 0)

    return best_shanten

def calculate_terminal_yaku_shanten(
    hand: Hand,
    allow_honours: bool,
) -> int:

    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    meld_count = len(hand.melds)
    expected_size = 13 - (3 * meld_count)

    if hand.get_total_tiles() != expected_size:
        raise ValueError("Strategy Shanten requires a 13-tile hand")

    def is_terminal_or_honour(tile):
        return (
            tile.value >= 27
            or tile.value % 9 in (0, 8)
        )

    for meld in hand.melds:
        if not allow_honours and any(
            tile.value >= 27 for tile in meld.tiles
        ):
            return 99

        if meld.meld_type == MeldType.CHI:
            indices = sorted(tile.value for tile in meld.tiles)

            valid_sequence = (
                indices[0] % 9 in (0, 6)
                and indices[1] == indices[0] + 1
                and indices[2] == indices[0] + 2
            )

            if not valid_sequence:
                return 99

        elif not all(
            is_terminal_or_honour(tile)
            for tile in meld.tiles
        ):
            return 99

    counts = hand.get_hand()
    off_route = 0

    allowed_indices = set()

    for suit_start in (0, 9, 18):
        allowed_indices.update({
            suit_start,
            suit_start + 1,
            suit_start + 2,
            suit_start + 6,
            suit_start + 7,
            suit_start + 8,
        })

    if allow_honours:
        allowed_indices.update(range(27, 34))

    for tile in Tile:
        if tile.value not in allowed_indices:
            off_route += counts[tile.value]
            counts[tile.value] = 0

    valid_sequences = []

    for suit_start in (0, 9, 18):
        valid_sequences.append(
            (suit_start, suit_start + 1, suit_start + 2)
        )
        valid_sequences.append(
            (suit_start + 6, suit_start + 7, suit_start + 8)
        )

    valid_taatsu = set()

    for sequence in valid_sequences:
        for first in range(3):
            for second in range(first + 1, 3):
                valid_taatsu.add(
                    tuple(sorted((
                        sequence[first],
                        sequence[second],
                    )))
                )

    @lru_cache(maxsize=None)
    def recurse(state, melds, taatsu, pairs):
        state = list(state)

        index = next((i for i, count in enumerate(state) if count),None,)

        if index is None:
            total_melds = melds + meld_count

            if total_melds > 4:
                return 99

            useful_taatsu = min(
                taatsu + max(0, pairs - 1),
                4 - total_melds,
            )

            return (8- (2 * total_melds)- useful_taatsu- int(pairs > 0)+ off_route)

        best = 99

        # leave one tile unused
        state[index] -= 1
        best = min(
            best,
            recurse(tuple(state), melds, taatsu, pairs),
        )
        state[index] += 1

        # triplet
        if state[index] >= 3 and is_terminal_or_honour(
            Tile(index)
        ):
            state[index] -= 3
            best = min(best,recurse(tuple(state), melds + 1, taatsu, pairs),)
            state[index] += 3

        # pair
        if state[index] >= 2 and is_terminal_or_honour(
            Tile(index)
        ):
            state[index] -= 2
            best = min( best,recurse(tuple(state), melds, taatsu, pairs + 1),)
            state[index] += 2

        # qualifying sequence
        for sequence in valid_sequences:
            if index == sequence[0] and all(
                state[tile] > 0 for tile in sequence
            ):
                for tile in sequence:
                    state[tile] -= 1

                best = min(
                    best,
                    recurse(tuple(state), melds + 1, taatsu, pairs),
                )

                for tile in sequence:
                    state[tile] += 1

        # qualifying incomplete sequence.
        for first, second in valid_taatsu:
            if index == first and state[first] and state[second]:
                state[first] -= 1
                state[second] -= 1

                best = min(best,recurse(tuple(state), melds, taatsu + 1, pairs))

                state[first] += 1
                state[second] += 1

        return best

    return recurse(tuple(counts), 0, 0, 0)

def calculate_chanta_shanten(hand: Hand) -> int:
    return calculate_terminal_yaku_shanten(hand,allow_honours=True,)

def calculate_junchan_shanten(hand: Hand) -> int:
    return calculate_terminal_yaku_shanten(hand,allow_honours=False)

def count_duplicate_sequence_pairs(hand: Hand) -> int:
    counts = tuple(hand.get_hand())

    sequences = []

    for suit_start in (0, 9, 18):
        for offset in range(7):
            start = suit_start + offset
            sequences.append((start, start + 1, start + 2))

    @lru_cache(maxsize=None)
    def recurse(index, state):
        if index == len(sequences):
            return 0

        best = recurse(index + 1, state)

        sequence = sequences[index]
        maximum = min(state[tile] // 2 for tile in sequence)

        for copies in range(1, maximum + 1):
            updated = list(state)

            for tile in sequence:
                updated[tile] -= copies * 2

            best = max(
                best,
                copies + recurse(index + 1, tuple(updated)),
            )

        return best

    return recurse(0, counts)

def calculate_iipeikou_shanten(hand: Hand) -> int:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if hand.melds:
        return 99

    hand.validate_hand_size(is_drawn=False)

    base_shanten = calculate_shanten(hand)
    duplicate_pairs = count_duplicate_sequence_pairs(hand)

    return base_shanten + max(0, 1 - duplicate_pairs)

def calculate_ryanpeikou_shanten(hand: Hand) -> int:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if hand.melds:
        return 99

    hand.validate_hand_size(is_drawn=False)

    base_shanten = calculate_shanten(hand)
    duplicate_pairs = count_duplicate_sequence_pairs(hand)

    return base_shanten + max(0, 2 - duplicate_pairs)

def calculate_pinfu_shanten(
    hand: Hand,
    seat_wind: Tile | None = None,
    round_wind: Tile | None = None,
) -> int:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if hand.melds:
        return 99

    hand.validate_hand_size(is_drawn=False)

    value_tiles = {Tile.WHITE,Tile.GREEN,Tile.RED,}

    if seat_wind is not None:
        value_tiles.add(seat_wind)

    if round_wind is not None:
        value_tiles.add(round_wind)

    counts = hand.get_hand()

    triplet_penalty = sum(count // 3 for count in counts)
    value_pair_penalty = sum(counts[tile.value] >= 2 for tile in value_tiles)

    return (calculate_shanten(hand)+ triplet_penalty+ value_pair_penalty)

def validate_strategy_hand(hand: Hand):
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    expected_size = 13 - (3 * len(hand.melds))

    if hand.get_total_tiles() != expected_size:
        raise ValueError(
            f"Hand must contain {expected_size} concealed tiles"
        )

def get_sequence_progress(
    hand: Hand,
    sequence: tuple[int, int, int],
) -> int:
    # check declared Chi melds first
    for meld in hand.melds:
        if meld.meld_type == MeldType.CHI:
            if tuple(sorted(int(tile) for tile in meld.tiles)) == sequence:
                return 1

    counts = hand.get_hand()

    if all(counts[index] > 0 for index in sequence):
        return 1

    return 0

def get_triplet_progress(hand: Hand, tiles: tuple[int, int, int]) -> int:
    for meld in hand.melds:
        if meld.meld_type in (MeldType.PON, MeldType.KAN):
            if all(int(tile) == tiles[0] for tile in meld.tiles):
                return 1

    counts = hand.get_hand()

    if counts[tiles[0]] >= 3:
        return 1

    return 0

def calculate_sanshoku_doujun_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    base_shanten = calculate_shanten(hand)
    best_shanten = 99

    for rank in range(7):
        progress = 0

        for suit_start in (0, 9, 18):
            sequence = (
                suit_start + rank,
                suit_start + rank + 1,
                suit_start + rank + 2,
            )

            progress += get_sequence_progress(hand, sequence)

        missing = 3 - progress

        best_shanten = min(
            best_shanten,
            base_shanten + missing,
        )

    return best_shanten

def calculate_ittsu_shanten(
    hand: Hand,
    suit: str | None = None,
) -> int:
    validate_strategy_hand(hand)

    if suit is not None:
        suit_tiles = get_suit_tiles(suit)
        suit_start = min(tile.value for tile in suit_tiles)
        suit_starts = [suit_start]
    else:
        suit_starts = [0, 9, 18]

    base_shanten = calculate_shanten(hand)
    best_shanten = 99

    for suit_start in suit_starts:
        progress = 0

        for offset in (0, 3, 6):
            sequence = (
                suit_start + offset,
                suit_start + offset + 1,
                suit_start + offset + 2,
            )

            progress += get_sequence_progress(hand, sequence)

        missing = 3 - progress

        best_shanten = min(
            best_shanten,
            base_shanten + missing,
        )

    return best_shanten

def calculate_sanshoku_doukou_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    base_shanten = calculate_shanten(hand)
    best_shanten = 99

    for rank in range(9):
        progress = 0

        for suit_start in (0, 9, 18):
            tile_index = suit_start + rank

            progress += get_triplet_progress(
                hand,
                (tile_index, tile_index, tile_index),
            )

        missing = 3 - progress

        best_shanten = min(
            best_shanten,
            base_shanten + missing,
        )

    return best_shanten

def calculate_sanankou_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    concealed_triplets = sum(
        count // 3 for count in hand.get_hand()
    )

    # closed declared Kans count as concealed triplets
    concealed_triplets += sum(
        meld.meld_type == MeldType.KAN and not meld.is_open
        for meld in hand.melds
    )

    base_shanten = calculate_shanten(hand)
    missing = max(0, 3 - concealed_triplets)

    return base_shanten + missing

def calculate_sankantsu_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    declared_kans = sum(
        meld.meld_type == MeldType.KAN
        for meld in hand.melds
    )

    concealed_quads = sum(
        count == 4 for count in hand.get_hand()
    )

    potential_kans = declared_kans + concealed_quads
    missing = max(0, 3 - potential_kans)

    base_shanten = calculate_shanten(hand)

    return base_shanten + missing

def get_value_honour_triplet_count(
    hand: Hand,
    seat_wind: Tile | None = None,
    round_wind: Tile | None = None,
) -> int:
    value_tiles = {Tile.WHITE, Tile.GREEN, Tile.RED}

    if seat_wind is not None:
        if seat_wind not in {
            Tile.EAST, Tile.SOUTH, Tile.WEST, Tile.NORTH
        }:
            raise ValueError("seat_wind must be a wind tile")
        value_tiles.add(seat_wind)

    if round_wind is not None:
        if round_wind not in {
            Tile.EAST, Tile.SOUTH, Tile.WEST, Tile.NORTH
        }:
            raise ValueError("round_wind must be a wind tile")
        value_tiles.add(round_wind)

    counts = hand.get_hand()
    triplets = set()

    for tile in value_tiles:
        if counts[tile.value] >= 3:
            triplets.add(tile)

    for meld in hand.melds:
        if meld.meld_type in (MeldType.PON, MeldType.KAN):
            tile = meld.tiles[0]

            if tile in value_tiles:
                triplets.add(tile)

    return len(triplets)

def calculate_yakuhai_shanten(
    hand: Hand,
    seat_wind: Tile | None = None,
    round_wind: Tile | None = None,
) -> int:
    validate_strategy_hand(hand)

    base_shanten = calculate_shanten(hand)

    triplets = get_value_honour_triplet_count(
        hand,
        seat_wind,
        round_wind,
    )

    missing = max(0, 1 - triplets)

    return base_shanten + missing

def calculate_shousangen_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    dragons = (Tile.WHITE, Tile.GREEN, Tile.RED)
    counts = hand.get_hand()

    triplet_dragons = set()
    pair_dragons = set()

    for dragon in dragons:
        if counts[dragon.value] >= 3:
            triplet_dragons.add(dragon)
        elif counts[dragon.value] == 2:
            pair_dragons.add(dragon)

    for meld in hand.melds:
        if meld.meld_type in (MeldType.PON, MeldType.KAN):
            dragon = meld.tiles[0]

            if dragon in dragons:
                triplet_dragons.add(dragon)

    best_progress = 0

    for pair_dragon in dragons:
        if pair_dragon not in pair_dragons:
            continue

        progress = (
            len(triplet_dragons - {pair_dragon}) + 1
        )

        best_progress = max(best_progress, progress)

    missing = 3 - best_progress

    return calculate_shanten(hand) + missing

def calculate_riichi_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    if hand.is_open:
        return 99

    return calculate_shanten(hand)

def calculate_double_riichi_shanten(
    hand: Hand,
    first_turn_riichi_available: bool = False,
) -> int:
    #Estimate readiness for Double Riichi.
    validate_strategy_hand(hand)

    if hand.is_open or not first_turn_riichi_available:
        return 99

    return calculate_shanten(hand)

def calculate_ippatsu_shanten(
    hand: Hand,
    riichi_declared: bool = False,
    ippatsu_available: bool = False,
) -> int:
    validate_strategy_hand(hand)

    if hand.is_open:
        return 99

    if not riichi_declared or not ippatsu_available:
        return 99

    return calculate_shanten(hand)

def calculate_menzen_tsumo_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    if hand.is_open:
        return 99

    return calculate_shanten(hand)

def calculate_rinshan_kaihou_shanten(
    hand: Hand,
    rinshan_available: bool = False,
) -> int:
    validate_strategy_hand(hand)

    if not rinshan_available:
        return 99

    return calculate_shanten(hand)

def calculate_chankan_shanten(
    hand: Hand,
    chankan_available: bool = False,
) -> int:
    validate_strategy_hand(hand)

    if not chankan_available:
        return 99

    return calculate_shanten(hand)

def calculate_haitei_shanten(
    hand: Hand,
    haitei_available: bool = False,
) -> int:
    validate_strategy_hand(hand)

    if not haitei_available:
        return 99

    return calculate_shanten(hand)

def calculate_houtei_shanten(
    hand: Hand,
    houtei_available: bool = False,
) -> int:
    validate_strategy_hand(hand)

    if not houtei_available:
        return 99

    return calculate_shanten(hand)

def calculate_chiitoitsu_route_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    if hand.melds:
        return 99

    return calculate_chiitoitsu_shanten(hand)

def calculate_kokushi_route_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    if hand.melds:
        return 99

    return calculate_kokushi_shanten(hand)

def calculate_special_hand_shanten(hand: Hand) -> int:
    chiitoitsu = calculate_chiitoitsu_route_shanten(hand)
    kokushi = calculate_kokushi_route_shanten(hand)

    return min(chiitoitsu, kokushi)

def get_best_special_hand_routes(hand: Hand) -> list[str]:
    chiitoitsu = calculate_chiitoitsu_route_shanten(hand)
    kokushi = calculate_kokushi_route_shanten(hand)

    best_shanten = min(chiitoitsu, kokushi)

    if best_shanten == 99:
        return []

    routes = []

    if chiitoitsu == best_shanten:
        routes.append("chiitoitsu")

    if kokushi == best_shanten:
        routes.append("kokushi")

    return routes

def analyze_special_hand_routes(hand: Hand) -> dict:
    chiitoitsu = calculate_chiitoitsu_route_shanten(hand)
    kokushi = calculate_kokushi_route_shanten(hand)

    return {
        "chiitoitsu": chiitoitsu,
        "kokushi": kokushi,
        "best_shanten": min(chiitoitsu, kokushi),
        "best_routes": get_best_special_hand_routes(hand),
    }

def calculate_suuankou_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    if hand.is_open:
        return 99

    triplets = sum(count // 3 for count in hand.concealed_tiles)
    pairs = sum(count == 2 for count in hand.concealed_tiles)

    for meld in hand.melds:
        if not meld.is_open and len(set(meld.tiles)) == 1:
            triplets += 1

    base_shanten = calculate_shanten(hand)

    if triplets >= 4:
        return base_shanten

    route_deficit = max(0, 4 - triplets - pairs)

    return max(base_shanten, route_deficit)

def calculate_suukantsu_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    kan_count = sum(len(meld.tiles) == 4 for meld in hand.melds)
    base_shanten = calculate_shanten(hand)

    if kan_count >= 4:
        return base_shanten

    return max(base_shanten, 4 - kan_count)

def calculate_ryuuiisou_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    green_tiles = {
        Tile.S2,
        Tile.S3,
        Tile.S4,
        Tile.S6,
        Tile.S8,
        Tile.GREEN,
    }

    off_route_tiles = 0

    for tile in Tile:
        if tile not in green_tiles:
            off_route_tiles += hand.concealed_tiles[tile.value]

    for meld in hand.melds:
        off_route_tiles += sum(
            tile not in green_tiles for tile in meld.tiles
        )

    return calculate_shanten(hand) + off_route_tiles

def calculate_chuuren_poutou_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    if hand.melds:
        return 99

    suit_indices = {
        index // 9
        for index, count in enumerate(hand.concealed_tiles[:27])
        if count > 0
    }

    if len(suit_indices) != 1:
        return 99

    if any(hand.concealed_tiles[index] for index in range(27, 34)):
        return 99

    suit = next(iter(suit_indices))
    start = suit * 9

    required_counts = [3, 1, 1, 1, 1, 1, 1, 1, 3]

    missing_tiles = sum(
        max(
            0,
            required - hand.concealed_tiles[start + offset]
        )
        for offset, required in enumerate(required_counts)
    )

    base_shanten = calculate_shanten(hand)

    return max(base_shanten, missing_tiles - 1)

def calculate_daisangen_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    dragons = {
        Tile.WHITE,
        Tile.GREEN,
        Tile.RED,
    }

    triplets = 0
    pairs = 0

    for dragon in dragons:
        count = hand.concealed_tiles[dragon.value]

        triplets += count // 3
        pairs += count == 2

    for meld in hand.melds:
        if (
            len(set(meld.tiles)) == 1
            and meld.tiles[0] in dragons
        ):
            triplets += 1

    base_shanten = calculate_shanten(hand)

    if triplets >= 3:
        return base_shanten

    route_deficit = max(0, 3 - triplets - pairs)

    return max(base_shanten, route_deficit)

def calculate_shousuushi_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    winds = {
        Tile.EAST,
        Tile.SOUTH,
        Tile.WEST,
        Tile.NORTH,
    }

    triplets = 0
    pairs = 0

    for wind in winds:
        count = hand.concealed_tiles[wind.value]
        triplets += count // 3
        pairs += count == 2

    for meld in hand.melds:
        if (
            len(set(meld.tiles)) == 1
            and meld.tiles[0] in winds
        ):
            triplets += 1

    base_shanten = calculate_shanten(hand)

    triplet_deficit = max(0, 3 - triplets)
    pair_deficit = 1 if pairs == 0 else 0

    return max(
        base_shanten,
        triplet_deficit + pair_deficit,
    )

def calculate_daisuushi_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    winds = {
        Tile.EAST,
        Tile.SOUTH,
        Tile.WEST,
        Tile.NORTH,
    }

    triplets = sum(
        hand.concealed_tiles[wind.value] // 3
        for wind in winds
    )

    for meld in hand.melds:
        if (
            len(set(meld.tiles)) == 1
            and meld.tiles[0] in winds
        ):
            triplets += 1

    base_shanten = calculate_shanten(hand)
    triplet_deficit = max(0, 4 - triplets)

    return max(base_shanten, triplet_deficit)

def calculate_tsuuiisou_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    off_route_tiles = sum(
        hand.concealed_tiles[index]
        for index in range(27)
    )

    for meld in hand.melds:
        off_route_tiles += sum(
            tile.value < 27
            for tile in meld.tiles
        )

    return calculate_shanten(hand) + off_route_tiles

def calculate_chinroutou_shanten(hand: Hand) -> int:
    validate_strategy_hand(hand)

    terminals = {
        Tile.M1, Tile.M9,
        Tile.P1, Tile.P9,
        Tile.S1, Tile.S9,
    }

    off_route_tiles = sum(
        count
        for tile in Tile
        for count in [hand.concealed_tiles[tile.value]]
        if tile not in terminals
    )

    for meld in hand.melds:
        off_route_tiles += sum(
            tile not in terminals
            for tile in meld.tiles
        )

    return calculate_shanten(hand) + off_route_tiles

def calculate_tenhou_shanten(
    hand: Hand,
    tenhou_available: bool = False,
) -> int:
    validate_strategy_hand(hand)

    if hand.melds or not tenhou_available:
        return 99

    return calculate_shanten(hand)

def calculate_chiihou_shanten(
    hand: Hand,
    chiihou_available: bool = False,
) -> int:
    validate_strategy_hand(hand)

    if hand.melds or not chiihou_available:
        return 99

    return calculate_shanten(hand)
