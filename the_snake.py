"""Игра «Изгиб Питона»."""

import sys
from random import choice

import pygame as pg

# Размеры игрового поля и сетки.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения и допустимые повороты.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

TURNS = {
    pg.K_UP: (UP, DOWN),
    pg.K_DOWN: (DOWN, UP),
    pg.K_LEFT: (LEFT, RIGHT),
    pg.K_RIGHT: (RIGHT, LEFT),
}

# Цветовая схема игры.
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Начальные параметры игры.
SPEED = 20
START_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Настройка игрового окна и таймера.
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pg.display.set_caption('Змейка')
clock = pg.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self, position=START_POSITION, body_color=None):
        """Инициализировать положение и цвет объекта."""
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Потребовать реализации отрисовки в дочернем классе."""
        raise NotImplementedError(
            f'Метод draw() не реализован в классе {type(self).__name__}.'
        )

    def _draw_cell(self, position):
        """Отрисовать клетку с заданными координатами."""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко на игровом поле."""

    def __init__(self, body_color=APPLE_COLOR, occupied_positions=()):
        """Инициализировать яблоко с учётом занятых клеток."""
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=()):
        """Разместить яблоко; вернуть False при заполнении поля."""
        occupied = set(occupied_positions)
        # Выбор из свободных клеток исключает бесконечный поиск
        # случайной позиции при заполнении всего игрового поля.
        free_positions = [
            (x, y)
            for x in range(0, SCREEN_WIDTH, GRID_SIZE)
            for y in range(0, SCREEN_HEIGHT, GRID_SIZE)
            if (x, y) not in occupied
        ]
        if not free_positions:
            return False

        self.position = choice(free_positions)
        return True

    def draw(self):
        """Отрисовать яблоко."""
        self._draw_cell(self.position)


class Snake(GameObject):
    """Змейка, управляемая игроком."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Инициализировать змейку."""
        super().__init__(body_color=body_color)
        self._set_initial_state(RIGHT)

    def _set_initial_state(self, direction):
        """Установить начальное состояние змейки."""
        self.length = 1
        self.positions = [self.position]
        self.direction = direction
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Вернуть координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Применить выбранное игроком направление."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Переместить змейку на одну клетку."""
        x, y = self.get_head_position()
        dx, dy = self.direction

        # Остаток от деления позволяет проходить сквозь границы
        # поля без отдельных проверок каждой стороны.
        new_head = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)
        self.last = None

        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовать голову змейки и очистить удалённый сегмент."""
        # Прежняя клетка хвоста может быть занята новой головой.
        # Поэтому сначала очищаем хвост, затем рисуем голову.
        if self.last is not None:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        self._draw_cell(self.get_head_position())

    def reset(self):
        """Вернуть змейку в начальное состояние."""
        self._set_initial_state(choice((UP, DOWN, LEFT, RIGHT)))


def handle_keys(game_object):
    """Обработать нажатия клавиш и завершение игры."""
    for event in pg.event.get():
        if event.type == pg.QUIT or (
            event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE
        ):
            pg.quit()
            sys.exit()

        elif event.type == pg.KEYDOWN and event.key in TURNS:
            new_direction, opposite = TURNS[event.key]
            if game_object.direction != opposite:
                game_object.next_direction = new_direction


def reset_game(snake, apple):
    """Восстановить начальное состояние игрового поля."""
    snake.reset()
    apple.randomize_position(snake.positions)
    # После сброса координаты прежних сегментов потеряны,
    # поэтому требуется полная очистка игрового поля.
    screen.fill(BOARD_BACKGROUND_COLOR)


def main():
    """Управлять игровыми объектами и игровым циклом."""
    pg.display.init()

    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake.draw()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()

        if head == apple.position:
            # Возвращаем хвост до размещения нового яблока.
            snake.positions.append(snake.last)
            snake.length += 1
            snake.last = None
            if not apple.randomize_position(snake.positions):
                reset_game(snake, apple)

        elif head in snake.positions[4:]:
            # Без разворота столкновение возможно с пятого сегмента.
            reset_game(snake, apple)

        snake.draw()
        apple.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
