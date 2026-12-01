
import os
import random
import sys
import math #演習問題４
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


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect(Surfaceじゃないよ)
    戻り値：タプル（横方向判定結果、縦方向判定結果）
    画面内なら True、画面外なら False
    """

    # Rectが画面の横方向に収まっているか判定する
    x = 0 <= obj_rct.left and obj_rct.right <= WIDTH

    # Rectが画面の縦方向に収まっているか判定する
    y = 0 <= obj_rct.top and obj_rct.bottom <= HEIGHT

    return x, y


# 爆弾が拡大・加速する 演習問題２
def grow_bomb(bb_img: pg.Surface, bb_rct: pg.Rect,
              vx: int, vy: int) -> tuple[pg.Surface, pg.Rect, int, int]:
    """
    爆弾を拡大し、移動速度を上げる。

    Args:
        bb_img: 爆弾のSurface
        bb_rct: 爆弾のRect
        vx: 横方向の速度
        vy: 縦方向の速度

    Returns:
        拡大後のSurface、Rect、横方向と縦方向の速度
    """

    # 爆弾の中心座標を保存する
    center = bb_rct.center

    # 爆弾の幅と高さを10%大きくする
    new_width = int(bb_img.get_width() * 1.1)
    new_height = int(bb_img.get_height() * 1.1)

    # 爆弾の画像を拡大する
    bb_img = pg.transform.scale(bb_img, (new_width, new_height))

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


#演習問題４：追従型爆弾
def chase_bomb(bb_rct: pg.Rect, kk_rct: pg.Rect,
               speed: float = 3.0) -> None:
    """
    爆弾がこうかとんを追いかける。

    Args:
        bb_rct: 爆弾のRect
        kk_rct: こうかとんのRect
        speed: 爆弾の移動速度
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


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    # GameOverの文字を設定する
    gameover_font = pg.font.SysFont(None, 80)

    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとんの画像を方向別に読み込む　演習問題３
    kk_imgs = {
        "up": pg.transform.rotozoom(pg.image.load("fig/6.png"), 0, 0.9),
        "down": pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9),
        "left": pg.transform.rotozoom(pg.image.load("fig/9.png"), 0, 0.9),
        "right": pg.transform.rotozoom(pg.image.load("fig/2.png"), 0, 0.9)
    }

    #演習問題５：
    # ダッシュ機能の設定
    dash_speed = 30  # ダッシュ時の移動速度
    dash_duration = 15  # ダッシュ継続時間（フレーム）
    cooldown = 100        # クールタイム（50FPS × 5秒）
    dash_timer = 0        # ダッシュの残り時間
    cooldown_timer = 0    # クールタイムの残り時間

    # ダッシュアイコン
    dash_icon = pg.Surface((60, 60), pg.SRCALPHA)
    pg.draw.circle(dash_icon, (255, 215, 0), (30, 30), 28)

    # 最初の画像を設定する
    direction = "down"
    kk_img = kk_imgs[direction]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾の作成
    bb_img = pg.Surface((20, 20))  #空のsurfaceの作成
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10) #赤い円の描画
    bb_img.set_colorkey((0, 0, 0))  #黒い部分を透明にする

    bb_rct = bb_img.get_rect() #RECTの取得
    bb_rct.centerx = random.randint(10, WIDTH - 10) #爆弾の初期横座標
    bb_rct.centery = random.randint(10, HEIGHT - 10) #爆弾の初期縦座標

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

            #演習問題５：
            # スペースキーでダッシュする
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE and cooldown_timer == 0:
                    dash_timer = dash_duration
                    cooldown_timer = cooldown

        screen.blit(bg_img, [0, 0])

        # こうかとんの移動
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        # 押されたキーに対応する移動量を加算する
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        #演習問題３：画像交換
        # 移動方向に応じて画像を切り替える
        if sum_mv[0] > 0:
            direction = "right"
        elif sum_mv[0] < 0:
            direction = "left"
        elif sum_mv[1] > 0:
            direction = "down"
        elif sum_mv[1] < 0:
            direction = "up"

        # 現在の方向に対応する画像を設定する
        kk_img = kk_imgs[direction]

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
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0] * speed / 5
                sum_mv[1] += mv[1] * speed / 5

        # こうかとんを移動させる
        kk_rct.move_ip(sum_mv)

        # 画面外に出た場合は移動前の位置に戻す
        if not all(check_bound(kk_rct)):
            kk_rct = old_rct

        # クールタイムを減らす
        if cooldown_timer > 0:
            cooldown_timer -= 1

        #演習問題４
        # 爆弾の移動速度を計算する
        bomb_speed = math.hypot(vx, vy)

        # 爆弾の移動
        chase_bomb(bb_rct, kk_rct, bomb_speed)

        # 爆弾が画面外に出ないようにする
        bb_rct.clamp_ip(pg.Rect(0, 0, WIDTH, HEIGHT))

        #演習問題２
        # 2秒ごとに爆弾を拡大・加速する
        if tmr > 0 and tmr % 100 == 0:
            bb_img, bb_rct, vx, vy = grow_bomb(
                bb_img, bb_rct, vx, vy
            )

        #演習問題１
        # 衝突判定
        if kk_rct.colliderect(bb_rct):

            # GameOverの文字を作成する
            gameover_img = gameover_font.render(
                "GameOver", True, (255, 0, 0)
            )

            # 画面の中央にGameOverを表示する
            gameover_rct = gameover_img.get_rect(
                center=(WIDTH // 2, HEIGHT // 2)
            )
            screen.blit(gameover_img, gameover_rct)

            # 画面を更新する
            pg.display.update()

            # 2秒間画面を表示する
            pg.time.delay(2000)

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
            text = font.render("READY", True, (0, 255, 0))

        screen.blit(text, text.get_rect(center=(WIDTH // 2, 105)))

        # クールタイムのバーを表示する
        bar_width = 100
        bar_height = 8
        bar_x = WIDTH // 2 - bar_width // 2
        bar_y = 125

        pg.draw.rect(
            screen, (100, 100, 100),
            (bar_x, bar_y, bar_width, bar_height)
        )

        # 回復した割合を計算する
        progress = 1 - cooldown_timer / cooldown

        pg.draw.rect(
            screen, (0, 255, 0),
            (bar_x, bar_y, int(bar_width * progress), bar_height)
        )

        # 画像の表示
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
