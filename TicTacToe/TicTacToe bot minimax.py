# Créé par mykhailo.bortsov, le 04/09/2024 en Python 3.7
import pygame
import random

# Display variables
surf = pygame.display.set_mode((300, 350))
pygame.display.set_caption('Morpion avec Bot!')
w, h = 300, 300
spaceBetweenX = w / 3 # To divide screen into 3 parts for horizontal
spaceBetweenY = h / 3 # and vertical
run = True

pygame.font.init()
gameFont = pygame.font.SysFont('Consolas', 14)

# Game variables
step = 0 # if x already did 2 steps, then we start to check game area. Helps in optimisation
gameArea = [ # 0 - none, 1 - x, 2 - o
    [0,0,0],
    [0,0,0],
    [0,0,0]
]
winner = 0
stalemate = False

playerSymbol = 1 # 1 - crosses, 2 - zeros
botSymbol = 2 # 1 - crosses, 2 - zeros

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
    global playerSymbol
    currentPlayer = gameFont.render('À vous de jouer (X)...', False, (0, 0, 0)) # Erasing the text of who's moving
    currentPlayer = gameFont.render('À vous de jouer (O)...', False, (0, 0, 0))
    surf.blit(currentPlayer, (10, h + 10))


    if winner == 1: # selecting winner colour, we don't use green channel, only red and blue
        r = 255
        b = 0
    elif winner == 2:
        r = 0
        b = 255

    if playerSymbol == winner:
        label = gameFont.render('Vous avez gagné!', False, (r, 0, b))
    else:
        label = gameFont.render('Le bot a gagné!', False, (r, 0, b))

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
def MovePlayer(mouseX, mouseY):
    global step
    global playerSymbol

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
        if playerSymbol == 1:
            gameArea[line][column] = 1
            step += 1
            X(x, y)
        else:
            gameArea[line][column] = 2
            O(x, y)

    if playerSymbol == 1 and step > 2:
        Check()

    BestMove(gameArea)

def MoveBot(move): # move[0] - row, move[1] - column
    if move[0] == -1:
        return  # No possible moves

    x, y = spaceBetweenX * (move[1] + 0.5), spaceBetweenY * (move[0] + 0.5)

    gameArea[move[0]][move[1]] = botSymbol
    O(x, y) if botSymbol == 2 else X(x, y)

    Check()


def CanMove(board):
    return any(0 in row for row in board)


def Evaluate(board):
    for row in range(3):
        if board[row][0] == board[row][1] == board[row][2] and board[row][0] != 0:
            return 10 if board[row][0] == botSymbol else -10

    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] and board[0][col] != 0:
            return 10 if board[0][col] == botSymbol else -10

    if board[0][0] == board[1][1] == board[2][2] and board[0][0] != 0:
        return 10 if board[0][0] == botSymbol else -10
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] != 0:
        return 10 if board[0][2] == botSymbol else -10

    return 0


def BotMinimax(board, depth, isMaximizing):
    score = Evaluate(board)

    if score in [10, -10]:
        return score
    if not CanMove(board):
        return 0

    if isMaximizing:
        best = -1000
        for i in range(3):
            for j in range(3):
                if board[i][j] == 0:
                    board[i][j] = botSymbol
                    best = max(best, BotMinimax(board, depth + 1, False))
                    board[i][j] = 0
        return best
    else:
        best = 1000
        for i in range(3):
            for j in range(3):
                if board[i][j] == 0:
                    board[i][j] = playerSymbol
                    best = min(best, BotMinimax(board, depth + 1, True))
                    board[i][j] = 0
        return best


def BestMove(board):
    bestVal = -1000
    bestMove = (-1, -1)

    for i in range(3):
        for j in range(3):
            if board[i][j] == 0:
                board[i][j] = botSymbol
                moveVal = BotMinimax(board, 0, False)
                board[i][j] = 0

                if moveVal > bestVal:
                    bestMove = (i, j)
                    bestVal = moveVal

    MoveBot(bestMove)


def Check():
    symbol = 0
    tries = 0

    global winner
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
    global stalemate
    global playerSymbol
    global botSymbol

    for i in range(0, 3):
        for j in range(0, 3):
            gameArea[i][j] = 0

    winner = 0
    stalemate = False

    surf.fill((0,0,0))

    if random.randrange(0, 2) == 0:
        playerSymbol = 1
        botSymbol = 2
    else:
        playerSymbol = 2
        botSymbol = 1
        BestMove(gameArea)

ResetGame()
while run:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        # Rendering hints
        if winner == 0 and stalemate == False:
            if playerSymbol == 1: # Rerendering text in black to hide the previous one
                currentPlayer = gameFont.render('À vous de jouer (X)...', False, (255, 0, 0))
            else:
                currentPlayer = gameFont.render('À vous de jouer (O)...', False, (0, 0, 255))

            surf.blit(currentPlayer, (10, h + 10))

            if event.type == pygame.MOUSEBUTTONDOWN: # only for player
                if pygame.mouse.get_pressed() == (1,0,0):
                    posX, posY = pygame.mouse.get_pos()
                    print("X:", posX)
                    print("Y:", posY)
                    MovePlayer(posX, posY)



        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                ResetGame()

    DrawGameArea()
    pygame.display.flip()

pygame.quit()