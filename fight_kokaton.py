import os
import random
import sys
import time
import math
import pygame as pg


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5  # 爆弾の数
NUM_OF_BOMBS = 5  # 爆弾の数
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy
        self.direction = (+5, 0)  # 初期方向は右

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.img = __class__.imgs[tuple(sum_mv)]
            self.direction = tuple(sum_mv)
        screen.blit(self.img, self.rct)


class Beam:
    """
    こうかとんが放つビームに関するクラス
    """
    def __init__(self, bird: "Bird"):
        """
        ビーム画像Surfaceを生成する
        引数 bird：ビームを放つこうかとん（Birdインスタンス）
        """
        self.img = pg.image.load(f"fig/beam.png")
        """
        self.rct = self.img.get_rect()
        self.rct.center = bird.rct.center  # こうかとんの中心にビームを配置
        self.rct.left = bird.rct.right  # こうかとんの右端からビームを開始
        self.vx, self.vy = +5, 0
        self.direction = bird.direction  # こうかとんの現在の方向をビームの方向として設定
        math.atan2(self.direction[1], self.direction[0])  # ビームの角度を計算
        self.vx = 5 * self.direction[0] / (abs(self.direction[0]) + abs(self.direction[1]))  # ビームの速度を方向に基づいて設定
        self.vy = 5 * self.direction[1] / (abs(self.direction[0]) + abs(self.direction[1]))
        math.degrees(math.atan2(self.direction[1], self.direction[0]))  # ビームの角度を計算
        self.img = pg.transform.rotozoom(self.img, -math.degrees(math.atan2(self.direction[1], self.direction[0])), 1.0)  # ビームの画像を方向に基づいて回転
        self.rct = self.img.get_rect(center=self.rct.center)  # ビームのRectを更新して、回転後の中心を維持
        """
        # こうかとんの向き
        dx, dy = bird.direction

        # 速度ベクトルを正規化
        length = abs(dx) + abs(dy)
        vx = dx / length
        vy = dy / length

        # ビームの速度
        self.vx = vx * 5
        self.vy = vy * 5

        # こうかとんの幅・高さ
        bw = bird.rct.width
        bh = bird.rct.height

        # 角度を計算してビーム画像を回転
        angle = -math.degrees(math.atan2(vy, vx))
        self.img = pg.transform.rotozoom(self.img, angle, 1.0)

        # ビームの初期位置
        cx = bird.rct.centerx + bw * vx
        cy = bird.rct.centery + bh * vy

        # Rect を中心座標で作成
        self.rct = self.img.get_rect(center=(cx, cy))
        self.rct = self.img.get_rect(center=self.rct.center)

    def update(self, screen: pg.Surface):
        """
        ビームを速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        if check_bound(self.rct) == (True, True):
            self.rct.move_ip(self.vx, self.vy)
            screen.blit(self.img, self.rct)    


class Bomb:
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)

class Score:
    """
    スコアに関するクラス
    """
    def __init__(self):
        self.fonto = pg.font.SysFont(None, 30)
        self.score = 0
        self.font = self.fonto.render(f"Score: {self.score}", True, (0, 0, 255))
        font_rct = self.font.get_rect()
        font_rct.center = (100, HEIGHT - 50)

    def update(self, screen: pg.Surface):
        self.font = self.fonto.render(f"Score: {self.score}", True, (0, 0, 255))
        screen.blit(self.font, (100, HEIGHT - 50))
        
class Explosion:
    """
    爆発に関するクラス
    """
    def __init__(self, bomb: "Bomb"):
        self.img = pg.image.load(f"fig/explosion.gif")
        self.rct = self.img.get_rect()
        self.rct.center = bomb.rct.center  # 爆弾の中心に爆発を配置
        self.life = 30  # 爆発の寿命（フレーム数）

    def update(self, screen: pg.Surface):
        self.life -= 1  # 爆発の寿命を減らす
        if self.life > 0:
            for _ in range(10):  # リストを交互に切り替えて爆発のエフェクトを描画
                pg.draw.circle(screen, (255, 255, 0), self.rct.center, self.life)
        

def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))    
    bg_img = pg.image.load("fig/pg_bg.jpg")
    bird = Bird((300, 200))
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]
    beam = None  # ゲーム初期化時にはビームは存在しない
    score = Score()
    beams = []  # ビームのリストを初期化
    explosions = []  # 爆発のリストを初期化
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                # スペースキー押下でBeamクラスのインスタンス生成
                beam = Beam(bird)
                beams.append(beam)
        screen.blit(bg_img, [0, 0])

        for i, bomb in enumerate(bombs):
            if bomb is None:
                continue
            for j, beam in enumerate(beams):
                if beam is None:
                    continue
                if beam.rct.colliderect(bomb.rct):
                    score.score += 1
                    bird.change_img(6, screen)
                    pg.display.update()
                    time.sleep(0.5)
                    bombs[i] = None
                    beams[j] = None
                    explosions.append(Explosion(bomb))  # 爆発をリストに追加

        for i, bomb in enumerate(bombs):
            if bomb is not None:
                if bird.rct.colliderect(bomb.rct):
                    # ゲームオーバー時に，こうかとん画像を切り替え，1秒間表示させる
                    bird.change_img(8, screen)
                    fonto = pg.font.Font(None, 80)
                    txt = fonto.render("Game Over", True, (255, 0, 0))
                    screen.blit(txt, [WIDTH//2-150, HEIGHT//2])
                    pg.display.update()
                    time.sleep(1)
                    return


        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)
        for i, bomb in enumerate(bombs):
            if bomb is not None:
                bomb.update(screen)
        bombs = [bomb for bomb in bombs if bomb is not None]

        for j, beam in enumerate(beams):
            if beam is not None:
                beam.update(screen)
                if beam.rct.left > WIDTH:
                    beams[j] = None  # ビームが画面外に出たら削除
        beams = [beam for beam in beams if beam is not None]
        for explosion in explosions:
            explosion.update(screen)
        explosions = [explosion for explosion in explosions if explosion.life > 0]
        score.update(screen)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
