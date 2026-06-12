import pygame
import random
import math
from collections import deque

# ============================================================
# SYMULACJA KOMUNIKACJI KLIENT-SERWER Z BROKEREM WIADOMOŚCI
# Python + PyGame
# ============================================================

pygame.init()

# ------------------------------------------------------------
# USTAWIENIA OKNA
# ------------------------------------------------------------

WIDTH = 1200
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Symulacja brokera wiadomości")

clock = pygame.time.Clock()

# ------------------------------------------------------------
# KOLORY
# ------------------------------------------------------------

WHITE = (255, 255, 255)
BLACK = (20, 20, 20)

BLUE = (50, 120, 255)
RED = (255, 80, 80)
ORANGE = (255, 180, 0)
GREEN = (0, 220, 120)

GRAY = (200, 200, 200)

# ------------------------------------------------------------
# PARAMETRY SYMULACJI
# ------------------------------------------------------------

NUM_CLIENTS = 5
NUM_SERVERS = 2

MESSAGE_RATE = 0.02
MAX_QUEUE_SIZE = 30

MESSAGE_SPEED = 2

# ------------------------------------------------------------
# STATYSTYKI
# ------------------------------------------------------------

total_messages = 0
delivered_messages = 0
lost_messages = 0

total_delay = 0

# ------------------------------------------------------------
# FONT
# ------------------------------------------------------------

font = pygame.font.SysFont("Arial", 22)

# ------------------------------------------------------------
# KLASY
# ------------------------------------------------------------

class Client:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def draw(self):
        pygame.draw.circle(screen, BLUE, (self.x, self.y), 25)

        txt = font.render("CLIENT", True, WHITE)
        screen.blit(txt, (self.x - 40, self.y - 45))


class Broker:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.queue = deque()

    def draw(self):
        pygame.draw.rect(
            screen,
            ORANGE,
            (self.x - 50, self.y - 50, 100, 100)
        )

        txt = font.render("BROKER", True, BLACK)
        screen.blit(txt, (self.x - 45, self.y - 75))

        qtxt = font.render(
            f"Queue: {len(self.queue)}",
            True,
            BLACK
        )

        screen.blit(qtxt, (self.x - 45, self.y + 60))


class Server:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def draw(self):
        pygame.draw.rect(
            screen,
            RED,
            (self.x - 35, self.y - 35, 70, 70)
        )

        txt = font.render("SERVER", True, WHITE)
        screen.blit(txt, (self.x - 45, self.y - 55))


class Message:
    def __init__(self, x, y):
        global total_messages

        self.x = x
        self.y = y

        self.state = "to_broker"

        self.creation_time = pygame.time.get_ticks()

        self.target_server = random.choice(servers)

        total_messages += 1

    def move_towards(self, tx, ty):

        dx = tx - self.x
        dy = ty - self.y

        dist = math.sqrt(dx * dx + dy * dy)

        if dist != 0:
            self.x += MESSAGE_SPEED * dx / dist
            self.y += MESSAGE_SPEED * dy / dist

    def update(self):

        global delivered_messages
        global total_delay

        # ----------------------------------------------------
        # DO BROKERA
        # ----------------------------------------------------

        if self.state == "to_broker":

            self.move_towards(broker.x, broker.y)

            if distance(self.x, self.y, broker.x, broker.y) < 10:

                if len(broker.queue) < MAX_QUEUE_SIZE:

                    broker.queue.append(self)

                    self.state = "queued"

                else:
                    global lost_messages
                    lost_messages += 1

                    if self in messages:
                        messages.remove(self)

        # ----------------------------------------------------
        # OD BROKERA DO SERWERA
        # ----------------------------------------------------

        elif self.state == "to_server":

            self.move_towards(
                self.target_server.x,
                self.target_server.y
            )

            if distance(
                self.x,
                self.y,
                self.target_server.x,
                self.target_server.y
            ) < 10:

                delivered_messages += 1

                delay = (
                    pygame.time.get_ticks()
                    - self.creation_time
                ) / 1000

                total_delay += delay

                if self in messages:
                    messages.remove(self)

    def draw(self):

        pygame.draw.circle(
            screen,
            GREEN,
            (int(self.x), int(self.y)),
            6
        )


# ------------------------------------------------------------
# FUNKCJE
# ------------------------------------------------------------

def distance(x1, y1, x2, y2):
    return math.sqrt(
        (x1 - x2) ** 2 +
        (y1 - y2) ** 2
    )


def process_queue():

    if broker.queue:

        msg = broker.queue.popleft()

        msg.state = "to_server"


def draw_stats():

    avg_delay = 0

    if delivered_messages > 0:
        avg_delay = total_delay / delivered_messages

    stats = [
        f"Total messages: {total_messages}",
        f"Delivered: {delivered_messages}",
        f"Lost: {lost_messages}",
        f"Average delay: {avg_delay:.2f}s",
    ]

    y = 20

    for s in stats:

        txt = font.render(s, True, WHITE)

        screen.blit(txt, (20, y))

        y += 35


# ------------------------------------------------------------
# TWORZENIE OBIEKTÓW
# ------------------------------------------------------------

clients = []

for i in range(NUM_CLIENTS):

    y = 120 + i * 100

    clients.append(Client(120, y))

broker = Broker(WIDTH // 2, HEIGHT // 2)

servers = []

for i in range(NUM_SERVERS):

    y = 220 + i * 180

    servers.append(Server(1000, y))

messages = []

# ------------------------------------------------------------
# GŁÓWNA PĘTLA
# ------------------------------------------------------------

running = True

while running:

    clock.tick(60)

    # --------------------------------------------------------
    # ZDARZENIA
    # --------------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # --------------------------------------------------------
    # GENEROWANIE WIADOMOŚCI
    # --------------------------------------------------------

    for c in clients:

        if random.random() < MESSAGE_RATE:

            messages.append(
                Message(c.x, c.y)
            )

    # --------------------------------------------------------
    # OBSŁUGA KOLEJKI
    # --------------------------------------------------------

    process_queue()

    # --------------------------------------------------------
    # AKTUALIZACJA
    # --------------------------------------------------------

    for msg in messages[:]:
        msg.update()

    # --------------------------------------------------------
    # RYSOWANIE
    # --------------------------------------------------------

    screen.fill(BLACK)

    # Połączenia
    for c in clients:

        pygame.draw.line(
            screen,
            GRAY,
            (c.x, c.y),
            (broker.x, broker.y),
            1
        )

    for s in servers:

        pygame.draw.line(
            screen,
            GRAY,
            (broker.x, broker.y),
            (s.x, s.y),
            1
        )

    # Obiekty
    for c in clients:
        c.draw()

    broker.draw()

    for s in servers:
        s.draw()

    # Wiadomości
    for msg in messages:
        msg.draw()

    # Statystyki
    draw_stats()

    pygame.display.flip()

pygame.quit()
