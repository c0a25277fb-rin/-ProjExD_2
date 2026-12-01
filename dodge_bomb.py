
import os
import random
import sys
import pygame as pg


WIDTH, HEIGHT = 1100, 650

DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_RIGHT: (5, 0),
    pg.K_LEFT: (-5, 0)
}

os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect)-> tuple[bool,bool]:
    """
    
    引数：こうとかとんrect or 爆弾Rect(Surfaceじゃないよ)
    戻り値：タプル （横方向判定結果、縦方向判定結果）
    画面内なら True 画面外なら False

    """
    x = 0 <= obj_rct.left and obj_rct.right <= WIDTH
    y = 0 <= obj_rct.top and obj_rct.bottom <= HEIGHT
    return x, y


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    bg_img = pg.image.load("fig/pg_bg.jpg")
    kk_img = pg.transform.rotozoom(
        pg.image.load("fig/3.png"), 0, 0.9
    )

    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾の作成
    bb_img = pg.Surface((20, 20))  #空のsurfacenの作成
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10) #赤い円の猫面
    bb_img.set_colorkey((0, 0, 0))

    bb_rct = bb_img.get_rect() #RECTの取得
    bb_rct.centerx = random.randint(10, WIDTH - 10) #爆弾の初期横座標
    bb_rct.centery = random.randint(10, HEIGHT - 10)#爆弾の初期縦座標

    vx = 5
    vy = 5

    clock = pg.time.Clock()
    tmr = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return

        screen.blit(bg_img, [0, 0])

        # こうかとんの移動
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]

        old_rct = kk_rct.copy()
        kk_rct.move_ip(sum_mv)

        if not all(check_bound(kk_rct)):
            kk_rct = old_rct

        # 爆弾の移動
        bb_rct.move_ip(vx, vy)

        x, y = check_bound(bb_rct)

        if not x:
            bb_rct.move_ip(-vx, 0)
            vx *= -1

        if not y:
            bb_rct.move_ip(0, -vy)
            vy *= -1

        # 衝突判定
        if kk_rct.colliderect(bb_rct):
            return

        # 画像の表示
        screen.blit(kk_img, kk_rct)
        screen.blit(bb_img, bb_rct)

        pg.display.update()

        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()


