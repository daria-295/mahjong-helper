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


def calculate_basic_points(han: int, fu: int) -> int:
    #base points(from Han+Fu) before dealer/non-dealer payment multipliers

    if isinstance(han, bool) or not isinstance(han, int):
        raise TypeError("han must be an integer")

    if isinstance(fu, bool) or not isinstance(fu, int):
        raise TypeError("fu must be an integer")

    if han < 1:
        raise ValueError("han must be at least 1")

    if fu < 20:
        raise ValueError("fu must be at least 20")

    # Counted Yakuman
    if han >= 13:
        return 8000

    # Sanbaiman
    if han >= 11:
        return 6000

    # Baiman
    if han >= 8:
        return 4000

    # Haneman
    if han >= 6:
        return 3000

    # Calculate ordinary basic points.
    basic_points = fu * (2 ** (han + 2))

    # Mangan limit
    return min(basic_points, 2000)

def _round_up_to_100(points: int) -> int:
    return ((points + 99) // 100) * 100

def calculate_ron_payment(
    basic_points: int,
    is_dealer: bool,
    honba: int = 0,
) -> int:
    if isinstance(basic_points, bool) or not isinstance(basic_points, int):
        raise TypeError("basic_points must be an integer")

    if basic_points <= 0:
        raise ValueError("basic_points must be positive")

    if not isinstance(is_dealer, bool):
        raise TypeError("is_dealer must be a boolean")

    if isinstance(honba, bool) or not isinstance(honba, int):
        raise TypeError("honba must be an integer")

    if honba < 0:
        raise ValueError("honba cannot be negative")

    multiplier = 6 if is_dealer else 4
    base_payment = _round_up_to_100(basic_points * multiplier)

    return base_payment + (300 * honba)

def calculate_tsumo_payments(
    basic_points: int,
    is_dealer: bool,
    honba: int = 0,
) -> dict:
    if isinstance(basic_points, bool) or not isinstance(basic_points, int):
        raise TypeError("basic_points must be an integer")

    if basic_points <= 0:
        raise ValueError("basic_points must be positive")

    if not isinstance(is_dealer, bool):
        raise TypeError("is_dealer must be a boolean")

    if isinstance(honba, bool) or not isinstance(honba, int):
        raise TypeError("honba must be an integer")

    if honba < 0:
        raise ValueError("honba cannot be negative")

    honba_payment = 100 * honba

    if is_dealer:
        dealer_payment = 0
        non_dealer_payment = (
            _round_up_to_100(basic_points * 2) + honba_payment
        )
        total = non_dealer_payment * 3

    else:
        dealer_payment = (
            _round_up_to_100(basic_points * 2) + honba_payment
        )
        non_dealer_payment = (
            _round_up_to_100(basic_points) + honba_payment
        )
        total = dealer_payment + (non_dealer_payment * 2)

    return {
        "dealer": dealer_payment,
        "non_dealer": non_dealer_payment,
        "total": total,
    }

def calculate_riichi_stick_bonus(riichi_sticks: int) -> int:
    if isinstance(riichi_sticks, bool) or not isinstance(riichi_sticks, int):
        raise TypeError("riichi_sticks must be an integer")

    if riichi_sticks < 0:
        raise ValueError("riichi_sticks cannot be negative")

    return riichi_sticks * 1000

_YAKUMAN_VALUES = {
    Yaku.SUUANKOU,
    Yaku.SUUKANTSU,
    Yaku.RYUUIISOU,
    Yaku.CHUUREN_POUTOU,
    Yaku.KOKUSHI_MUSOU,
    Yaku.DAISANGEN,
    Yaku.SHOUSUUSHI,
    Yaku.TSUUIISOU,
    Yaku.CHINROUTOU,
    Yaku.DAISUUSHI,
    Yaku.TENHOU,
    Yaku.CHIIHOU,
}

def calculate_yakuman_multiplier(
    yaku: Iterable[Yaku],
    double_yakuman: Iterable[Yaku] = (),
) -> int:
    if isinstance(yaku, (str, bytes)):
        raise TypeError("yaku must be an iterable of Yaku values")

    if isinstance(double_yakuman, (str, bytes)):
        raise TypeError("double_yakuman must be an iterable of Yaku values")

    try:
        yaku = set(yaku)
        double_yakuman = set(double_yakuman)
    except TypeError:
        raise TypeError("Yakuman arguments must be iterable")

    if not all(isinstance(item, Yaku) for item in yaku):
        raise TypeError("All yaku entries must be Yaku values")

    if not all(isinstance(item, Yaku) for item in double_yakuman):
        raise TypeError("All double_yakuman entries must be Yaku values")

    natural_yakuman = yaku & _YAKUMAN_VALUES

    if not double_yakuman <= _YAKUMAN_VALUES:
        raise ValueError("double_yakuman contains a non-Yakuman value")

    return sum(
        2 if item in double_yakuman else 1
        for item in natural_yakuman
    )

def calculate_yakuman_basic_points(yakuman_multiplier: int = 1) -> int:
    if isinstance(yakuman_multiplier, bool) or not isinstance(
        yakuman_multiplier, int
    ):
        raise TypeError("yakuman_multiplier must be an integer")

    if yakuman_multiplier < 1:
        raise ValueError("yakuman_multiplier must be at least 1")

    return 8000 * yakuman_multiplier


def calculate_hand_score(
    hand,
    decomposition,
    win_method: WinMethod,
    winning_tile: Tile,
    is_dealer: bool,
    seat_wind: Tile,
    round_wind: Tile,
    yaku: Iterable[Yaku],
    double_yakuman: Iterable[Yaku] = (),
    winning_group=None,
    dora_indicators: Iterable[Tile] = (),
    ura_dora_indicators: Iterable[Tile] = (),
    honba: int = 0,
    riichi_sticks: int = 0,
) -> dict:
    if win_method not in (WinMethod.RON, WinMethod.TSUMO):
        raise ValueError("Invalid win method")

    yaku = tuple(yaku)

    yakuman_multiplier = calculate_yakuman_multiplier(
        yaku,
        double_yakuman,
    )
    if yakuman_multiplier > 0:
        basic_points = calculate_yakuman_basic_points(
            yakuman_multiplier
        )

        han = None
        fu = None
        bonus_han = 0

    else:
        han = calculate_han(yaku, hand.is_open)

        has_riichi = (
            Yaku.RIICHI in yaku
            or Yaku.DOUBLE_RIICHI in yaku
        )

        bonus_han = calculate_bonus_han(
            hand,
            dora_indicators=dora_indicators,
            ura_dora_indicators=(
                ura_dora_indicators if has_riichi else ()
            ),
        )

        total_han = han + bonus_han

        fu = calculate_fu(
            hand,
            decomposition,
            win_method,
            winning_tile,
            seat_wind,
            round_wind,
            yaku=yaku,
            winning_group=winning_group,
        )

        basic_points = calculate_basic_points(total_han, fu)

        if total_han >= 13:
            yakuman_multiplier = 1

        han = total_han

    if win_method == WinMethod.RON:
        payments = calculate_ron_payment(
            basic_points,
            is_dealer,
            honba,
        )
        total_payment = payments

    else:
        payments = calculate_tsumo_payments(
            basic_points,
            is_dealer,
            honba,
        )
        total_payment = payments["total"]

    riichi_bonus = calculate_riichi_stick_bonus(riichi_sticks)

    return {
        "han": han,
        "fu": fu,
        "bonus_han": bonus_han,
        "yakuman_multiplier": yakuman_multiplier,
        "basic_points": basic_points,
        "payments": payments,
        "riichi_stick_bonus": riichi_bonus,
        "winner_total": total_payment + riichi_bonus,
    }
