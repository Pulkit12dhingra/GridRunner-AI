import pytest

from common.game_constants import CheckIntersect, GameRectangle, Move, Vector
from common.game_state import GameActions, GameObservation, GameState


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (GameRectangle(0, 0, 10, 10), GameRectangle(20, 20, 5, 5), False),
        (GameRectangle(0, 0, 10, 10), GameRectangle(10, 2, 5, 5), True),
        (GameRectangle(2, 2, 2, 2), GameRectangle(0, 0, 10, 10), True),
        (GameRectangle(0, 0, 10, 10), GameRectangle(0, 0, 10, 10), True),
    ],
)
def test_check_intersect_handles_separation_touching_and_containment(
    first, second, expected
):
    assert CheckIntersect(first, second) is expected


def test_move_bounces_at_left_and_top_boundaries():
    rectangle = GameRectangle(1, 1, 10, 10)
    velocity = Vector(-2, -3)
    boundary = GameRectangle(0, 0, 100, 100)

    moved, velocity = Move(rectangle, velocity, boundary)

    assert (moved.x, moved.y) == (1, 1)
    assert (velocity.x, velocity.y) == (2, 3)


def test_move_bounces_at_right_and_bottom_boundaries():
    rectangle = GameRectangle(89, 89, 10, 10)
    velocity = Vector(2, 3)
    boundary = GameRectangle(0, 0, 100, 100)

    moved, velocity = Move(rectangle, velocity, boundary)

    assert (moved.x, moved.y) == (89, 89)
    assert (velocity.x, velocity.y) == (-2, -3)


@pytest.mark.parametrize(
    ("action", "expected_position", "expected_velocity"),
    [
        (GameActions.No_action, (100, 100), (0, 0)),
        (GameActions.Up, (100, 99), (0, -1)),
        (GameActions.Down, (100, 101), (0, 1)),
        (GameActions.Left, (99, 100), (-1, 0)),
        (GameActions.Right, (101, 100), (1, 0)),
    ],
)
def test_update_maps_actions_to_player_movement(
    action, expected_position, expected_velocity
):
    state = GameState()
    state.PlayerEntity.entity = GameRectangle(100, 100, 20, 20)
    state.PlayerEntity.velocity = Vector()
    state.PlayerEntity.friction = 0
    state.PlayerEntity.acc_factor = 1
    state.GoalLocation = GameRectangle(700, 500, 10, 10)
    state.EnemyCollection = []

    observation = state.Update(action)

    assert (
        state.PlayerEntity.entity.x,
        state.PlayerEntity.entity.y,
    ) == expected_position
    assert (
        state.PlayerEntity.velocity.x,
        state.PlayerEntity.velocity.y,
    ) == expected_velocity
    assert observation is GameObservation.Nothing


def test_update_reports_goal_collision_and_resets_goal():
    state = GameState()
    state.PlayerEntity.entity = GameRectangle(100, 100, 20, 20)
    state.PlayerEntity.velocity = Vector()
    state.PlayerEntity.friction = 0
    state.PlayerEntity.acc_factor = 0
    state.GoalLocation = GameRectangle(100, 100, 10, 10)
    state.EnemyCollection = []
    state.Reset_Goal = lambda: setattr(state.GoalLocation, "x", 700)

    observation = state.Update(GameActions.No_action)

    assert observation is GameObservation.Reached_Goal
    assert state.GoalLocation.x == 700


def test_update_reports_enemy_collision():
    from common.game_constants import Enemy

    state = GameState()
    state.PlayerEntity.entity = GameRectangle(100, 100, 20, 20)
    state.PlayerEntity.velocity = Vector()
    state.PlayerEntity.friction = 0
    state.PlayerEntity.acc_factor = 0
    state.GoalLocation = GameRectangle(700, 500, 10, 10)
    state.EnemyCollection = [Enemy(GameRectangle(100, 100, 20, 20), Vector())]

    assert state.Update(GameActions.No_action) is GameObservation.Enemy_Attacked


def test_initial_state_is_deterministic_for_fixed_game_seed():
    first = GameState()
    second = GameState()

    first_state = (
        first.GoalLocation.x,
        first.GoalLocation.y,
        [
            (enemy.entity.x, enemy.entity.y, enemy.velocity.x, enemy.velocity.y)
            for enemy in first.EnemyCollection
        ],
    )
    second_state = (
        second.GoalLocation.x,
        second.GoalLocation.y,
        [
            (enemy.entity.x, enemy.entity.y, enemy.velocity.x, enemy.velocity.y)
            for enemy in second.EnemyCollection
        ],
    )

    assert first_state == second_state
