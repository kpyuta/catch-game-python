"""
キャッチゲーム - 完成版
Python + Pygame

落ちてくる敵をキャッチしてスコアを稼ぐゲーム
"""

import pygame
import random
import sys

# Pygameの初期化
pygame.init()

# 画面設定
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("キャッチゲーム")

# 色定義（シンプル）
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (220, 220, 220)
BLUE = (70, 130, 180)
RED = (220, 20, 60)
YELLOW = (255, 215, 0)
GREEN = (50, 205, 50)

# ゲーム設定
FPS = 60
GAME_TIME = 60  # 秒
ENEMY_SPAWN_INTERVAL = 90  # フレーム（1.5秒）


class Player:
    """プレイヤークラス"""

    def __init__(self):
        self.width = 80
        self.height = 80
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 100
        self.speed = 8

    def move(self, direction):
        """左右移動（画面内に制限）"""

        self.x += direction * self.speed

        # 画面外に出ないよう制限
        if self.x < 0:
            self.x = 0

        if self.x > WIDTH - self.width:
            self.x = WIDTH - self.width

    def draw(self, screen):
        """プレイヤー描画（青い四角）"""

        pygame.draw.rect(
            screen,
            BLUE,
            (self.x, self.y, self.width, self.height)
        )

        pygame.draw.rect(
            screen,
            BLACK,
            (self.x, self.y, self.width, self.height),
            3
        )

    def get_rect(self):
        """当たり判定用の矩形を取得"""

        return pygame.Rect(
            self.x,
            self.y,
            self.width,
            self.height
        )


class Enemy:
    """敵の基底クラス"""

    def __init__(self, color, points, radius=20, speed=5):

        self.color = color
        self.points = points

        self.radius = radius
        self.speed = speed

        self.x = random.randint(
            self.radius,
            WIDTH - self.radius
        )

        self.y = -self.radius

    def update(self):
        """落下処理"""

        self.y += self.speed

    def draw(self, screen):
        """敵描画（円）"""

        pygame.draw.circle(
            screen,
            self.color,
            (int(self.x), int(self.y)),
            self.radius
        )

        pygame.draw.circle(
            screen,
            BLACK,
            (int(self.x), int(self.y)),
            self.radius,
            2
        )

    def is_caught(self, player):
        """衝突判定（円と矩形）"""

        return player.get_rect().collidepoint(
            self.x,
            self.y
        )

    def is_off_screen(self):
        """画面外判定"""

        return self.y > HEIGHT + self.radius


class AppleEnemy(Enemy):
    """リンゴ"""

    def __init__(self):

        super().__init__(
            color=RED,
            points=10,
            radius=20,
            speed=5
        )


class BananaEnemy(Enemy):
    """バナナ"""

    def __init__(self):

        super().__init__(
            color=YELLOW,
            points=15,
            radius=20,
            speed=6
        )


class WatermelonEnemy(Enemy):
    """スイカ"""

    def __init__(self):

        super().__init__(
            color=GREEN,
            points=20,
            radius=30,
            speed=4
        )


class BombEnemy(Enemy):
    """爆弾"""

    def __init__(self):

        super().__init__(
            color=BLACK,
            points=-15,
            radius=22,
            speed=7
        )


def create_enemy():
    """敵をランダム生成"""

    enemy_class = random.choice([
        AppleEnemy,
        BananaEnemy,
        WatermelonEnemy,
        BombEnemy
    ])

    return enemy_class()


def draw_text(screen, text, size, x, y, color=BLACK):
    """テキスト描画のヘルパー関数"""

    font = pygame.font.Font(None, size)

    text_surface = font.render(
        text,
        True,
        color
    )

    text_rect = text_surface.get_rect()

    text_rect.topleft = (x, y)

    screen.blit(
        text_surface,
        text_rect
    )


def main():
    """メインゲームループ"""

    clock = pygame.time.Clock()

    # ゲーム変数
    player = Player()
    enemies = []

    score = 0
    time_left = GAME_TIME

    frame_count = 0
    spawn_timer = 0

    game_over = False

    # フォント
    font_large = pygame.font.Font(None, 48)
    font_medium = pygame.font.Font(None, 36)

    running = True

    while running:

        clock.tick(FPS)

        # イベント処理
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

        if not game_over:

            # キー入力
            keys = pygame.key.get_pressed()

            if keys[pygame.K_LEFT]:
                player.move(-1)

            if keys[pygame.K_RIGHT]:
                player.move(1)

            # 敵生成
            spawn_timer += 1

            if spawn_timer >= ENEMY_SPAWN_INTERVAL:

                spawn_timer = 0

                if len(enemies) < 3:
                    enemies.append(
                        create_enemy()
                    )

            # 敵更新
            for enemy in enemies[:]:

                enemy.update()

                # 衝突判定
                if enemy.is_caught(player):

                    score += enemy.points

                    enemies.remove(enemy)

                # 画面外判定
                elif enemy.is_off_screen():

                    enemies.remove(enemy)

            # タイマー（60FPS = 1秒）
            frame_count += 1

            if frame_count >= FPS:

                frame_count = 0

                time_left -= 1

                if time_left <= 0:
                    game_over = True

        # 描画
        screen.fill(GRAY)

        # プレイヤー描画
        player.draw(screen)

        # 敵描画
        for enemy in enemies:
            enemy.draw(screen)

        # スコア表示
        draw_text(
            screen,
            f"Score: {score}",
            36,
            10,
            10
        )

        # タイマー表示
        draw_text(
            screen,
            f"Time: {time_left}",
            36,
            WIDTH - 150,
            10
        )

        # ゲームオーバー表示
        if game_over:

            # 半透明の背景
            overlay = pygame.Surface((WIDTH, HEIGHT))

            overlay.set_alpha(200)

            overlay.fill(WHITE)

            screen.blit(overlay, (0, 0))

            # ゲームオーバーテキスト
            game_over_text = font_large.render(
                "GAME OVER",
                True,
                BLACK
            )

            game_over_rect = game_over_text.get_rect(
                center=(WIDTH // 2, HEIGHT // 2 - 50)
            )

            screen.blit(
                game_over_text,
                game_over_rect
            )

            # 最終スコア
            score_text = font_medium.render(
                f"Final Score: {score}",
                True,
                BLACK
            )

            score_rect = score_text.get_rect(
                center=(WIDTH // 2, HEIGHT // 2 + 20)
            )

            screen.blit(
                score_text,
                score_rect
            )

            # リスタート案内
            restart_text = font_medium.render(
                "Press ESC to exit",
                True,
                BLACK
            )

            restart_rect = restart_text.get_rect(
                center=(WIDTH // 2, HEIGHT // 2 + 70)
            )

            screen.blit(
                restart_text,
                restart_rect
            )

            # ESCキーで終了
            keys = pygame.key.get_pressed()

            if keys[pygame.K_ESCAPE]:
                running = False

        pygame.display.flip()

    pygame.quit()

    sys.exit()


if __name__ == "__main__":
    main()
