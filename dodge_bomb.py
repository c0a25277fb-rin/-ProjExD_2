
import os
import random
import sys
import math
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650

# 押下キーと移動量の対応関係を辞書で定義する
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_RIGHT: (5, 0),
    pg.K_LEFT: (-5, 0)
}

os.chdir(os.path.dirname(os.path.abspath(__file__)))


# Game Overの表示
def gameover(screen: pg.Surface) -> None:
    """
    引数：画面Surface
    戻り値：なし
    呼び出されたらゲームオーバー画面を表示
    """
    
    # 黒いSurfaceを作成
    gameover_img = pg.Surface((WIDTH, HEIGHT))
    gameover_img.fill((0, 0, 0))

    # 透明度を設定
    gameover_img.set_alpha(128)

    # Game Overの文字を作成
    font = pg.font.Font(None, 80)
    text = font.render("Game Over", True, (255, 255, 255))

    # こうかとんをロード
    kowa = pg.image.load("fig/6.png")

    # GAME OVERを中央に表示
    gameover_img.blit(text, text.get_rect(
        center=(WIDTH // 2, HEIGHT // 2)
    ))

    # 左右にこうかとんを表示
    gameover_img.blit(kowa, (WIDTH // 2 - 210, HEIGHT // 2 - 50))
    gameover_img.blit(kowa, (WIDTH // 2 + 160, HEIGHT // 2 - 50))

    # 画面に表示
    screen.blit(gameover_img, (0, 0))
    pg.display.update()

    # 5秒間待機
    time.sleep(5)


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect
    戻り値：タプル（横方向判定結果、縦方向判定結果）
    画面内なら True、画面外なら False
    """

    # 横方向の判定
    x = 0 <= obj_rct.left and obj_rct.right <= WIDTH

    # 縦方向の判定
    y = 0 <= obj_rct.top and obj_rct.bottom <= HEIGHT

    return x, y


# 演習問題２：爆弾が拡大・加速する
def grow_bomb(
        
    bb_img: pg.Surface,
    bb_rct: pg.Rect,
    vx: int,
    vy: int
) -> tuple[pg.Surface, pg.Rect, int, int]:
    """
    爆弾を拡大し、移動速度を上げる。
    爆弾の画像を拡大し、爆弾の大きさに合わせて位置を調整する。
    また、x方向とy方向の移動速度を上げ、爆弾をより速く移動させる。
    """

    # 爆弾の中心座標を保存する
    center = bb_rct.center

    # 爆弾の幅と高さを10%大きくする
    new_width = int(bb_img.get_width() * 1.1)
    new_height = int(bb_img.get_height() * 1.1)

    # 爆弾の画像を拡大する
    bb_img = pg.transform.scale(
        bb_img, (new_width, new_height)
    )

    # 黒い部分を透明にする
    bb_img.set_colorkey((0, 0, 0))

    # 拡大後のRectを取得し、中心座標を維持する
    bb_rct = bb_img.get_rect(center=center)

    # 画面外に出ないように位置を調整する
    bb_rct.clamp_ip(pg.Rect(0, 0, WIDTH, HEIGHT))

    # 爆弾の速度を1ずつ上げる
    vx = vx + 1 if vx > 0 else vx - 1
    vy = vy + 1 if vy > 0 else vy - 1

    return bb_img, bb_rct, vx, vy


# 演習問題４：追従型爆弾
def chase_bomb(
    bb_rct: pg.Rect,
    kk_rct: pg.Rect,
    speed: float = 3.0
) -> None:
    """
    爆弾がこうかとんを追いかけるi
    爆弾の画像を拡大し、拡大後の大きさに合わせて位置を調整する。
    さらに、x方向とy方向の移動速度を上げる。

    """

    # 爆弾からこうかとんまでの距離を計算する
    dx = kk_rct.centerx - bb_rct.centerx
    dy = kk_rct.centery - bb_rct.centery

    # 2点間の距離を計算する
    distance = math.hypot(dx, dy)

    # 距離が0の場合は移動しない
    if distance == 0:
        return

    # こうかとんの方向に向かう速度を計算する
    vx = dx / distance * speed
    vy = dy / distance * speed

    # 爆弾をこうかとんの方向へ移動させる
    bb_rct.move_ip(round(vx), round(vy))


# 演習問題３：移動方向に応じたこうかとん画像を取得する関数
def get_kk_imgs(kk_img):
    # 左右反転した画像を作成する
    kk_flip_img = pg.transform.flip(kk_img, True, False)

    # 移動量と画像Surfaceの対応関係を辞書で定義する
    kk_dict = {
        ( 0,  0): pg.transform.rotozoom(kk_img, 0, 1),         # キー入力なし
        (+5,  0): pg.transform.rotozoom(kk_flip_img, 0, 1),    # 右
        (+5, -5): pg.transform.rotozoom(kk_flip_img, 45, 1),   # 右上
        ( 0, -5): pg.transform.rotozoom(kk_flip_img, 90, 1),   # 上
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 1),       # 左上
        (-5,  0): pg.transform.rotozoom(kk_img, 0, 1),         # 左
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 1),        # 左下
        ( 0, +5): pg.transform.rotozoom(kk_img, 90, 1),        # 下
        (+5, +5): pg.transform.rotozoom(kk_flip_img, -45, 1),  # 右下
    }

    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    # 背景画像のロード
    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとんの画像を読み込む
    kk_img = pg.transform.rotozoom(
        pg.image.load("fig/6.png"), 0, 0.9
    )

    # 移動方向に応じた画像辞書を取得する
    kk_dict = get_kk_imgs(kk_img)

    # 演習問題５：ダッシュ機能の設定
    dash_speed = 30
    dash_duration = 15
    cooldown = 100
    dash_timer = 0
    cooldown_timer = 0

    # ダッシュアイコンの作成
    dash_icon = pg.Surface((60, 60), pg.SRCALPHA)
    pg.draw.circle(dash_icon, (255, 215, 0), (30, 30), 28)

    # 最初はキー入力なしの画像を使用する
    kk_img = kk_dict[(0, 0)]

    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾の作成
    bb_img = pg.Surface((20, 20))
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)
    bb_img.set_colorkey((0, 0, 0))

    bb_rct = bb_img.get_rect()
    bb_rct.centerx = random.randint(10, WIDTH - 10)
    bb_rct.centery = random.randint(10, HEIGHT - 10)

    # 追従型爆弾の初期速度
    vx = 1
    vy = 1

    clock = pg.time.Clock()
    tmr = 0

    while True:
        # イベント処理
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

            # スペースキーでダッシュする
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE and cooldown_timer == 0:
                    dash_timer = dash_duration
                    cooldown_timer = cooldown

        # 背景画像の表示
        screen.blit(bg_img, [0, 0])

        # こうかとんの移動
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        # 押されたキーに対応する移動量を加算する
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        # 移動量に対応する画像を辞書から取得する
        kk_img = kk_dict[tuple(sum_mv)]

        # 画像を変更しても中心座標を維持する
        center = kk_rct.center
        kk_rct = kk_img.get_rect(center=center)

        # 移動前の位置を保存する
        old_rct = kk_rct.copy()

        # ダッシュ中は移動速度を上げる
        if dash_timer > 0:
            speed = dash_speed
            dash_timer -= 1
        else:
            speed = 5

        # こうかとんの移動量を計算する
        sum_mv = [
            int(sum_mv[0] * speed / 5),
            int(sum_mv[1] * speed / 5)
        ]

        # こうかとんを移動させる
        kk_rct.move_ip(sum_mv)

        # 画面外に出た場合は移動前の位置に戻す
        if not all(check_bound(kk_rct)):
            kk_rct = old_rct

        # クールタイムを減らす
        if cooldown_timer > 0:
            cooldown_timer -= 1

        # 演習問題４：爆弾がこうかとんを追いかける
        bomb_speed = math.hypot(vx, vy)

        # 爆弾の移動
        chase_bomb(bb_rct, kk_rct, bomb_speed)

        # 爆弾が画面外に出ないようにする
        bb_rct.clamp_ip(pg.Rect(0, 0, WIDTH, HEIGHT))

        # 演習問題２：2秒ごとに爆弾を拡大・加速する
        if tmr > 0 and tmr % 100 == 0:
            bb_img, bb_rct, vx, vy = grow_bomb(
                bb_img, bb_rct, vx, vy
            )

        # 演習問題１：衝突判定
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return

        # ダッシュアイコンの表示
        icon_x = WIDTH // 2 - 30
        icon_y = 20

        screen.blit(dash_icon, (icon_x, icon_y))

        # クールタイムの残り時間
        remaining = cooldown_timer / 50

        # クールタイム表示用のフォント
        font = pg.font.SysFont(None, 30)

        if cooldown_timer > 0:
            # クールタイムを表示する
            text = font.render(
                f"{remaining:.1f}s", True, (255, 255, 255)
            )
        else:
            # 使用可能な状態を表示する
            text = font.render(
                "READY", True, (0, 255, 0)
            )

        screen.blit(
            text,
            text.get_rect(center=(WIDTH // 2, 105))
        )

        # クールタイムのバーを表示する
        bar_width = 100
        bar_height = 8
        bar_x = WIDTH // 2 - bar_width // 2
        bar_y = 125

        pg.draw.rect(
            screen,
            (100, 100, 100),
            (bar_x, bar_y, bar_width, bar_height)
        )

        # 回復した割合を計算する
        progress = 1 - cooldown_timer / cooldown

        pg.draw.rect(
            screen,
            (0, 255, 0),
            (
                bar_x,
                bar_y,
                int(bar_width * progress),
                bar_height
            )
        )

        # こうかとんと爆弾の画像を表示する
        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img, bb_rct)

        # 画面を更新する
        pg.display.update()

        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
