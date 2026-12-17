# --- TŘESENÍ (Vylekaný obličej + výkřik) ---

def on_gesture_shake():
    global mode
    if mode == "menu":
        mode = "busy"
        basic.show_icon(IconNames.SURPRISED)
        soundExpression.yawn.play()
        basic.pause(1000)
        showMenu()
input.on_gesture(Gesture.SHAKE, on_gesture_shake)

# --- HRA 2: HAD (Tlačítko B, náhodná jablka v každém kole + pomalejší pohyb) ---
def playSnake():
    global mode, snakeX2, snakeY2, firstApple, appleX, appleY, roll2, pitch, dir2, headX, headY, ateApple, hitSelf, nextApple
    mode = "snake"
    snakeX2 = [2, 1]
    snakeY2 = [2, 2]
    # 0: vpravo, 1: dolů, 2: vlevo, 3: nahoru
    firstApple = spawnApple(snakeX2, snakeY2, -1, -1)
    appleX = firstApple[0]
    appleY = firstApple[1]
    basic.pause(150)
    while True:
        roll2 = input.rotation(Rotation.ROLL)
        pitch = input.rotation(Rotation.PITCH)
        if abs(roll2) > abs(pitch):
            if roll2 < -18 and dir2 != 0:
                # Vlevo
                dir2 = 2
            elif roll2 > 18 and dir2 != 2:
                # Vpravo
                dir2 = 0
        elif pitch < -18 and dir2 != 1:
            # Nahoru
            dir2 = 3
        elif pitch > 18 and dir2 != 3:
            # Dolů
            dir2 = 1
        headX = snakeX2[0]
        headY = snakeY2[0]
        if dir2 == 0:
            headX += 1
        elif dir2 == 1:
            headY += 1
        elif dir2 == 2:
            headX += -1
        elif dir2 == 3:
            headY += -1
        if headX < 0 or headX > 4 or headY < 0 or headY > 4:
            gameOverAnimation(snakeX2[0], snakeY2[0])
            break
        ateApple = headX == appleX and headY == appleY
        checkLimit = len(snakeX2) if ateApple else len(snakeX2) - 1
        j = 1
        while j < checkLimit:
            if snakeX2[j] == headX and snakeY2[j] == headY:
                hitSelf = True
                break
            j += 1
        if hitSelf:
            gameOverAnimation(snakeX2[0], snakeY2[0])
            break
        snakeX2.unshift(headX)
        snakeY2.unshift(headY)
        if ateApple:
            music.play_tone(880, 100)
            snakeX2.pop()
            snakeX2.append(snakeX2[len(snakeX2) - 1])
            snakeY2.append(snakeY2[len(snakeY2) - 1])
            nextApple = spawnApple(snakeX2, snakeY2, appleX, appleY)
            appleX = nextApple[0]
            appleY = nextApple[1]
        else:
            snakeX2.pop()
            snakeY2.pop()
        basic.clear_screen()
        led.plot(appleX, appleY)
        k = 0
        while k <= len(snakeX2) - 1:
            led.plot(snakeX2[k], snakeY2[k])
            k += 1
        basic.pause(480)
def gameOverAnimation(px: number, py: number):
    global cx, cy
    # Hluboký / smutný zvuk
    soundExpression.sad.play()
    cx = clampCoord(px)
    cy = clampCoord(py)
    # Rozšíření bodu hráče zhruba během 1 sekundy
    for r in range(6):
        basic.clear_screen()
        for x in range(5):
            for y in range(5):
                if abs(x - cx) + abs(y - cy) <= r:
                    led.plot(x, y)
        basic.pause(165)
    basic.clear_screen()
    basic.pause(150)
    showMenu()
# --- DOTYK LOGA NAHOŘE (Smích se slzami v očích) ---

def on_logo_pressed():
    global mode
    if mode == "menu":
        mode = "busy"
        basic.show_leds("""
            . # . # .
            # . . . #
            . . . . .
            # # # # #
            . # # # .
            """)
        soundExpression.giggle.play()
        basic.pause(500)
        showMenu()
input.on_logo_event(TouchButtonEvent.PRESSED, on_logo_pressed)

# --- HRA 1: ÚHYB (Tlačítko A, pohyb náklonem vlevo/vpravo) ---
def playDodge():
    global mode, playerX, enemyX, speed, roll, enemyY
    mode = "dodge"
    playerX = 2
    enemyX = Math.random_range(0, 4)
    speed = 380
    basic.pause(150)
    while True:
        roll = input.rotation(Rotation.ROLL)
        if roll < -18 and playerX > 0:
            playerX += -1
        elif roll > 18 and playerX < 4:
            playerX += 1
        basic.clear_screen()
        led.plot(playerX, 4)
        if enemyY >= 0 and enemyY <= 4:
            led.plot(enemyX, enemyY)
        basic.pause(speed)
        if enemyY == 4:
            if enemyX == playerX:
                gameOverAnimation(playerX, 4)
                break
            else:
                enemyY = 0
                enemyX = Math.random_range(0, 4)
                if speed > 160:
                    speed += 0 - 15
        else:
            enemyY += 1
def clampCoord(val: number):
    if val < 0:
        return 0
    if val > 4:
        return 4
    return val
# --- TLAČÍTKO A+B: SNĚHOVÁ VLOČKA, NOVOROČNÍ HUDBA A PŘÁNÍ K VÁNOCŮM ---

def on_button_pressed_ab():
    global mode
    if mode == "menu":
        mode = "snowflake"
        showSnowflakeIcon()
        
        def on_in_background():
            music.play_melody("E5 E5 E5 - E5 E5 E5 - E5 G5 C5 D5 E5 - - - ", 230)
        control.in_background(on_in_background)
        
        basic.pause(900)
        basic.show_string("VESELÉ VÁNOCE")
        showSnowflakeIcon()
        basic.pause(900)
        showMenu()
input.on_button_pressed(Button.AB, on_button_pressed_ab)

# --- VÝBĚR NÁHODNÉ POZICE JABLKA PRO HADA ---
def spawnApple(snakeX: List[any], snakeY: List[number], avoidX: number, avoidY: number):
    global onSnake, idx
    freeY: List[number] = []
    freeX: List[number] = []
    for x2 in range(5):
        for y2 in range(5):
            if avoidX >= 0 and avoidY >= 0 and x2 == avoidX and y2 == avoidY:
                continue
            i = 0
            while i <= len(snakeX) - 1:
                if snakeX[i] == x2 and snakeY[i] == y2:
                    onSnake = True
                    break
                i += 1
            if not (onSnake):
                freeX.append(x2)
                freeY.append(y2)
    if len(freeX) > 0:
        idx = Math.random_range(0, len(freeX) - 1)
        return [freeX[idx], freeY[idx]]
    return [Math.random_range(0, 4), Math.random_range(0, 4)]
def showSnowflakeIcon():
    basic.show_leds("""
        . . # . .
        # . # . #
        . # # # .
        # . # . #
        . . # . .
        """)
# "menu", "dodge", "snake", "snowflake", "busy"
# --- POMOCNÉ FUNKCE ---
def showMenu():
    global mode
    mode = "menu"
    basic.show_icon(IconNames.HAPPY)
idx = 0
onSnake = False
enemyY = 0
roll = 0
speed = 0
enemyX = 0
playerX = 0
cy = 0
cx = 0
nextApple: List[number] = []
dir2 = 0
pitch = 0
roll2 = 0
appleY = 0
appleX = 0
firstApple: List[number] = []
mode = ""
hitSelf = False
snakeX2: List[number] = []
snakeY2: List[number] = []
headX = 0
headY = 0
ateApple = False
# "menu", "dodge", "snake", "snowflake", "busy"
mode = "menu"
basic.show_string("AHOJ")
showMenu()
# --- HLAVNÍ SMYČKA MENU ---

def on_forever():
    if mode == "menu":
        if input.button_is_pressed(Button.A) and not (input.button_is_pressed(Button.B)):
            basic.pause(120)
            if not (input.button_is_pressed(Button.B)):
                while input.button_is_pressed(Button.A):
                    basic.pause(15)
                playDodge()
        elif input.button_is_pressed(Button.B) and not (input.button_is_pressed(Button.A)):
            basic.pause(120)
            if not (input.button_is_pressed(Button.A)):
                while input.button_is_pressed(Button.B):
                    basic.pause(15)
                playSnake()
basic.forever(on_forever)

# --- UVÍTÁNÍ: NOVOROČNÍ PÍSEŇ SOUČASNĚ S NÁPISEM AHOJ ---

def on_in_background2():
    music.play_melody("E5 E5 E5 - E5 E5 E5 - E5 G5 C5 D5 E5 - - - ", 220)
control.in_background(on_in_background2)
