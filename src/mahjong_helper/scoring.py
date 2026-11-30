from collections import Counter
from collections.abc import Iterable

from mahjong_helper.tiles import Tile, RED_FIVES
from mahjong_helper.yaku import Yaku, WinMethod
from mahjong_helper.meld import MeldType
# HAN
# Han values are stored as (closed_hand, open_hand).
_HAN_VALUES: dict[Yaku, tuple[int, int]] = {
    # One-han Yaku
    Yaku.RIICHI: (1, 0),
    Yaku.DOUBLE_RIICHI: (2, 0),
    Yaku.IPPATSU: (1, 0),
    Yaku.MENZEN_TSUMO: (1, 0),
    Yaku.TANYAO: (1, 1),
    Yaku.RINSHAN_KAIHOU: (1, 1),
    Yaku.CHANKAN: (1, 1),
    Yaku.HAITEI: (1, 1),
    Yaku.HOUTEI: (1, 1),
    Yaku.DRAGON_YAKUHAI: (1, 1),
    Yaku.SEAT_WIND: (1, 1),
    Yaku.ROUND_WIND: (1, 1),
    Yaku.IIPEIKOU: (1, 0),
    Yaku.PINFU: (1, 0),

    # Two-han Yaku
    Yaku.TOITOI: (2, 2),
    Yaku.CHANTA: (2, 1),
    Yaku.SANSHOKU_DOUKOU: (2, 2),
    Yaku.HONROUTOU: (2, 2),
    Yaku.SHOUSANGEN: (2, 2),
    Yaku.SANANKOU: (2, 2),
    Yaku.SANKANTSU: (2, 2),
    Yaku.CHIITOITSU: (2, 0),

    # Two han closed, one han open
    Yaku.SANSHOKU_DOUJUN: (2, 1),
    Yaku.ITTSU: (2, 1),

    # Three-han Yaku
    Yaku.RYANPEIKOU: (3, 0),
    Yaku.JUNCHAN: (3, 2),
    Yaku.HONITSU: (3, 2),

    # Six-han closed, five han open
    Yaku.CHINITSU: (6, 5),
}

def calculate_han(yaku: Iterable[Yaku], is_open: bool) -> int:
    detected_yaku = set(yaku)

    # Double Riichi replaces ordinary Riichi rather than stacking with it.
    if Yaku.DOUBLE_RIICHI in detected_yaku:
        detected_yaku.discard(Yaku.RIICHI)

    han_index = 1 if is_open else 0

    return sum(
        _HAN_VALUES.get(formed_yaku, (0, 0))[han_index]
        for formed_yaku in detected_yaku
    )

def get_dora_from_indicator(indicator: Tile) -> Tile:
    if not isinstance(indicator, Tile):
        raise TypeError("indicator must be a Tile")

    value = indicator.value

    if value < 27:
        suit_start = (value // 9) * 9
        rank = value % 9
        return Tile(suit_start + ((rank + 1) % 9))

    winds = [Tile.EAST, Tile.SOUTH, Tile.WEST, Tile.NORTH]

    if indicator in winds:
        return winds[(winds.index(indicator) + 1) % len(winds)]

    dragons = [Tile.WHITE, Tile.GREEN, Tile.RED]

    if indicator in dragons:
        return dragons[(dragons.index(indicator) + 1) % len(dragons)]

    raise ValueError("Invalid Dora indicator")

def _get_all_tile_counts(hand) -> Counter:
    tile_counts = Counter()

    for tile_value, count in enumerate(hand.get_hand()):
        if count:
            tile_counts[Tile(tile_value)] += count

    for meld in hand.melds:
        tile_counts.update(meld.tiles)

    return tile_counts

def calculate_dora_han(hand, indicators: Iterable[Tile]) -> int:
    tile_counts = _get_all_tile_counts(hand)
    dora_han = 0

    for indicator in indicators:
        dora_tile = get_dora_from_indicator(indicator)
        dora_han += tile_counts[dora_tile]

    return dora_han

def calculate_ura_dora_han(hand, indicators: Iterable[Tile]) -> int:
    return calculate_dora_han(hand, indicators)

def calculate_aka_dora_han(hand) -> int:
    aka_han = sum(hand.red_fives.values())

    for meld in hand.melds:
        aka_han += sum(meld.red_fives.values())

    return aka_han

def calculate_bonus_han(
    hand,
    dora_indicators: Iterable[Tile] = (),
    ura_dora_indicators: Iterable[Tile] = ()
) -> int:
    return (
        calculate_dora_han(hand, dora_indicators)
        + calculate_ura_dora_han(hand, ura_dora_indicators)
        + calculate_aka_dora_han(hand)
    )

# FU
def calculate_pair_fu(
    pair: tuple[int, int],
    seat_wind: Tile,
    round_wind: Tile
) -> int:
    if len(pair) != 2 or pair[0] != pair[1]:
        raise ValueError("pair must contain two identical tiles")

    if not isinstance(seat_wind, Tile) or not isinstance(round_wind, Tile):
        raise TypeError("seat_wind and round_wind must be Tile instances")

    pair_tile = Tile(pair[0])

    fu = 0

    if pair_tile in (Tile.WHITE, Tile.GREEN, Tile.RED):
        fu += 2

    if pair_tile == seat_wind:
        fu += 2

    if pair_tile == round_wind:
        fu += 2

    return fu

def calculate_triplet_fu(
    tile: Tile,
    is_open: bool,
    is_kan: bool = False
) -> int:
    if not isinstance(tile, Tile):
        raise TypeError("tile must be a Tile instance")

    if not isinstance(is_open, bool) or not isinstance(is_kan, bool):
        raise TypeError("is_open and is_kan must be booleans")

    is_terminal_or_honour = (
        tile.value >= 27
        or tile.value % 9 in (0, 8)
    )

    if is_kan:
        if is_open:
            return 16 if is_terminal_or_honour else 8
        return 32 if is_terminal_or_honour else 16

    if is_open:
        return 4 if is_terminal_or_honour else 2

    return 8 if is_terminal_or_honour else 4

def _get_winning_group(
    decomposition: dict,
    winning_tile: Tile,
    winning_group: tuple[int, ...] | None = None
) -> tuple[int, ...]:
    if not isinstance(winning_tile, Tile):
        raise TypeError("winning_tile must be a Tile instance")

    groups = (
        list(decomposition["sequences"])
        + list(decomposition["triplets"])
        + [decomposition["pair"]]
    )

    candidates = [
        tuple(group)
        for group in groups
        if winning_tile.value in group
    ]

    if winning_group is not None:
        winning_group = tuple(winning_group)

        if winning_group not in candidates:
            raise ValueError(
                "winning_group must be a group containing the winning tile"
            )

        return winning_group

    unique_candidates = list(dict.fromkeys(candidates))

    if not unique_candidates:
        raise ValueError("Winning tile does not belong to this decomposition")

    if len(unique_candidates) > 1:
        raise ValueError(
            "Winning tile could complete multiple groups; "
            "specify winning_group"
        )

    return unique_candidates[0]

def calculate_wait_fu(
    winning_group: tuple[int, ...],
    winning_tile: Tile
) -> int:
    if not isinstance(winning_tile, Tile):
        raise TypeError("winning_tile must be a Tile instance")

    winning_group = tuple(sorted(winning_group))

    # Pair wait.
    if len(winning_group) == 2:
        return 2

    if len(winning_group) != 3:
        raise ValueError("winning_group must be a pair or three-tile group")

    # Triplet waits do not award wait Fu.
    if len(set(winning_group)) == 1:
        return 0

    if winning_tile.value not in winning_group:
        raise ValueError("winning tile must belong to winning_group")

    ranks = [index % 9 + 1 for index in winning_group]
    winning_rank = winning_tile.value % 9 + 1

    # Closed wait
    if winning_rank == ranks[1]:
        return 2

    # Edge wait
    if ranks == [1, 2, 3] and winning_rank == 3:
        return 2

    if ranks == [7, 8, 9] and winning_rank == 7:
        return 2

    return 0

def calculate_fu(
    hand,
    decomposition: dict,
    win_method: WinMethod,
    winning_tile: Tile,
    seat_wind: Tile,
    round_wind: Tile,
    yaku: Iterable[Yaku] = (),
    winning_group: tuple[int, ...] | None = None
) -> int:
    if not isinstance(win_method, WinMethod):
        raise TypeError("win_method must be a WinMethod")

    if not isinstance(winning_tile, Tile):
        raise TypeError("winning_tile must be a Tile instance")

    detected_yaku = set(yaku)

    if Yaku.CHIITOITSU in detected_yaku:
        return 25

    if Yaku.PINFU in detected_yaku:
        if hand.is_open:
            raise ValueError("Pinfu cannot be an open hand")

        if win_method == WinMethod.TSUMO:
            return 20

        return 30

    completed_group = _get_winning_group(
        decomposition,
        winning_tile,
        winning_group
    )

    fu = 20

    if win_method == WinMethod.TSUMO:
        fu += 2
    elif not hand.is_open:
        fu += 10

    fu += calculate_pair_fu(
        decomposition["pair"],
        seat_wind,
        round_wind
    )

    for triplet in decomposition["triplets"]:
        tile = Tile(triplet[0])

        # A triplet completed by Ron loses its concealed status.
        is_open = (
            win_method == WinMethod.RON
            and tuple(triplet) == completed_group
        )

        fu += calculate_triplet_fu(
            tile,
            is_open=is_open
        )

    for meld in decomposition["declared_melds"]:
        if meld.meld_type == MeldType.CHI:
            continue

        fu += calculate_triplet_fu(
            meld.tiles[0],
            is_open=meld.is_open,
            is_kan=meld.meld_type == MeldType.KAN
        )

    fu += calculate_wait_fu(completed_group, winning_tile)

    fu = max(fu, 30) if hand.is_open else fu

    return ((fu + 9) // 10) * 10
