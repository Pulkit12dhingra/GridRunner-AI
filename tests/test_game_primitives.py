import pytest

from common.game_constants import CheckIntersect, Enemy, GameRectangle, Move, Vector
from common.game_state import GameActions, GameObservation, GameState


@pytest.mark.parametrize(
    "a,b,expected",
    [
        (GameRectangle(0, 0, 10, 10), GameRectangle(20, 20, 5, 5), False),
        (GameRectangle(0, 0, 10, 10), GameRectangle(10, 2, 5, 5), True),
        (GameRectangle(2, 2, 2, 2), GameRectangle(0, 0, 10, 10), True),
        (GameRectangle(0, 0, 10, 10), GameRectangle(0, 0, 10, 10), True),
    ],
)
def test_check_intersect(a, b, expected):
    assert CheckIntersect(a, b) is expected


@pytest.mark.parametrize(
    "rect,velocity,expected_position,expected_velocity",
    [
        (GameRectangle(1, 1, 10, 10), Vector(-2, -3), (1, 1), (2, 3)),
        (GameRectangle(89, 89, 10, 10), Vector(2, 3), (89, 89), (-2, -3)),
    ],
)
def test_move_bounces_at_each_boundary(
    rect, velocity, expected_position, expected_velocity
):
    moved, velocity = Move(rect, velocity, GameRectangle(0, 0, 100, 100))
    assert (moved.x, moved.y) == expected_position
    assert (velocity.x, velocity.y) == expected_velocity


def make_state():
    state = GameState()
    state.PlayerEntity.entity = GameRectangle(100, 100, 20, 20)
    state.PlayerEntity.velocity = Vector()
    state.PlayerEntity.friction = 0
    state.PlayerEntity.acc_factor = 1
    state.GoalLocation = GameRectangle(700, 500, 10, 10)
    state.EnemyCollection = []
    return state


@pytest.mark.parametrize(
    "action,position,velocity",
    [
        (GameActions.No_action, (100, 100), (0, 0)),
        (GameActions.Up, (100, 99), (0, -1)),
        (GameActions.Down, (100, 101), (0, 1)),
        (GameActions.Left, (99, 100), (-1, 0)),
        (GameActions.Right, (101, 100), (1, 0)),
    ],
)
def test_update_maps_actions_to_movement(action, position, velocity):
    state = make_state()
    assert state.Update(action) is GameObservation.Nothing
    assert (state.PlayerEntity.entity.x, state.PlayerEntity.entity.y) == position
    assert (state.PlayerEntity.velocity.x, state.PlayerEntity.velocity.y) == velocity


def test_update_reports_goal_collision_and_resets_goal():
    state = make_state()
    state.PlayerEntity.acc_factor = 0
    state.GoalLocation = GameRectangle(100, 100, 10, 10)
    state.Reset_Goal = lambda: setattr(state.GoalLocation, "x", 700)
    assert state.Update(GameActions.No_action) is GameObservation.Reached_Goal
    assert state.GoalLocation.x == 700


def test_update_reports_enemy_collision():
    state = make_state()
    state.PlayerEntity.acc_factor = 0
    state.EnemyCollection = [Enemy(GameRectangle(100, 100, 20, 20), Vector())]
    assert state.Update(GameActions.No_action) is GameObservation.Enemy_Attacked


def test_initial_state_is_deterministic_for_fixed_game_seed():
    def snapshot(state):
        return (
            state.GoalLocation.x,
            state.GoalLocation.y,
            [
                (e.entity.x, e.entity.y, e.velocity.x, e.velocity.y)
                for e in state.EnemyCollection
            ],
        )

    assert snapshot(GameState()) == snapshot(GameState())
