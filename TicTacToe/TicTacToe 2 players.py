# Créé par mykhailo.bortsov, le 04/09/2024 en Python 3.7
import pygame

# Display variables
surf = pygame.display.set_mode((300, 350))
pygame.display.set_caption('Morpion pour les deux!')
w, h = 300, 300
spaceBetweenX = w / 3 # To divide screen into 3 parts for horizontal
spaceBetweenY = h / 3 # and vertical
run = True

pygame.font.init()
gameFont = pygame.font.SysFont('Consolas', 14)

# Game variables
player = 0 # 0 - x, 1 - o
step = 0 # if x already did 2 steps, then we start to check game area. Helps in optimisation
gameArea = [ # 0 - none, 1 - x, 2 - o
    [0,0,0],
    [0,0,0],
    [0,0,0]
]
winner = 0
stalemate = False

# Display functions
def X(x, y):
    pygame.draw.line(surf, (255, 0, 0), (x-35, y-35), (x+35, y+35), 5) # from top-left to bottom-right
    pygame.draw.line(surf, (255, 0, 0), (x-35, y+35), (x+35, y-35), 5) # from bottom-left to top-right

def O(x, y):
    print(x, y)
    pygame.draw.circle(surf, (0, 0, 255), (int(x), int(y)), 40, 3)

def DrawGameArea():
    # vertical lines
    pygame.draw.line(surf, (255,255,255), (spaceBetweenX, 0), (spaceBetweenX, h), 2)
    pygame.draw.line(surf, (255,255,255), (spaceBetweenX * 2, 0), (spaceBetweenX * 2, h), 2)
    # horizontal lines
    pygame.draw.line(surf, (255,255,255), (0, spaceBetweenY), (w, spaceBetweenY), 2)
    pygame.draw.line(surf, (255,255,255), (0, spaceBetweenY * 2), (w, spaceBetweenY * 2), 2)

def DrawWinner(comb):
    currentPlayer = gameFont.render('Les O font le pas...', False, (0, 0, 0)) # Erasing the text of who's moving
    currentPlayer = gameFont.render('Les X font le pas...', False, (0, 0, 0))
    surf.blit(currentPlayer, (10, h + 10))


    if winner == 1: # selecting winner colour, we don't use green channel, only red and blue
        r = 255
        b = 0
        label = gameFont.render('Les X ont gagné!', False, (r, 0, b))
    elif winner == 2:
        r = 0
        b = 255
        label = gameFont.render('Les O ont gagné!', False, (r, 0, b))

    if comb == "HTop":
        pygame.draw.line(surf, (r, 0, b), (0, spaceBetweenY / 2), (w, spaceBetweenY / 2), 4)
    elif comb == "HMid":
        pygame.draw.line(surf, (r, 0, b), (0, (spaceBetweenY + spaceBetweenY*2) / 2), (w, (spaceBetweenY + spaceBetweenY*2) / 2), 4)
    elif comb == "HBot":
        pygame.draw.line(surf, (r, 0, b), (0, (spaceBetweenY*2 + h) / 2), (w, (spaceBetweenY*2 + h) / 2), 4)

    elif comb == "VTop":
        pygame.draw.line(surf, (r, 0, b), (spaceBetweenX / 2, 0), (spaceBetweenX / 2, h), 4)
    elif comb == "VMid":
        pygame.draw.line(surf, (r, 0, b), ((spaceBetweenX + spaceBetweenX*2) / 2, 0), ((spaceBetweenX + spaceBetweenX*2) / 2, h), 4)
    elif comb == "VBot":
        pygame.draw.line(surf, (r, 0, b), ((spaceBetweenX*2 + w) / 2, 0), ((spaceBetweenX*2 + w) / 2, h), 4)

    elif comb == "DTB":
        pygame.draw.line(surf, (r, 0, b), (0, 0), (w, h), 5)
    elif comb == "DBT":
        pygame.draw.line(surf, (r, 0, b), (0, h), (w, 0), 5)

    surf.blit(label, (10, h + 10))

    label = gameFont.render('Appuyez sur "Entrée" pour relancer', False, (255, 255, 255))
    surf.blit(label, (10, h + 30))

def DrawStalemate():
    currentPlayer = gameFont.render('Les O font le pas...', False, (0, 0, 0)) # Erasing the text of who's moving
    currentPlayer = gameFont.render('Les X font le pas...', False, (0, 0, 0))
    surf.blit(currentPlayer, (10, h + 10))

    label = gameFont.render('Pat!', False, (255, 255, 0))
    surf.blit(label, (10, h + 10))
    label = gameFont.render('Appuyez sur "Entrée" pour relancer', False, (255, 255, 255))
    surf.blit(label, (10, h + 30))


# Game functions
def Move(mouseX, mouseY):
    global player
    global step
    global winner
    global stalemate

    if mouseX < spaceBetweenX: # we use column and line variable to place them in the game area
        column = 0
        x = spaceBetweenX / 2
    elif mouseX > spaceBetweenX and mouseX < spaceBetweenX * 2:
        column = 1
        x = (spaceBetweenX + spaceBetweenX*2) / 2 # We search for medium value between bars positions to place a symbol in the centre
    else:
        column = 2
        x = (spaceBetweenX*2 + w) / 2

    if mouseY < spaceBetweenY:
        line = 0
        y = spaceBetweenY / 2
    elif mouseY > spaceBetweenY and mouseY < spaceBetweenY * 2:
        line = 1
        y = (spaceBetweenY + spaceBetweenY*2) / 2
    else:
        line = 2
        y = (spaceBetweenY*2 + h) / 2

    if gameArea[line][column] == 0:
        if player == 0:
            gameArea[line][column] = 1
            player = 1
            step += 1
            X(x, y)
        else:
            gameArea[line][column] = 2
            player = 0
            O(x, y)

    print(gameArea)

    if step > 2:
        symbol = 0
        tries = 0

        winner = 0
        draw = False

        for i in range(0, 3): # Horizontal check
            symbol = gameArea[i][0]
            tries = 0
            winner = 0

            for j in range(1, 3):
                if gameArea[i][j] != 0 and symbol == gameArea[i][j]:
                    tries += 1
                else:
                    break

                if tries >= 2:
                    winner = symbol
                    if i == 0:
                        DrawWinner("HTop")
                    elif i == 1:
                        DrawWinner("HMid")
                    else:
                        DrawWinner("HBot")

                    print("Winner:", winner)
                    break

            if winner != 0:
                break

        if winner == 0:
            for i in range(0, 3): # Vertical check
                symbol = gameArea[0][i]
                tries = 0
                winner = 0

                for j in range(1, 3):
                    if gameArea[j][i] != 0 and symbol == gameArea[j][i]:
                        tries += 1
                    else:
                        break

                    if tries >= 2:
                        winner = symbol

                        if i == 0:
                            DrawWinner("VTop")
                        elif i == 1:
                            DrawWinner("VMid")
                        else:
                            DrawWinner("VBot")

                        print("Winner:", winner)
                        break

                if winner != 0:
                    break

        if winner == 0:
            if gameArea[0][0] != 0 and (gameArea[0][0] == gameArea[1][1] and gameArea[1][1] == gameArea[2][2]): # Diagonal check
                winner = gameArea[0][0]
                DrawWinner("DTB") # diagonal top to bottom (from left to right)
            if gameArea[2][0] != 0 and (gameArea[2][0] == gameArea[1][1] and gameArea[1][1] == gameArea[0][2]):
                winner = gameArea[0][2]
                DrawWinner("DBT") # diagonal bottom to top (from left to right)

        if not any(0 in x for x in gameArea) and winner == 0: # Stalemate check
            stalemate = True
            DrawStalemate()

def ResetGame():
    global winner
    global player
    global stalemate

    for i in range(0, 3):
        for j in range(0, 3):
            gameArea[i][j] = 0

    winner = 0
    player = 0
    stalemate = False

    surf.fill((0,0,0))

while run:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        # rendering hints
        if winner == 0 and stalemate == False:
            if player == 0: # Rerendering text in black to hide the previous one
                currentPlayer = gameFont.render('Les O font le pas...', False, (0, 0, 0))
                surf.blit(currentPlayer, (10, h + 10))
                currentPlayer = gameFont.render('Les X font le pas...', False, (255, 0, 0))
            else:
                currentPlayer = gameFont.render('Les X font le pas...', False, (0, 0, 0))
                surf.blit(currentPlayer, (10, h + 10))
                currentPlayer = gameFont.render('Les O font le pas...', False, (0, 0, 255))

            surf.blit(currentPlayer, (10, h + 10))

            if event.type == pygame.MOUSEBUTTONDOWN:
                if pygame.mouse.get_pressed() == (1,0,0):
                    posX, posY = pygame.mouse.get_pos()
                    print("X:", posX)
                    print("Y:", posY)
                    Move(posX, posY)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                ResetGame()

    DrawGameArea()
    pygame.display.flip()

pygame.quit()