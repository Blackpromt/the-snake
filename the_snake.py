"""Игра «Изгиб Питона»."""

from random import choice, randint

import pygame


# Размеры игрового поля и сетки.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цветовая схема игры.
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Начальные параметры игры.
SPEED = 20
START_POSITION = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Настройка игрового окна и таймера.
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self):
        """Инициализировать общие атрибуты игрового объекта."""
        self.position = START_POSITION
        self.body_color = None

    def draw(self):
        """Определить интерфейс отрисовки для дочерних классов."""

    def _draw_cell(self, position):
        """Отрисовать клетку с заданными координатами."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко на игровом поле."""

    def __init__(self):
        """Инициализировать цвет и положение яблока."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position()

    def randomize_position(self):
        """Установить случайную позицию яблока на сетке."""
        self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
        )

    def draw(self):
        """Отрисовать яблоко."""
        self._draw_cell(self.position)


class Snake(GameObject):
    """Змейка, управляемая игроком."""

    def __init__(self):
        """Инициализировать змейку."""
        super().__init__()
        self.body_color = SNAKE_COLOR
        self._set_initial_state(RIGHT)

    def _set_initial_state(self, direction):
        """Установить начальное состояние змейки."""
        self.position = START_POSITION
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

        # Остаток от деления обеспечивает проход сквозь границы
        # поля без отдельных проверок каждой стороны.
        new_head = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)
        self.position = new_head
        self.last = None

        # Рост откладывается до следующего хода, когда увеличенная
        # длина позволяет сохранить хвостовой сегмент.
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовать змейку и очистить удалённый сегмент."""
        # Прежняя клетка хвоста может быть занята новой головой,
        # поэтому её необходимо очистить до отрисовки тела.
        if self.last is not None:
            last_rect = pygame.Rect(
                self.last, (GRID_SIZE, GRID_SIZE)
            )
            pygame.draw.rect(
                screen, BOARD_BACKGROUND_COLOR, last_rect
            )

        for position in self.positions:
            self._draw_cell(position)

    def reset(self):
        """Вернуть змейку в начальное состояние."""
        self._set_initial_state(choice((UP, DOWN, LEFT, RIGHT)))


def handle_keys(game_object):
    """Обработать нажатия клавиш и закрытие окна."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Управлять игровыми объектами и игровым циклом."""
    pygame.init()

    snake = Snake()
    apple = Apple()
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()

        if head == apple.position:
            snake.length += 1
            apple.randomize_position()

        if head in snake.positions[1:]:
            snake.reset()

            # После сброса координаты прежних сегментов потеряны,
            # поэтому требуется полная очистка игрового поля.
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
