from math import comb
import random

from mahjong_helper.tiles import Tile
from mahjong_helper.hand import Hand
from mahjong_helper.yaku import Yaku, HandContext, WinMethod, detect_yaku
from mahjong_helper.shanten import get_known_tile_counts, get_ukeire,calculate_shanten
from mahjong_helper.discard import get_best_discards

def get_remaining_tile_counts(hand: Hand, visible_tiles=None) -> list[int]:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    known_counts = get_known_tile_counts(hand, visible_tiles)

    return [4 - count for count in known_counts]

def calculate_tile_draw_probability(
    hand: Hand,
    tile: Tile,
    visible_tiles=None,
) -> float:
    if not isinstance(tile, Tile):
        raise TypeError("tile must be a Tile instance")

    remaining = get_remaining_tile_counts(hand, visible_tiles)
    total_remaining = sum(remaining)

    if total_remaining == 0:
        return 0.0

    return remaining[tile.value] / total_remaining

def calculate_tile_draw_probability_within_n_draws(
    hand: Hand,
    tile: Tile,
    draws: int,
    visible_tiles=None,
) -> float:
    if not isinstance(tile, Tile):
        raise TypeError("tile must be a Tile instance")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    remaining = get_remaining_tile_counts(hand, visible_tiles)

    total_remaining = sum(remaining)
    useful_remaining = remaining[tile.value]

    if draws > total_remaining:
        raise ValueError("draws cannot exceed the remaining tile count")

    if draws == 0 or useful_remaining == 0:
        return 0.0

    if draws > total_remaining - useful_remaining:
        return 1.0

    probability_of_missing = (
        comb(total_remaining - useful_remaining, draws)
        / comb(total_remaining, draws)
    )

    return 1.0 - probability_of_missing

def calculate_useful_tile_probability(
    hand: Hand,
    useful_tiles,
    visible_tiles=None,
) -> float:
    useful_tiles = set(useful_tiles)

    if not all(isinstance(tile, Tile) for tile in useful_tiles):
        raise TypeError("All useful tiles must be Tile instances")

    remaining = get_remaining_tile_counts(hand, visible_tiles)

    total_remaining = sum(remaining)

    if total_remaining == 0:
        return 0.0

    useful_remaining = sum(
        remaining[tile.value] for tile in useful_tiles
    )

    return useful_remaining / total_remaining

def calculate_useful_tile_probability_within_n_draws(
    hand: Hand,
    useful_tiles,
    draws: int,
    visible_tiles=None,
) -> float:
    useful_tiles = set(useful_tiles)

    if not all(isinstance(tile, Tile) for tile in useful_tiles):
        raise TypeError("All useful tiles must be Tile instances")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    remaining = get_remaining_tile_counts(hand, visible_tiles)

    total_remaining = sum(remaining)

    useful_remaining = sum(
        remaining[tile.value] for tile in useful_tiles
    )

    if draws > total_remaining:
        raise ValueError("draws cannot exceed the remaining tile count")

    if draws == 0 or useful_remaining == 0:
        return 0.0

    if draws > total_remaining - useful_remaining:
        return 1.0

    probability_of_missing = (
        comb(total_remaining - useful_remaining, draws)
        / comb(total_remaining, draws)
    )

    return 1.0 - probability_of_missing

def calculate_hand_improvement_probability(hand: Hand, visible_tiles=None) -> float:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    useful_tiles = get_ukeire(hand, visible_tiles)

    return calculate_useful_tile_probability(
        hand,
        useful_tiles,
        visible_tiles
    )

def calculate_hand_improvement_probability_within_n_draws(
    hand: Hand,
    draws: int,
    visible_tiles=None
) -> float:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    useful_tiles = get_ukeire(hand, visible_tiles)

    return calculate_useful_tile_probability_within_n_draws(
        hand,
        useful_tiles,
        draws,
        visible_tiles
    )

def simulate_hand_draws(
    hand: Hand,
    draws: int,
    visible_tiles=None,
) -> bool:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    if hand.get_total_tiles() != hand.get_expected_tile_count(is_drawn=False):
        raise ValueError("Hand must be a valid 13-tile starting hand")

    remaining = get_remaining_tile_counts(hand, visible_tiles)

    wall = [
        Tile(tile_index)
        for tile_index, count in enumerate(remaining)
        for _ in range(count)
    ]

    simulated_visible_tiles = (
        list(visible_tiles) if visible_tiles is not None else []
    )

    random.shuffle(wall)

    simulated_hand = Hand()
    simulated_hand.concealed_tiles = hand.get_hand()
    simulated_hand.red_fives = hand.red_fives.copy()
    simulated_hand.melds = hand.melds.copy()

    for _ in range(draws):
        if not wall:
            break

        drawn_tile = wall.pop()
        simulated_hand.add_tile(drawn_tile)

        if calculate_shanten(simulated_hand) == -1:
            return True

        best_discards = get_best_discards(
            simulated_hand,
            simulated_visible_tiles,
        )

        if not best_discards:
            raise ValueError("No valid discard is available")

        chosen_discard = random.choice(best_discards)

        simulated_hand.remove_tile(
            chosen_discard["discard"],
            is_red=chosen_discard["is_red"]
        )
        simulated_visible_tiles.append(chosen_discard["discard"])

        if calculate_shanten(simulated_hand) == 0:
            return True

    return False

def estimate_tenpai_probability(
    hand: Hand,
    draws: int,
    simulations: int = 1000,
    visible_tiles=None,
) -> float:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    if (
        not isinstance(simulations, int)
        or isinstance(simulations, bool)
        or simulations <= 0
    ):
        raise ValueError("simulations must be a positive integer")

    successful_simulations = 0

    for _ in range(simulations):
        if simulate_hand_draws(hand, draws, visible_tiles):
            successful_simulations += 1

    return successful_simulations / simulations

def simulate_yaku_completion(
    hand: Hand,
    target_yaku: Yaku,
    draws: int,
    context: HandContext | None = None,
    visible_tiles=None,
) -> bool:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if not isinstance(target_yaku, Yaku):
        raise TypeError("target_yaku must be a Yaku instance")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    if hand.get_total_tiles() != hand.get_expected_tile_count(False):
        raise ValueError("Hand must be a valid 13-tile starting hand")

    if context is None:
        context = HandContext(win_method=WinMethod.TSUMO)

    if not isinstance(context, HandContext):
        raise TypeError("context must be a HandContext instance")

    remaining = get_remaining_tile_counts(hand, visible_tiles)

    wall = [
        Tile(index)
        for index, count in enumerate(remaining)
        for _ in range(count)
    ]

    simulated_visible_tiles = (
            list(visible_tiles) if visible_tiles is not None else []
        )
    
    random.shuffle(wall)

    simulated_hand = Hand()
    simulated_hand.concealed_tiles = hand.get_hand()
    simulated_hand.red_fives = hand.red_fives.copy()
    simulated_hand.melds = hand.melds.copy()

    for _ in range(draws):
        if not wall:
            break

        drawn_tile = wall.pop()
        simulated_hand.add_tile(drawn_tile)

        if calculate_shanten(simulated_hand) == -1:
            winning_context = HandContext(
                win_method=WinMethod.TSUMO,
                riichi=context.riichi,
                double_riichi=context.double_riichi,
                ippatsu=context.ippatsu,
                rinshan=context.rinshan,
                chankan=False,
                haitei=context.haitei,
                houtei=False,
                seat_wind=context.seat_wind,
                round_wind=context.round_wind,
                winning_tile=drawn_tile,
                tenhou=context.tenhou,
                chiihou=context.chiihou,
            )

            detected_yaku = detect_yaku(
                simulated_hand,
                winning_context,
            )

            if target_yaku in detected_yaku:
                return True

        best_discards = get_best_discards(
            simulated_hand,
            simulated_visible_tiles,
        )

        if not best_discards:
            break

        chosen_discard = random.choice(best_discards)

        simulated_hand.remove_tile(
            chosen_discard["discard"],
            is_red=chosen_discard["is_red"],
        )

        simulated_visible_tiles.append(chosen_discard["discard"])

    return False

def calculate_yaku_completion_probability(
    hand: Hand,
    target_yaku: Yaku,
    draws: int,
    simulations: int = 1000,
    context: HandContext | None = None,
    visible_tiles=None,
) -> float:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if not isinstance(target_yaku, Yaku):
        raise TypeError("target_yaku must be a Yaku instance")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    if (
        not isinstance(simulations, int)
        or isinstance(simulations, bool)
        or simulations <= 0
    ):
        raise ValueError("simulations must be a positive integer")

    successes = 0

    for _ in range(simulations):
        if simulate_yaku_completion(
            hand,
            target_yaku,
            draws,
            context,
            visible_tiles,
        ):
            successes += 1

    return successes / simulations

def simulate_hand_completion(
    hand: Hand,
    draws: int,
    visible_tiles=None,
) -> bool:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    if hand.get_total_tiles() != hand.get_expected_tile_count(False):
        raise ValueError("Hand must be a valid 13-tile starting hand")

    remaining = get_remaining_tile_counts(hand, visible_tiles)

    wall = [
        Tile(index)
        for index, count in enumerate(remaining)
        for _ in range(count)
    ]
    simulated_visible_tiles = (
        list(visible_tiles) if visible_tiles is not None else []
    )

    random.shuffle(wall)

    simulated_hand = Hand()
    simulated_hand.concealed_tiles = hand.get_hand()
    simulated_hand.red_fives = hand.red_fives.copy()
    simulated_hand.melds = hand.melds.copy()

    for _ in range(draws):
        if not wall:
            break

        drawn_tile = wall.pop()
        simulated_hand.add_tile(drawn_tile)

        if calculate_shanten(simulated_hand) == -1:
            return True

        best_discards = get_best_discards(
            simulated_hand,
            simulated_visible_tiles,
        )

        if not best_discards:
            break

        chosen_discard = random.choice(best_discards)

        simulated_hand.remove_tile(
            chosen_discard["discard"],
            is_red=chosen_discard["is_red"],
        )
        simulated_visible_tiles.append(chosen_discard["discard"])

    return False

def estimate_hand_completion_probability(
    hand: Hand,
    draws: int,
    simulations: int = 1000,
    visible_tiles=None,
) -> float:
    if not isinstance(hand, Hand):
        raise TypeError("hand must be a Hand instance")

    if not isinstance(draws, int) or isinstance(draws, bool) or draws < 0:
        raise ValueError("draws must be a non-negative integer")

    if (
        not isinstance(simulations, int)
        or isinstance(simulations, bool)
        or simulations <= 0
    ):
        raise ValueError("simulations must be a positive integer")

    successes = 0

    for _ in range(simulations):
        if simulate_hand_completion(hand, draws, visible_tiles):
            successes += 1

    return successes / simulations
